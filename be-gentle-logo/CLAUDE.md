# Be Gentle — logo project

Brand: **Be Gentle · Chocolate Arrangements** (chocolate gift arrangements, Lebanon).
Owner: Elie (full-stack dev). Talk to him in English unless he writes in Arabizi.

## Goal
Make the main logo: a rich, 3D-looking round **badge** (artwork generated with the Higgsfield API)
with the name set in **Montserrat** as sharp vector text, following clear-space guidelines.
Small-space versions (horizontal + icon) already exist in `brand/current/`.

## What the client said so far (in order)
1. Follow typical logo guidelines like `references/clear-space-example.jpg`: scalable, usable on any content,
   **equal clean white space** around and between elements, **Montserrat Light + ExtraBold**.
2. A first clean version was "too simple". He wants a **mix** of his two originals
   (`references/original-1-bow-roses.jpg`, `references/original-2-drip.jpg`) and the clean guidelines.
3. Wanted **more chocolate**, then said the chocolates looked **stacked in rows, not natural**.
4. Final verdict on the hand-drawn vector badge (`references/current-vector-badge.png`):
   **looks like clip-art, chocolates look fake, too busy.** → Direction chosen: **3D artwork from
   Higgsfield + vector Montserrat type and clear space on top.**

## Rules
- Never print, log, echo or commit the API key. It lives only in `.env` (git-ignored).
- No text inside the generated artwork. All type is added by `scripts/compose_badge.py`.
- Name: **"Be Gentle"** (capital B and G) in Montserrat ExtraBold 800, all in chocolate #4A2A20 (Elie, 2026-12-09; the horizontal/icon files in `brand/current/` still show lowercase "be gentle" with a pink "be").
- Tagline: **CHOCOLATE ARRANGEMENTS** in Montserrat Light 300, capitals, tracked to the name's width,
  under a gold line with a small pink heart.
- **X = height of the letter "B"** in the name. Keep at least X of empty space on every side of every logo.
- Less is more: elegant and uncluttered beats more elements.

See `BRAND.md` for colors, sizes and versions.

## Files
- `prompts/badge-art.txt` — image prompt for the badge artwork (edit to iterate).
- `scripts/generate_badge.py` — calls the Higgsfield API, saves images to `out/art/`.
- `scripts/compose_badge.py <art>` — cuts the background, sets the Montserrat name, adds X clear space,
  writes `out/final/` (SVG + PNG + guide). Options: `--center-y`, `--text-width`, `--halo`, `--keep-bg`.
- `scripts/lockups.py` — rebuilds the horizontal / stacked / icon versions into `out/lockups/` (vector).
- `scripts/glyphs.py`, `scripts/icon2.py` — helpers (Montserrat outlines, the small heart icon).
- `fonts/` — Montserrat Light and ExtraBold (SIL Open Font License).
- `brand/current/` — current horizontal + icon logo files (keep unless the palette changes).

## Higgsfield API facts (from docs.higgsfield.ai)
- Base URL `https://api.higgsfield.ai`, header `Authorization: Key <KEY_ID>:<KEY_SECRET>`.
- Submit: `POST /<model-path>` with JSON (at least `prompt`) → `status_url`. Poll until
  `completed` (images in `images[].url`), `failed`, `nsfw` or `canceled`.
- The quickstart model is `higgsfield-ai/soul/v2/standard` (aimed at realistic people). For this artwork,
  a general image model is better: find it in console.higgsfield.ai, open its docs page, use its exact
  path and extra fields (aspect ratio, resolution, reference images) via `--extra`.
- Official Python SDK: `pip install higgsfield-client` (env `HF_API_KEY` + `HF_API_SECRET`, or `HF_KEY=id:secret`)
  — useful if the chosen model needs reference-image uploads.
- API usage is paid from the prepaid balance at console.higgsfield.ai.

## Workflow
1. `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
   PNG export needs `rsvg-convert` (macOS: `brew install librsvg`) or `pip install cairosvg`.
2. Check `.env` exists with `HF_API_KEY_ID` and `HF_API_KEY_SECRET` (don't open or print it; just check the keys are set).
3. Pick the image model (ask Elie if unsure), run `generate_badge.py` (2–4 variants).
4. Look at every image in `out/art/`. Reject any with text, a busy center, or rows of chocolates. Show Elie the best.
5. `compose_badge.py` on the chosen image. Open `out/final/be-gentle-badge-on-cream.png` and the guide,
   check the type sits in a clean area with breathing room, tune `--center-y` / `--text-width` / `--halo`.
6. Deliver `out/final/` + `brand/current/` together as the logo kit.
