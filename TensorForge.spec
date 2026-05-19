# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ["src/einstein_analyzer.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="TensorForge",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="TensorForge",
)

app = BUNDLE(
    coll,
    name="TensorForge.app",
    icon="assets/icon-windowed.icns",
    bundle_identifier="com.bitirme.tensorforge",
    info_plist={
        "CFBundleName": "TensorForge",
        "CFBundleDisplayName": "TensorForge",
        "CFBundleShortVersionString": "1.0.0",
        "NSHighResolutionCapable": True,
    },
)
