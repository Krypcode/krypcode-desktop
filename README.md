# Krypcode Desktop

Offline Cipher Map generator, builder, and translator. No internet required.

This file can be downloaded as a DMG or EXE file from this link:
https://krypcode.com/krypcode-desktop/

## Quick Start

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate   # Mac/Linux
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

## Features

| Tab | Function |
|-----|----------|
| **Generate** | Create a random Cipher Map → save as SVG/JSON → encrypt text |
| **Builder** | Manually define each character mapping → encrypt with your custom map |
| **Translate** | Upload a JSON Cipher Map → paste encrypted text → decode to original |

## Tech Stack

- **Python 3.10+**
- **pywebview** — lightweight desktop window using system WebView
- No internet, no server, no data storage

## Packaging (Optional)

```bash
pip install pyinstaller

# Mac
pyinstaller --onefile --windowed --name "Krypcode Desktop" main.py

# Windows
pyinstaller --onefile --windowed --name "Krypcode Desktop" --icon=icon.ico main.py
```

## License

MIT
