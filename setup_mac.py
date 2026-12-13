"""
setup_mac.py — py2app build script for Krypcode Desktop (macOS)

Usage:
    source venv/bin/activate
    pip install py2app
    python setup_mac.py py2app

Output: dist/Krypcode.app
Then package as DMG:
    brew install create-dmg          # one-time
    create-dmg \\
        --volname "Krypcode" \\
        --volicon "assets/krypcode.icns" \\
        --window-size 600 400 \\
        --icon-size 128 \\
        --icon "Krypcode.app" 175 190 \\
        --hide-extension "Krypcode.app" \\
        --app-drop-link 425 190 \\
        "dist/Krypcode.dmg" \\
        "dist/Krypcode.app"
"""

import os
from setuptools import setup


# ── helpers ──────────────────────────────────────────────────────────────────

def collect_data_files(source_root: str):
    """Walk source_root and return py2app-style (dest, [files]) tuples.

    The destination mirrors the source structure inside Contents/Resources/,
    so ui/css/app.css → Resources/ui/css/app.css, matching the path that
    _resolve_base_dir() in main.py will construct at runtime.
    """
    entries = []
    for root, _dirs, files in os.walk(source_root):
        if not files:
            continue
        dest = root  # e.g. 'ui', 'ui/css', 'ui/js'
        entries.append((dest, [os.path.join(root, f) for f in files]))
    return entries


# ── configuration ─────────────────────────────────────────────────────────────

APP = ["main.py"]

DATA_FILES = (
    collect_data_files("ui")
    + [("assets", ["assets/krypcode.icns"])]
)

OPTIONS = {
    # ── bundle behaviour ──
    "argv_emulation": False,       # Don't emulate argv via Apple Events
    "iconfile": "assets/krypcode.icns",

    # ── Python packages to bundle ──
    "packages": [
        "webview",
        "app",       # app.bridge / app.cipher / app.svg_renderer
        "bottle",
        "proxy_tools",
    ],
    "includes": [
        "AppKit",
        "Foundation",
        "WebKit",
        "objc",
        "typing_extensions",
    ],
    "excludes": ["tkinter", "PyQt5", "PyQt6", "wx", "gi"],

    # ── Info.plist ──
    "plist": {
        "CFBundleName": "Krypcode",
        "CFBundleDisplayName": "Krypcode Desktop",
        "CFBundleIdentifier": "com.krypcode.desktop",
        "CFBundleVersion": "1.1.0",
        "CFBundleShortVersionString": "1.1.0",
        "CFBundleExecutable": "Krypcode",
        # The UI handles these languages itself (ui/js/i18n.js); listing them
        # lets macOS show its own panels, such as the save dialog, in Korean
        # or Japanese too.
        "CFBundleDevelopmentRegion": "en",
        "CFBundleLocalizations": ["en", "ko", "ja"],
        "NSHighResolutionCapable": True,
        "NSRequiresAquaSystemAppearance": False,  # Allow dark mode
        "LSMinimumSystemVersion": "10.14",
        "NSHumanReadableCopyright": "© 2025 Krypcode",
    },

    "semi_standalone": False,
    "site_packages": False,
}

setup(
    name="Krypcode",
    app=APP,
    data_files=DATA_FILES,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
