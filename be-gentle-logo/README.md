# Be Gentle logo kit — Claude Code project

1. Unzip, open a terminal in this folder.
2. Copy `.env.example` to `.env` and put your Higgsfield API key ID and secret in it (from console.higgsfield.ai).
3. Start Claude Code here (`claude`) and paste the prompt from `PROMPT.md`.

Manual run, without Claude Code:

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python scripts/generate_badge.py --count 2
    python scripts/compose_badge.py out/art/<best-image>.png

Fonts: Montserrat, SIL Open Font License (fonts/OFL.txt).
