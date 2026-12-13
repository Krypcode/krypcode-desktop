"""
Cipher Map Generator & Encoder/Decoder
Same rules as the web app (krypcode-web static/js/crypto.js and translator.js).

Generates a random character mapping table (Cipher Map).
Each of A-Z and 0-9 is assigned a unique random code (2-4 lowercase chars + digits).
Codes are prefix-free (no code starts with another code), so encrypted text
always decodes unambiguously. Randomness comes from the `secrets` module,
a cryptographically secure generator.
"""

import secrets
import string
from collections.abc import Iterable

CHARACTERS = string.ascii_uppercase + string.digits  # A-Z, 0-9 (36 chars)
CODE_CHARS = string.ascii_lowercase + string.digits   # a-z, 0-9


def random_code() -> str:
    """Generate a random code of 2-4 characters (lowercase + digits)."""
    length = 2 + secrets.randbelow(3)
    return "".join(secrets.choice(CODE_CHARS) for _ in range(length))


def conflicts(code: str, codes: Iterable[str]) -> bool:
    """True if code equals, starts with, or is the start of any of codes."""
    return any(other.startswith(code) or code.startswith(other) for other in codes)


def unique_code(codes: list[str]) -> str:
    """A random code that does not conflict with any of codes (all non-empty)."""
    while True:
        code = random_code()
        if not conflicts(code, codes):
            return code


def fill_codes(used: Iterable[str], count: int) -> list[str]:
    """count new codes that conflict neither with the used codes nor with each other."""
    taken = [code for code in used if code]
    new_codes = []
    for _ in range(count):
        code = unique_code(taken)
        taken.append(code)
        new_codes.append(code)
    return new_codes


def generate_cipher_map() -> dict[str, str]:
    """
    Generate a random, prefix-free Cipher Map.

    Prefix-free means no code is a prefix of another code,
    which guarantees unambiguous decoding.

    Returns:
        dict: e.g. {"A": "x7k", "B": "m2", "C": "qp9f", ...}
    """
    return dict(zip(CHARACTERS, fill_codes([], len(CHARACTERS))))


def encode_with_cipher_map(text: str, cipher_map: dict[str, str]) -> str:
    """
    Encode text using a Cipher Map.
    Unmapped characters (spaces, punctuation) are preserved as-is.
    """
    encoded = []
    for char in text.upper():
        if char in cipher_map:
            encoded.append(cipher_map[char])
        else:
            encoded.append(char)
    return "".join(encoded)


def decode_with_cipher_map(encoded_text: str, cipher_map: dict[str, str]) -> str:
    """
    Decode encoded text using a Cipher Map (reverse mapping).
    Same rules as the web Translator: at each letter or digit the longest code
    that starts there wins, ignoring case. Other characters, and letters or
    digits where no code starts, are kept as they are.
    """
    reverse_map = {code.lower(): char for char, code in cipher_map.items() if code}
    codes = sorted(reverse_map, key=len, reverse=True)
    result = []
    i = 0

    while i < len(encoded_text):
        ch = encoded_text[i]
        if ch.isascii() and ch.isalnum():
            for code in codes:
                if encoded_text[i:i + len(code)].lower() == code:
                    result.append(reverse_map[code])
                    i += len(code)
                    break
            else:
                result.append(ch)
                i += 1
        else:
            # Unmapped character (space, punctuation, etc.)
            result.append(ch)
            i += 1

    return "".join(result)
