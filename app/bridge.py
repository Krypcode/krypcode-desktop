"""
Bridge between JavaScript UI and Python backend.
Exposed to JS via pywebview's js_api.
"""

import json
import os
import webview

from .cipher import generate_cipher_map, encode_with_cipher_map, decode_with_cipher_map
from .svg_renderer import render_cipher_map_svg

# Store thread next to main.py (one level up from app/)
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THREAD_FILE = os.path.join(_BASE_DIR, "thread.json")


class Bridge:
    """API bridge exposed to the frontend via window.pywebview.api"""

    def generate_map(self) -> str:
        """Generate a random Cipher Map. Returns JSON string."""
        cipher_map = generate_cipher_map()
        return json.dumps(cipher_map)

    def encode_text(self, text: str, cipher_map_json: str) -> str:
        """Encode plaintext using a Cipher Map."""
        cipher_map = json.loads(cipher_map_json)
        return encode_with_cipher_map(text, cipher_map)

    def decode_text(self, encoded_text: str, cipher_map_json: str) -> str:
        """Decode encoded text using a Cipher Map (reverse mapping)."""
        cipher_map = json.loads(cipher_map_json)
        return decode_with_cipher_map(encoded_text, cipher_map)

    def save_svg(self, cipher_map_json: str) -> bool:
        """Render Cipher Map as SVG and save to file via dialog."""
        cipher_map = json.loads(cipher_map_json)
        svg_content = render_cipher_map_svg(cipher_map)

        result = webview.windows[0].create_file_dialog(
            webview.SAVE_DIALOG,
            file_types=("SVG Files (*.svg)",),
            save_filename="krypcode-cipher-map.svg",
        )

        if result:
            path = result if isinstance(result, str) else result[0]
            with open(path, "w", encoding="utf-8") as f:
                f.write(svg_content)
            return True
        return False

    def save_json(self, cipher_map_json: str) -> bool:
        """Save Cipher Map as JSON file via dialog."""
        result = webview.windows[0].create_file_dialog(
            webview.SAVE_DIALOG,
            file_types=("JSON Files (*.json)",),
            save_filename="krypcode-cipher-map.json",
        )

        if result:
            path = result if isinstance(result, str) else result[0]
            cipher_map = json.loads(cipher_map_json)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(cipher_map, f, indent=2)
            return True
        return False

    def persist_thread(self, thread_json: str) -> bool:
        """Auto-save thread array to thread.json after every change."""
        try:
            data = json.loads(thread_json)
            with open(THREAD_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False

    def load_thread(self) -> str:
        """Load persisted thread from thread.json on startup. Returns JSON array string."""
        if not os.path.exists(THREAD_FILE):
            return "[]"
        try:
            with open(THREAD_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return json.dumps(data)
        except Exception:
            pass
        return "[]"

    def save_thread(self, content: str) -> bool:
        """Export the full thread as a plain text file via save dialog."""
        result = webview.windows[0].create_file_dialog(
            webview.SAVE_DIALOG,
            file_types=("Text Files (*.txt)",),
            save_filename="krypcode-thread.txt",
        )

        if result:
            path = result if isinstance(result, str) else result[0]
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        return False

    def load_json_file(self) -> str:
        """Open file dialog to load a JSON Cipher Map. Returns JSON string or empty."""
        result = webview.windows[0].create_file_dialog(
            webview.OPEN_DIALOG,
            file_types=("JSON Files (*.json)",),
        )

        if result:
            path = result[0] if isinstance(result, (list, tuple)) else result
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            # Validate it's a proper cipher map
            data = json.loads(content)
            if isinstance(data, dict) and len(data) > 0:
                return json.dumps(data)
        return ""
