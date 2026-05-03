"""
Cipher Map Generator & Encoder/Decoder
Ported from krypcode-core/assets/js/crypto.js

Generates a random character mapping table (Cipher Map).
Each of A-Z and 0-9 is assigned a unique random code (2-4 lowercase chars + digits).
"""

import random
import string

CHARACTERS = string.ascii_uppercase + string.digits  # A-Z, 0-9 (36 chars)
CODE_CHARS = string.ascii_lowercase + string.digits   # a-z, 0-9


def _generate_random_code() -> str:
    """Generate a random code of 2-4 characters (lowercase + digits)."""
    length = random.randint(2, 4)
    return "".join(random.choice(CODE_CHARS) for _ in range(length))


def _has_prefix_conflict(new_code: str, existing_codes: set[str]) -> bool:
    """Check if new_code is a prefix of, or prefixed by, any existing code."""
    for existing in existing_codes:
        if new_code.startswith(existing) or existing.startswith(new_code):
            return True
    return False


def generate_cipher_map() -> dict[str, str]:
    """
    Generate a random, prefix-free Cipher Map.

    Prefix-free means no code is a prefix of another code,
    which guarantees unambiguous decoding.

    Returns:
        dict: e.g. {"A": "x7k", "B": "m2", "C": "qp9f", ...}
    """
    used_codes: set[str] = set()
    cipher_map: dict[str, str] = {}

    for char in CHARACTERS:
        code = _generate_random_code()
        while code in used_codes or _has_prefix_conflict(code, used_codes):
            code = _generate_random_code()
        used_codes.add(code)
        cipher_map[char] = code

    return cipher_map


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
    Uses greedy longest-first matching.
    """
    reverse_map = {code: char for char, code in cipher_map.items()}
    result = []
    i = 0

    while i < len(encoded_text):
        ch = encoded_text[i]
        # Code characters are lowercase letters and digits
        if ch.islower() or ch.isdigit():
            matched = False
            for length in [4, 3, 2]:
                if i + length <= len(encoded_text):
                    segment = encoded_text[i:i + length]
                    if segment in reverse_map:
                        result.append(reverse_map[segment])
                        i += length
                        matched = True
                        break
            if not matched:
                result.append(ch)
                i += 1
        else:
            # Unmapped character (space, punctuation, etc.)
            result.append(ch)
            i += 1

    return "".join(result)
