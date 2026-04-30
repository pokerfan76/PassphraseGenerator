# User-Friendly Passphrase Generator App

A privacy-focused passphrase generator with a lightweight Flask backend and React-based frontend.

## Highlights
- 3-5 word passphrase generation from cryptographically random word picks.
- Language support: English and Spanish.
- Themes: generic, nature, technology.
- Optional separators, capitalization styles, numbers, symbols, and emojis.
- Live entropy/strength analysis with NIST-like and OWASP-like indicators.
- Clipboard copy with configurable auto-clear timer.
- Password-manager-friendly JSON export.
- Dark/light mode, responsive UI, and offline PWA support.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`.

## Privacy model
- Generated passphrases are produced server-side using `secrets.randbelow`.
- The app does not log, store, or persist generated passphrases.
- Clipboard auto-clear reduces accidental exposure.

## Notes on standards
- Compliance indicators are educational heuristics (`nist_like`, `owasp_like`) based on entropy and length.
- For strict enterprise policy mapping, integrate your org's specific controls.
