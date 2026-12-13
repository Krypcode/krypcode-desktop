"""
Krypcode Desktop — Offline Cipher Map Generator

A desktop application for generating, building, and translating
Krypcode Cipher Maps. Runs entirely offline using pywebview.

Usage:
    python main.py
"""

import os
import pathlib
import platform
import sys
import webview
from app.bridge import Bridge
from app.i18n import PYWEBVIEW_TEXTS


def _set_mac_icon(icon_path: str) -> None:
    """Set the macOS Dock / app icon via pyobjc.

    pywebview's `icon=` parameter is documented as GTK/Qt-only.
    On macOS (Cocoa backend) we must inject it ourselves through AppKit.
    This function is called as the `func` callback of webview.start(),
    which runs on the GUI thread after the application object is ready.
    """
    try:
        from AppKit import NSApplication, NSImage  # type: ignore
        app = NSApplication.sharedApplication()
        img = NSImage.alloc().initWithContentsOfFile_(icon_path)
        if img:
            app.setApplicationIconImage_(img)
    except Exception:
        pass  # Non-fatal — icon is cosmetic only


def _resolve_base_dir() -> str:
    """Return the directory that contains ui/ and assets/.

    - Normal run (python main.py):  same dir as this file.
    - PyInstaller (--onedir):       sys._MEIPASS
    - py2app .app bundle:           Contents/Resources/
      sys.executable → .../Krypcode.app/Contents/MacOS/Krypcode
      Resources  →    .../Krypcode.app/Contents/Resources/
    """
    if getattr(sys, "frozen", False):
        if hasattr(sys, "_MEIPASS"):
            # PyInstaller bundle (onedir or onefile)
            return sys._MEIPASS
        # py2app bundle — resources are in ../Resources relative to
        # the MacOS launcher binary.
        return os.path.normpath(
            os.path.join(os.path.dirname(sys.executable), "..", "Resources")
        )
    return os.path.dirname(os.path.abspath(__file__))


def main():
    bridge = Bridge()

    base_dir = _resolve_base_dir()
    ui_dir = os.path.join(base_dir, "ui")
    index_path = os.path.join(ui_dir, "index.html")

    # Mac: file:// URI → no internal HTTP server needed (works fully offline).
    # Windows: pass the file path directly → pywebview uses its built-in server,
    #          which avoids EdgeChromium security restrictions on file:// + js_api.
    if platform.system() == "Darwin":
        url = pathlib.Path(index_path).as_uri()
        icon_path = os.path.join(base_dir, "assets", "krypcode.icns")
    else:
        url = index_path
        icon_path = os.path.join(base_dir, "assets", "krypcode.ico")

    window = webview.create_window(
        title="Krypcode Desktop",
        url=url,
        js_api=bridge,
        width=960,
        height=900,
        min_size=(800, 700),
        resizable=True,
        text_select=True,
        localization=PYWEBVIEW_TEXTS[bridge.get_language()],
    )

    if platform.system() == "Darwin" and os.path.exists(icon_path):
        # macOS: inject icon via AppKit after GUI loop starts
        webview.start(func=_set_mac_icon, args=[icon_path], debug=False)
    else:
        # Windows/Linux: pywebview's built-in icon= works for GTK/Qt
        icon_arg = icon_path if os.path.exists(icon_path) else None
        webview.start(icon=icon_arg, debug=False)


if __name__ == "__main__":
    main()

