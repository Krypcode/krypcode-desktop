"""Tests for the UI languages: ui/js/i18n.js, app/i18n.py and the bridge's language calls.

Run from the repository root:
    python3 -B -m unittest discover -s tests
"""

import importlib
import json
import os
import re
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import i18n  # noqa: E402
from app.svg_renderer import render_cipher_map_svg  # noqa: E402

PLACEHOLDER = re.compile(r"\{(\w+)\}")
# pywebview 5.3.2 (webview/util.py, parse_file_type) refuses other file type strings.
FILE_FILTER = re.compile(r"^([\w ]+)\((\*(?:\.(?:\w+|\*))*(?:;\*\.\w+)*)\)$")


def read_messages():
    source = (ROOT / "ui/js/i18n.js").read_text(encoding="utf-8")
    block = re.search(r"/\* messages:start \*/(.*)/\* messages:end \*/", source, re.S)
    return json.loads(block.group(1))


class MessagesTests(unittest.TestCase):
    def setUp(self):
        self.messages = read_messages()

    def test_every_language_has_the_same_keys_and_placeholders(self):
        self.assertEqual(sorted(self.messages), sorted(i18n.LANGUAGES))
        english = self.messages["en"]
        for language, texts in self.messages.items():
            self.assertEqual(sorted(texts), sorted(english), language)
            for key, text in texts.items():
                self.assertTrue(text.strip(), (language, key))
                self.assertEqual(
                    sorted(PLACEHOLDER.findall(text)), sorted(PLACEHOLDER.findall(english[key])), (language, key)
                )

    def test_every_key_the_ui_uses_exists(self):
        html = (ROOT / "ui/index.html").read_text(encoding="utf-8")
        script = (ROOT / "ui/js/app.js").read_text(encoding="utf-8")
        used = set(re.findall(r'data-i18n(?:-html|-placeholder|-label)?="([\w.]+)"', html + script))
        used |= set(re.findall(r'"([a-z]+(?:\.[A-Za-z]+)+)"', script))
        self.assertGreater(len(used), 40)
        self.assertEqual(used - set(self.messages["en"]), set())

    def test_language_menu_offers_every_language(self):
        html = (ROOT / "ui/index.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'<option value="(\w+)"', html), list(i18n.LANGUAGES))
        source = (ROOT / "ui/js/i18n.js").read_text(encoding="utf-8")
        self.assertIn('const LANGUAGES = ["en", "ko", "ja"];', source)
        self.assertEqual(i18n.LANGUAGES, ("en", "ko", "ja"))

    def test_english_text_matches_the_page(self):
        html = (ROOT / "ui/index.html").read_text(encoding="utf-8")
        for key, text in re.findall(r'data-i18n="([\w.]+)"[^>]*>([^<]+)<', html):
            self.assertEqual(" ".join(text.split()), self.messages["en"][key], key)


class PythonTextsTests(unittest.TestCase):
    def test_every_language_has_the_same_keys(self):
        for table in (i18n.TEXTS, i18n.PYWEBVIEW_TEXTS):
            self.assertEqual(sorted(table), sorted(i18n.LANGUAGES))
            for language in i18n.LANGUAGES:
                self.assertEqual(sorted(table[language]), sorted(table["en"]), language)

    def test_file_types_pass_pywebviews_filter_rule(self):
        for language, texts in i18n.TEXTS.items():
            for key in ("svg_files", "json_files", "text_files"):
                self.assertRegex(texts[key], FILE_FILTER, (language, key))

    def test_match_language(self):
        self.assertEqual(i18n.match_language(["ko-KR", "en-KR", "ja-KR"]), "ko")
        self.assertEqual(i18n.match_language(["fr-FR", "ja-JP"]), "ja")
        self.assertEqual(i18n.match_language(["ko_KR.UTF-8"]), "ko")
        self.assertEqual(i18n.match_language(["en"]), "en")
        self.assertIsNone(i18n.match_language(["C.UTF-8", "de-DE"]))
        self.assertIsNone(i18n.match_language([]))

    def test_system_language_falls_back_to_english(self):
        with mock.patch.object(i18n, "_preferred_languages", return_value=["de-DE"]):
            self.assertEqual(i18n.system_language(), "en")
        with mock.patch.object(i18n, "_preferred_languages", return_value=["ja-JP"]):
            self.assertEqual(i18n.system_language(), "ja")

    def test_svg_warning_is_in_the_given_language_and_escaped(self):
        cipher_map = {"A": "ab", "B": "cd"}
        self.assertIn("This map is your ONLY key. Save it securely.", render_cipher_map_svg(cipher_map))
        svg = render_cipher_map_svg(cipher_map, warning=i18n.TEXTS["ko"]["map_warning"] + " <&>")
        self.assertIn("이 맵이 유일한 열쇠입니다. 안전하게 보관하세요. &lt;&amp;&gt;", svg)


class BridgeLanguageTests(unittest.TestCase):
    def setUp(self):
        # bridge.py imports pywebview and creates ~/.krypcode on import:
        # stub the module and point HOME at a temporary folder.
        self.home = tempfile.TemporaryDirectory()
        self.window = types.SimpleNamespace(localization=dict(i18n.PYWEBVIEW_TEXTS["en"]))
        webview = types.ModuleType("webview")
        webview.windows = [self.window]
        patches = [
            mock.patch.dict(sys.modules, {"webview": webview}),
            mock.patch.dict(os.environ, {"HOME": self.home.name}),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(self.home.cleanup)
        # Import afresh so the module binds to this test's webview stub.
        sys.modules.pop("app.bridge", None)
        bridge = importlib.import_module("app.bridge")

        self.settings = os.path.join(self.home.name, "settings.json")
        patch = mock.patch.object(bridge, "SETTINGS_FILE", self.settings)
        patch.start()
        self.addCleanup(patch.stop)
        self.bridge_module = bridge

    def test_uses_the_system_language_until_one_is_picked(self):
        with mock.patch.object(self.bridge_module, "system_language", return_value="ko"):
            self.assertEqual(self.bridge_module.Bridge().get_language(), "ko")

    def test_remembers_the_picked_language(self):
        self.assertTrue(self.bridge_module.Bridge().set_language("ja"))
        with mock.patch.object(self.bridge_module, "system_language", return_value="ko"):
            bridge = self.bridge_module.Bridge()
            self.assertEqual(bridge.get_language(), "ja")
        self.assertEqual(bridge._text("json_files"), "JSON ファイル (*.json)")

    def test_updates_pywebviews_dialog_texts(self):
        bridge = self.bridge_module.Bridge()
        bridge.set_language("ko")
        self.assertEqual(self.window.localization["global.cancel"], "취소")
        bridge.set_language("en")
        self.assertEqual(self.window.localization["global.cancel"], "Cancel")

    def test_refuses_an_unknown_language(self):
        bridge = self.bridge_module.Bridge()
        self.assertFalse(bridge.set_language("xx"))
        self.assertFalse(os.path.exists(self.settings))
        self.assertEqual(bridge._text("svg_files"), "SVG Files (*.svg)")

    def test_ignores_a_broken_settings_file(self):
        for content in ["not json", "[]", '{"language": "xx"}']:
            with open(self.settings, "w", encoding="utf-8") as f:
                f.write(content)
            with mock.patch.object(self.bridge_module, "system_language", return_value="en"):
                self.assertEqual(self.bridge_module.Bridge().get_language(), "en", content)


if __name__ == "__main__":
    unittest.main()
