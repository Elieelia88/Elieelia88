#!/usr/bin/env python3
"""
Generate the Be Gentle badge artwork with the Higgsfield API.

The key stays on this machine: it is read from ../.env (never printed, never committed):

    HF_API_KEY_ID=your-key-id
    HF_API_KEY_SECRET=your-key-secret

Usage (from the project root):
    python scripts/generate_badge.py --estimate               # price of one image, spends nothing
    python scripts/generate_badge.py --count 3                # 3 variants, default model + references
    python scripts/generate_badge.py --no-refs                # text-to-image only
    python scripts/generate_badge.py --model <model-path>     # path from the model's docs page
    python scripts/generate_badge.py --extra '{"quality": "xhigh"}'   # merged over DEFAULT_EXTRA

Default model: Marketing Studio Image 2.5 Sunburst (docs.higgsfield.ai/docs/models/marketing-studio-image/sunburst):
POST /marketing-studio/image/sunburst with prompt, aspect_ratio (1:1), resolution (1k/2k/4k), quality
(low..max), enhance_prompt, image_urls (up to 16 public URLs). Reference files are uploaded with
POST /files/generate-upload-url + PUT to the presigned URL (docs: concepts/file-uploads); the API key
is never sent to the storage URL.

Request format follows Higgsfield's quickstart: POST https://api.higgsfield.ai/<model-path> with
"Authorization: Key <id>:<secret>", then poll status_url until completed / failed / nsfw / canceled.
Other models may accept extra fields (aspect ratio, resolution, reference images): check the model's
docs page in console.higgsfield.ai and pass them with --extra.

Images are saved to out/art/.
"""
import argparse
import json
import os
import sys
import time
import uuid
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.higgsfield.ai"
DEFAULT_MODEL = "marketing-studio/image/sunburst"   # general image model (GPT Image 2.5 Sunburst)
DEFAULT_EXTRA = {"aspect_ratio": "1:1", "resolution": "4k", "quality": "high", "enhance_prompt": False}
DEFAULT_REFS = ["references/original-1-bow-roses.jpg", "references/original-2-drip.jpg"]
REF_NOTE = ("\n\nREFERENCE IMAGES\nThe attached images are style references only: use them for the materials, "
            "the glossy chocolate and satin bow, the warm gold and blush palette and the soft studio light. "
            "Do not copy their text, lettering, script name, tagline, hearts, marble background or layout. "
            "Follow the composition described above.")
TERMINAL = {"completed", "failed", "nsfw", "canceled"}


def load_env(path: Path) -> None:
    """Minimal .env reader so no extra package is needed."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def auth_header() -> dict:
    key_id = os.environ.get("HF_API_KEY_ID")
    secret = os.environ.get("HF_API_KEY_SECRET")
    if not key_id or not secret:
        sys.exit("Missing HF_API_KEY_ID / HF_API_KEY_SECRET. Copy .env.example to .env and fill it in.")
    return {"Authorization": f"Key {key_id}:{secret}"}


def submit(model: str, body: dict, headers: dict) -> dict:
    r = requests.post(
        f"{API}/{model}",
        headers={**headers, "Content-Type": "application/json", "Idempotency-Key": str(uuid.uuid4())},
        json=body,
        timeout=60,
    )
    if r.status_code >= 400:
        sys.exit(f"Submit failed ({r.status_code}): {r.text}")
    return r.json()


def upload(path: Path, headers: dict) -> str:
    """Upload a local reference image, return its public URL (credentials only go to api.higgsfield.ai)."""
    ctype = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}[path.suffix.lower()]
    r = requests.post(f"{API}/files/generate-upload-url", headers={**headers, "Content-Type": "application/json"},
                      json={"content_type": ctype}, timeout=60)
    if r.status_code >= 400:
        sys.exit(f"Upload URL request failed ({r.status_code}): {r.text[:300]}")
    up = r.json()
    put = requests.put(up["upload_url"], headers=up.get("upload_headers") or {"Content-Type": ctype},
                       data=path.read_bytes(), timeout=120)
    if put.status_code >= 400:
        sys.exit(f"Upload of {path.name} failed ({put.status_code})")
    print(f"  uploaded reference {path.name}")
    return up["public_url"]


def estimate(model: str, body: dict, headers: dict) -> str:
    r = requests.post(f"{API}/estimate/{model}", headers={**headers, "Content-Type": "application/json"},
                      json=body, timeout=60)
    if r.status_code >= 400:
        return f"unavailable ({r.status_code}: {r.text[:200]})"
    return f"{r.json().get('usd', r.text)} USD per image"


def wait(status_url: str, headers: dict, every: float = 4.0, limit: float = 900) -> dict:
    start = time.time()
    while True:
        r = requests.get(status_url, headers=headers, timeout=60)
        r.raise_for_status()
        data = r.json()
        status = data.get("status")
        print(f"  status: {status}")
        if status in TERMINAL:
            return data
        if time.time() - start > limit:
            sys.exit("Timed out waiting for the result.")
        time.sleep(every)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL, help="model path from the model's docs page")
    ap.add_argument("--count", type=int, default=2, help="how many variants to make")
    ap.add_argument("--prompt-file", default=str(ROOT / "prompts" / "badge-art.txt"))
    ap.add_argument("--extra", default="{}", help="JSON merged over DEFAULT_EXTRA (only used with the default model)")
    ap.add_argument("--ref", action="append", help="reference image (repeatable); default: the two originals")
    ap.add_argument("--no-refs", action="store_true", help="send no reference images")
    ap.add_argument("--no-ref-note", action="store_true", help="don't append the badge style-reference note to the prompt")
    ap.add_argument("--estimate", action="store_true", help="print the price of one image and exit")
    args = ap.parse_args()

    load_env(ROOT / ".env")
    headers = auth_header()
    prompt = Path(args.prompt_file).read_text().strip()
    base = DEFAULT_EXTRA if args.model == DEFAULT_MODEL else {}
    body = {"prompt": prompt, **base, **json.loads(args.extra)}
    refs = [] if args.no_refs else [ROOT / r for r in (args.ref or DEFAULT_REFS)]
    print(f"Model {args.model}, fields { {k: v for k, v in body.items() if k != 'prompt'} }, {len(refs)} reference(s)")
    est = estimate(args.model, body, headers)
    print(f"Estimate: {est[:160]}{'...' if len(est) > 160 else ''}")
    if args.estimate:
        return
    if refs:
        body["image_urls"] = [upload(r, headers) for r in refs]
        body["prompt"] = prompt if args.no_ref_note else prompt + REF_NOTE
    out = ROOT / "out" / "art"
    out.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")

    for i in range(1, args.count + 1):
        print(f"Variant {i}/{args.count}: submitting to {args.model}")
        job = submit(args.model, body, headers)
        result = wait(job["status_url"], headers)
        with (out / "requests.log").open("a") as log:   # result links, so a failed download can be retried
            log.write(json.dumps({"variant": i, "request_id": job.get("request_id"), "status": result.get("status"),
                                  "images": [im.get("url") for im in result.get("images", [])]}) + "\n")
        if result.get("status") != "completed":
            print(f"  ended as {result.get('status')}, skipping")
            continue
        for j, img in enumerate(result.get("images", []), 1):
            url = img.get("url")
            if not url:
                continue
            ext = Path(url.split("?")[0]).suffix or ".png"
            dest = out / f"art-{stamp}-{i}-{j}{ext}"
            try:
                dl = requests.get(url, timeout=180)
                dl.raise_for_status()
            except requests.RequestException as e:
                print(f"  download failed ({e.__class__.__name__}); link kept in out/art/requests.log")
                continue
            dest.write_bytes(dl.content)
            print(f"  saved {dest.relative_to(ROOT)}")

    print("Done. Look at out/art/ and pick the best one for scripts/compose_badge.py.")


if __name__ == "__main__":
    main()
