Paste this into Claude Code from the project folder:

---

Read CLAUDE.md and BRAND.md, and look at every image in references/. We're making the main "Be Gentle" badge logo: a rich 3D artwork generated with the Higgsfield API, with the name added as vector Montserrat text and X clear space by scripts/compose_badge.py.

1. Set up a venv, install requirements.txt, and make sure PNG export works (rsvg-convert or cairosvg).
2. Check that .env has HF_API_KEY_ID and HF_API_KEY_SECRET set. Never print, log or commit the key.
3. Help me pick the best general-purpose image model in my Higgsfield console for a glossy 3D product illustration. Read its docs page, then update the model path and any extra fields (square 1:1, highest resolution, and reference images if the model supports them, using references/original-1-bow-roses.jpg and references/original-2-drip.jpg as style references only).
4. Run scripts/generate_badge.py for 3 variants using prompts/badge-art.txt. Look at each image yourself. Reject any with text, a busy center, chocolates in rows, or a cluttered composition. Adjust the prompt and regenerate if none is good. Keep total spend under 10 generations unless I say otherwise.
5. Show me the best 1–2 and wait for my pick.
6. Run scripts/compose_badge.py on my pick. Check be-gentle-badge-on-cream.png and the guide: the type must sit in a clean area with breathing room, and must not touch the bow, drips or chocolates. Tune --center-y, --text-width and --halo until it looks right.
7. Put the final logo kit in out/kit/: the badge files from out/final/ plus everything in brand/current/, and zip it.
