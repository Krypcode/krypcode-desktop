"""
Krypcode Desktop — Offline Cipher Map Generator

A desktop application for generating, building, and translating
Krypcode Cipher Maps. Runs entirely offline using pywebview.

Usage:
    python main.py
"""

import os
import pathlib
import webview
from app.bridge import Bridge


def main():
    bridge = Bridge()

    ui_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui")

    # Use file:// URI directly so pywebview's internal HTTP server
    # is NOT used — this makes the app work with no network at all.
    index_uri = pathlib.Path(os.path.join(ui_dir, "index.html")).as_uri()

    window = webview.create_window(
        title="Krypcode Desktop",
        url=index_uri,
        js_api=bridge,
        width=960,
        height=900,
        resizable=True,
        text_select=True,
    )

    webview.start(debug=False)


if __name__ == "__main__":
    main()
