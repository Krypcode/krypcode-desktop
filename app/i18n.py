"""
UI language for Krypcode Desktop: English, Korean or Japanese.

The page text lives in ui/js/i18n.js. This module picks the language and
holds the few texts the Python side shows itself: the warning in a saved
Cipher Map image, the file type names in save dialogs, and pywebview's own
dialog buttons (keys from webview/localization.py).
"""

import locale
import os
import sys

LANGUAGES = ("en", "ko", "ja")
DEFAULT_LANGUAGE = "en"

TEXTS = {
    "en": {
        "map_warning": "This map is your ONLY key. Save it securely.",
        "svg_files": "SVG Files (*.svg)",
        "json_files": "JSON Files (*.json)",
        "text_files": "Text Files (*.txt)",
    },
    "ko": {
        "map_warning": "이 맵이 유일한 열쇠입니다. 안전하게 보관하세요.",
        "svg_files": "SVG 파일 (*.svg)",
        "json_files": "JSON 파일 (*.json)",
        "text_files": "텍스트 파일 (*.txt)",
    },
    "ja": {
        "map_warning": "このマップが唯一の鍵です。安全に保管してください。",
        "svg_files": "SVG ファイル (*.svg)",
        "json_files": "JSON ファイル (*.json)",
        "text_files": "テキスト ファイル (*.txt)",
    },
}

# pywebview's dialog texts. The macOS app menu is left in English: pywebview
# writes the app name after "About", "Hide" and "Quit", which does not fit
# Korean or Japanese word order.
PYWEBVIEW_TEXTS = {
    "en": {
        "global.ok": "OK",
        "global.cancel": "Cancel",
        "global.quit": "Quit",
        "global.quitConfirmation": "Do you really want to quit?",
        "global.saveFile": "Save file",
        "windows.fileFilter.allFiles": "All files",
        "windows.fileFilter.otherFiles": "Other file types",
    },
    "ko": {
        "global.ok": "확인",
        "global.cancel": "취소",
        "global.quit": "종료",
        "global.quitConfirmation": "정말 종료할까요?",
        "global.saveFile": "파일 저장",
        "windows.fileFilter.allFiles": "모든 파일",
        "windows.fileFilter.otherFiles": "기타 파일 형식",
    },
    "ja": {
        "global.ok": "OK",
        "global.cancel": "キャンセル",
        "global.quit": "終了",
        "global.quitConfirmation": "本当に終了しますか？",
        "global.saveFile": "ファイルを保存",
        "windows.fileFilter.allFiles": "すべてのファイル",
        "windows.fileFilter.otherFiles": "その他のファイル形式",
    },
}


def match_language(tags) -> str | None:
    """The first supported language in a list of tags such as "ko-KR" or "ja_JP.UTF-8"."""
    for tag in tags:
        code = str(tag).replace("_", "-").split("-")[0].split(".")[0].lower()
        if code in LANGUAGES:
            return code
    return None


def system_language() -> str:
    """The user's system language if the app has it, else English."""
    return match_language(_preferred_languages()) or DEFAULT_LANGUAGE


def _preferred_languages() -> list[str]:
    if sys.platform == "darwin":
        # Finder starts apps without LANG, so ask macOS for the user's list.
        try:
            from Foundation import NSLocale  # type: ignore

            return [str(tag) for tag in NSLocale.preferredLanguages()]
        except Exception:
            pass
    elif sys.platform == "win32":
        try:
            import ctypes

            name = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())
            if name:
                return [name]
        except Exception:
            pass
    return [os.environ[name] for name in ("LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(name)]
