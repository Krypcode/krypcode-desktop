# -*- mode: python ; coding: utf-8 -*-
"""
build_windows.spec — PyInstaller spec for Krypcode Desktop (Windows)

Usage (on Windows, via GitHub Actions):
    pip install pyinstaller pywebview==5.3.2 bottle proxy_tools
    pyinstaller build_windows.spec

Output: dist/Krypcode/Krypcode.exe  (onedir bundle)
"""

import os

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('ui', 'ui'),           # HTML / CSS / JS frontend
        ('assets', 'assets'),   # Icons
    ],
    hiddenimports=[
        'bottle',
        'proxy_tools',
        'webview',
        'webview.platforms',
        'webview.platforms.edgechromium',   # Windows default backend
        'webview.platforms.winforms',
        'webview.platforms.mshtml',
        'clr',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter', 'PyQt5', 'PyQt6', 'wx', 'gi',
        'AppKit', 'Foundation', 'WebKit', 'objc',   # macOS-only
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Krypcode',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,            # GUI app — no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/krypcode.ico',
    version_info=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Krypcode',
)
