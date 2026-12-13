#!/usr/bin/env bash
# build_mac.sh — Full Krypcode Desktop macOS build pipeline
#
# Usage:
#   source venv/bin/activate
#   bash build_mac.sh
#
# Output: dist/Krypcode.dmg

set -euo pipefail

APP="dist/Krypcode.app"
FRAMEWORKS="$APP/Contents/Frameworks"
DYNLOAD="$APP/Contents/Resources/lib/python3.10/lib-dynload"
RPATH="@executable_path/../Frameworks"

# ── Find the base Python lib dir (works inside a venv or bare Python) ──────
# When running inside a venv, sys.prefix → venv dir, not the base Python.
# pyvenv.cfg's "home" key points to the real Python's bin/; go up one level → lib/.
VENV_CFG="$(python3 -c "import sys; print(sys.prefix)")/pyvenv.cfg"
if [ -f "$VENV_CFG" ]; then
  BASE_PYTHON_BIN="$(grep '^home' "$VENV_CFG" | cut -d= -f2 | tr -d ' ')"
  BASE_PYTHON_PREFIX="$(dirname "$BASE_PYTHON_BIN")"
  CONDA_LIB="$BASE_PYTHON_PREFIX/lib"
else
  CONDA_LIB="$(python3 -c "import sys; print(sys.prefix)")/lib"
fi
echo "  Using dylib source: $CONDA_LIB"

# ═══════════════════════════════════════════════════════════
# 1. Clean & build
# ═══════════════════════════════════════════════════════════
echo "▶ Cleaning previous build..."
rm -rf build dist

echo "▶ Running py2app..."
python setup_mac.py py2app

# ═══════════════════════════════════════════════════════════
# 2. Fix missing dylibs
#    Anaconda Python links against its own private dylibs.
#    py2app doesn't pick them up automatically → copy + relink.
# ═══════════════════════════════════════════════════════════
echo "▶ Fixing missing dylibs..."

fix_lib() {
  local lib_name="$1"
  local src="$CONDA_LIB/$lib_name"
  local dst="$FRAMEWORKS/$lib_name"
  if [ ! -f "$src" ]; then echo "  ⚠ $lib_name not found in $CONDA_LIB, skipping"; return; fi
  if [ -f "$dst" ]; then echo "  already: $lib_name"; return; fi
  cp "$src" "$dst"
  install_name_tool -id "$RPATH/$lib_name" "$dst"
  echo "  + $lib_name"
}

fix_dep() {
  local binary="$1"
  local old_ref="$2"
  local lib_name
  lib_name="$(basename "$old_ref")"
  install_name_tool -change "$old_ref" "$RPATH/$lib_name" "$binary" 2>/dev/null \
    && echo "    fixed $lib_name in $(basename "$binary")"
}

# Required dylibs (Anaconda Python 3.10 on macOS)
REQUIRED_LIBS=(
  libffi.8.dylib
  libssl.1.1.dylib
  libcrypto.1.1.dylib
  libz.1.dylib
  liblzma.5.dylib
  libbz2.dylib
)

for lib in "${REQUIRED_LIBS[@]}"; do
  fix_lib "$lib"
done

# Fix libcrypto reference inside libssl
if [ -f "$FRAMEWORKS/libssl.1.1.dylib" ] && [ -f "$FRAMEWORKS/libcrypto.1.1.dylib" ]; then
  install_name_tool -change \
    "@rpath/libcrypto.1.1.dylib" \
    "$RPATH/libcrypto.1.1.dylib" \
    "$FRAMEWORKS/libssl.1.1.dylib" 2>/dev/null || true
fi

# Scan all .so files for @rpath references and relink
echo "▶ Relinking @rpath references in .so files..."
while IFS= read -r -d '' so; do
  while IFS= read -r dep; do
    dep="${dep%%(*}"   # strip trailing " (compat..."
    dep="${dep// /}"   # trim whitespace
    [[ "$dep" != @rpath/* ]] && continue
    lib_name="$(basename "$dep")"
    # If not yet copied, try to grab from CONDA_LIB
    if [ ! -f "$FRAMEWORKS/$lib_name" ]; then
      fix_lib "$lib_name"
    fi
    [ -f "$FRAMEWORKS/$lib_name" ] && fix_dep "$so" "$dep"
  done < <(otool -L "$so" 2>/dev/null | tail -n +2 | awk '{print $1}')
done < <(find "$APP/Contents/Resources/lib" -name "*.so" -print0)

# ═══════════════════════════════════════════════════════════
# 3. Patch webview/platforms/cocoa.py
#    pywebview calls _objc.__file__ which is missing in py2app
#    frozen bundles for C-extension modules.
# ═══════════════════════════════════════════════════════════
echo "▶ Patching webview/platforms/cocoa.py..."
COCOA="$APP/Contents/Resources/lib/python3.10/webview/platforms/cocoa.py"

python3 - "$COCOA" <<'PYEOF'
import sys, pathlib

path = pathlib.Path(sys.argv[1])
src = path.read_text()

OLD = '_objc_so = ctypes.cdll.LoadLibrary(_objc.__file__)'
NEW = (
    'import importlib.util as _ilu, os as _os\n'
    '_objc_so_path = getattr(_objc, "__file__", None)\n'
    'if not _objc_so_path:\n'
    '    _spec = _ilu.find_spec("objc._objc")\n'
    '    _objc_so_path = _spec.origin if (_spec and _spec.origin) else _os.path.join(\n'
    '        _os.path.dirname(_ilu.__file__), "..", "lib-dynload", "objc", "_objc.so")\n'
    '_objc_so = ctypes.cdll.LoadLibrary(_os.path.abspath(_objc_so_path))'
)

if OLD in src:
    path.write_text(src.replace(OLD, NEW))
    print("  patched OK")
else:
    print("  already patched or pattern changed — skipping")
PYEOF

# ═══════════════════════════════════════════════════════════
# 4. Sign again
#    Steps 2 and 3 change files after py2app signed the bundle, which
#    leaves the signature invalid, and macOS calls a downloaded copy
#    "damaged". Sign it again (ad hoc: there is no Developer ID).
# ═══════════════════════════════════════════════════════════
echo "▶ Signing (ad hoc)..."
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict "$APP"

# ═══════════════════════════════════════════════════════════
# 5. Package as DMG
# ═══════════════════════════════════════════════════════════
echo "▶ Creating DMG..."
create-dmg \
  --volname "Krypcode" \
  --volicon "assets/krypcode.icns" \
  --window-size 600 400 \
  --icon-size 128 \
  --icon "Krypcode.app" 175 200 \
  --hide-extension "Krypcode.app" \
  --app-drop-link 425 200 \
  "dist/Krypcode.dmg" \
  "$APP"

echo ""
echo "✅  Build complete!"
echo "   App:  dist/Krypcode.app  ($(du -sh dist/Krypcode.app | cut -f1))"
echo "   DMG:  dist/Krypcode.dmg  ($(du -sh dist/Krypcode.dmg | cut -f1))"
