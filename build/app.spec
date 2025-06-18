"""
PyInstaller spec для застосунку "Звіти КМП".

Збірка (з кореня app/, з активованим .venv):
    pyinstaller build/app.spec --noconfirm

Результат - у app/dist/ЗвітиКМП/ (Windows: ЗвітиКМП.exe, macOS: ЗвітиКМП.app).
Хук pyinstaller-hooks-contrib для pywebview підхоплює лише webview/lib (потрібен
на Windows для WebView2Loader.dll) - папку webview/js додаємо тут вручну, бо без
неї pywebview не може підвантажити свій JS-бридж у жодній ОС.
"""
from pathlib import Path

from PyInstaller.utils.hooks import get_package_paths

block_cipher = None

APP_ROOT = Path.cwd()
WEBVIEW_PKG_DIR = Path(get_package_paths("webview")[1])

a = Analysis(
    [str(APP_ROOT / "app.py")],
    pathex=[str(APP_ROOT)],
    binaries=[],
    datas=[
        (str(APP_ROOT / "web"), "web"),
        (str(WEBVIEW_PKG_DIR / "js"), "webview/js"),
    ],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ЗвітиКМП",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name="ЗвітиКМП",
)
