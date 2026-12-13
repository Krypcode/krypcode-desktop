"""
Bridge between JavaScript UI and Python backend.
Exposed to JS via pywebview's js_api.
"""

import json
import os
import webview

from .cipher import (
    CHARACTERS,
    decode_with_cipher_map,
    encode_with_cipher_map,
    fill_codes,
    generate_cipher_map,
)
from .svg_renderer import render_cipher_map_svg

# Store thread data in user home directory so it survives app packaging.
# Mac: ~/.krypcode/thread.json  |  Windows: %USERPROFILE%/.krypcode/thread.json
_DATA_DIR = os.path.join(os.path.expanduser("~"), ".krypcode")
os.makedirs(_DATA_DIR, exist_ok=True)
THREAD_FILE = os.path.join(_DATA_DIR, "thread.json")


class Bridge:
    """API bridge exposed to the frontend via window.pywebview.api"""

    def generate_map(self) -> str:
        """Generate a random Cipher Map. Returns JSON string."""
        try:
            cipher_map = generate_cipher_map()
            return json.dumps(cipher_map)
        except Exception as e:
            return json.dumps({"error": f"Failed to generate map: {e}"})

    def random_codes(self, used_json: str, count: int) -> str:
        """Random codes for empty Builder cells, clear of the used codes and of each other.
        Returns a JSON array string."""
        try:
            used = json.loads(used_json)
            if not isinstance(used, list) or not all(isinstance(code, str) for code in used):
                raise ValueError("used codes must be a list of strings")
            count = max(0, min(int(count), len(CHARACTERS)))
            return json.dumps(fill_codes(used, count))
        except (ValueError, TypeError) as e:
            return json.dumps({"error": f"Failed to generate codes: {e}"})

    def encode_text(self, text: str, cipher_map_json: str) -> str:
        """Encode plaintext using a Cipher Map."""
        try:
            cipher_map = json.loads(cipher_map_json)
        except json.JSONDecodeError as e:
            return json.dumps({"error": f"Invalid cipher map JSON: {e}"})
        try:
            return encode_with_cipher_map(text, cipher_map)
        except Exception as e:
            return json.dumps({"error": f"Encoding failed: {e}"})

    def decode_text(self, encoded_text: str, cipher_map_json: str) -> str:
        """Decode encoded text using a Cipher Map (reverse mapping)."""
        try:
            cipher_map = json.loads(cipher_map_json)
        except json.JSONDecodeError as e:
            return json.dumps({"error": f"Invalid cipher map JSON: {e}"})
        try:
            return decode_with_cipher_map(encoded_text, cipher_map)
        except Exception as e:
            return json.dumps({"error": f"Decoding failed: {e}"})

    def save_svg(self, cipher_map_json: str) -> bool:
        """Render Cipher Map as SVG and save to file via dialog."""
        try:
            cipher_map = json.loads(cipher_map_json)
        except json.JSONDecodeError:
            return False
        try:
            svg_content = render_cipher_map_svg(cipher_map)
        except Exception:
            return False

        try:
            result = webview.windows[0].create_file_dialog(
                webview.SAVE_DIALOG,
                file_types=("SVG Files (*.svg)",),
                save_filename="krypcode-cipher-map.svg",
            )
        except Exception:
            return False

        if result:
            path = result if isinstance(result, str) else result[0]
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(svg_content)
                return True
            except OSError:
                return False
        return False

    def save_json(self, cipher_map_json: str) -> bool:
        """Save Cipher Map as JSON file via dialog."""
        try:
            cipher_map = json.loads(cipher_map_json)
        except json.JSONDecodeError:
            return False

        try:
            result = webview.windows[0].create_file_dialog(
                webview.SAVE_DIALOG,
                file_types=("JSON Files (*.json)",),
                save_filename="krypcode-cipher-map.json",
            )
        except Exception:
            return False

        if result:
            path = result if isinstance(result, str) else result[0]
            try:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(cipher_map, f, indent=2)
                return True
            except OSError:
                return False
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
        """Open file dialog to load a JSON Cipher Map. Returns JSON string or empty string on failure."""
        try:
            result = webview.windows[0].create_file_dialog(
                webview.OPEN_DIALOG,
                file_types=("JSON Files (*.json)",),
            )
        except Exception:
            return ""

        if not result:
            return ""

        path = result[0] if isinstance(result, (list, tuple)) else result
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            data = json.loads(content)
            if isinstance(data, dict) and len(data) > 0:
                return json.dumps(data)
            return json.dumps({"error": "File does not contain a valid cipher map object."})
        except (OSError, json.JSONDecodeError) as e:
            return json.dumps({"error": f"Failed to load file: {e}"})
