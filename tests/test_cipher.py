"""Tests for the cipher core (app/cipher.py) and the Builder's random-code bridge.

Run from the repository root:
    python3 -B -m unittest discover -s tests
"""

import json
import os
import random
import re
import string
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import cipher  # noqa: E402

CODE_RE = re.compile(r"^[a-z0-9]{2,4}$")


def is_prefix_free(codes):
    return all(i == j or not b.startswith(a) for i, a in enumerate(codes) for j, b in enumerate(codes))


class CipherMapTests(unittest.TestCase):
    def test_maps_cover_all_characters_with_valid_unique_prefix_free_codes(self):
        for _ in range(2000):
            cipher_map = cipher.generate_cipher_map()
            self.assertEqual(sorted(cipher_map), sorted(cipher.CHARACTERS))
            codes = list(cipher_map.values())
            for code in codes:
                self.assertRegex(code, CODE_RE)
            self.assertEqual(len(set(codes)), 36)
            self.assertTrue(is_prefix_free(codes), codes)

    def test_code_lengths_2_3_and_4_all_occur(self):
        lengths = {len(cipher.random_code()) for _ in range(500)}
        self.assertEqual(lengths, {2, 3, 4})

    def test_maps_do_not_depend_on_the_random_module(self):
        # The old generator used `random`, so seeding it repeated the map.
        random.seed(1234)
        first = cipher.generate_cipher_map()
        random.seed(1234)
        self.assertNotEqual(cipher.generate_cipher_map(), first)


class FillCodesTests(unittest.TestCase):
    def test_new_codes_avoid_the_used_codes_and_each_other(self):
        used = ["ab", "x9z", "q1"]
        for _ in range(500):
            new_codes = cipher.fill_codes(used, 10)
            self.assertEqual(len(new_codes), 10)
            for code in new_codes:
                self.assertRegex(code, CODE_RE)
            self.assertTrue(is_prefix_free(used + new_codes))

    def test_conflicts(self):
        used = ["ab", "x9z", "q1"]
        self.assertTrue(cipher.conflicts("abc", used))
        self.assertTrue(cipher.conflicts("a", used))
        self.assertTrue(cipher.conflicts("ab", used))
        self.assertFalse(cipher.conflicts("ba", used))

    def test_empty_used_codes_are_ignored(self):
        # An empty string is the start of every code, so it must not count.
        self.assertEqual(len(cipher.fill_codes(["", "ab", ""], 3)), 3)


class EncodeDecodeTests(unittest.TestCase):
    def test_encoding_keeps_punctuation_and_whitespace_and_ignores_case(self):
        cipher_map = {"H": "9xq", "E": "k3m", "L": "p7z", "O": "a2f"}
        self.assertEqual(cipher.encode_with_cipher_map("HELLO", cipher_map), "9xqk3mp7zp7za2f")
        self.assertEqual(
            cipher.encode_with_cipher_map("hello, OH!\n", cipher_map), "9xqk3mp7zp7za2f, a2f9xq!\n"
        )

    def test_encrypt_then_decode_gives_back_the_message_upper_cased(self):
        alphabet = string.ascii_letters + string.digits + " .,!?;:'\"()-\n"
        for _ in range(500):
            message = "".join(random.choice(alphabet) for _ in range(random.randint(1, 80)))
            cipher_map = cipher.generate_cipher_map()
            encrypted = cipher.encode_with_cipher_map(message, cipher_map)
            self.assertEqual(cipher.decode_with_cipher_map(encrypted, cipher_map), message.upper())

    def test_decoding_ignores_case_like_the_web_translator(self):
        cipher_map = {"H": "9xq", "I": "k3"}
        self.assertEqual(cipher.decode_with_cipher_map("9XQK3, 9xqk3!", cipher_map), "HI, HI!")

    def test_decoding_tries_longer_codes_first(self):
        # Maps made before the prefix rule can contain ab and abc; like the web,
        # the longest code wins.
        cipher_map = {"A": "ab", "B": "abc", "C": "cd"}
        self.assertEqual(cipher.decode_with_cipher_map("abccd", cipher_map), "BC")

    def test_unknown_letters_and_other_characters_pass_through(self):
        cipher_map = {"A": "x1"}
        self.assertEqual(cipher.decode_with_cipher_map("x1 zz 한글 x1", cipher_map), "A zz 한글 A")


class BridgeRandomCodesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # bridge.py imports pywebview and creates ~/.krypcode on import:
        # stub the module and point HOME at a temporary folder.
        cls.home = tempfile.TemporaryDirectory()
        cls.patches = [
            mock.patch.dict(sys.modules, {"webview": types.ModuleType("webview")}),
            mock.patch.dict(os.environ, {"HOME": cls.home.name}),
        ]
        for patch in cls.patches:
            patch.start()
        from app.bridge import Bridge

        cls.bridge = Bridge()

    @classmethod
    def tearDownClass(cls):
        for patch in reversed(cls.patches):
            patch.stop()
        cls.home.cleanup()

    def test_returns_codes_clear_of_the_used_ones(self):
        used = ["ab", "x9z", ""]
        codes = json.loads(self.bridge.random_codes(json.dumps(used), 5))
        self.assertEqual(len(codes), 5)
        self.assertTrue(is_prefix_free(["ab", "x9z"] + codes))

    def test_count_is_capped_at_36(self):
        self.assertEqual(len(json.loads(self.bridge.random_codes("[]", 500))), 36)
        self.assertEqual(json.loads(self.bridge.random_codes("[]", -3)), [])

    def test_bad_input_gives_an_error(self):
        for used_json in ["not json", '{"A": "ab"}', "[1, 2]"]:
            self.assertIn("error", json.loads(self.bridge.random_codes(used_json, 3)))
        self.assertIn("error", json.loads(self.bridge.random_codes("[]", "x")))


if __name__ == "__main__":
    unittest.main()
