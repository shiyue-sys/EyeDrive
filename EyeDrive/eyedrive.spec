# -*- mode: python ; coding: utf-8 -*-
"""
EyeDrive PyInstaller 打包配置
用法：
    pyinstaller eyedrive.spec --clean --noconfirm

构建模式：onedir（推荐 —— 启动快、调试方便、文件小）
若想生成单文件 .exe，把最后的 COLLECT 注释掉，改用 onefile
"""
import os
import sys
from pathlib import Path

block_cipher = None

# ---------------------------------------------------------------
# 资源文件 —— 全部打包进 .exe（只读）
# ---------------------------------------------------------------
HERE = Path(SPECPATH).resolve()

datas = [
    # 默认配置（首次启动会复制一份到 .exe 旁边供用户编辑）
    (str(HERE / "config.json"), "."),
    # YOLOv5 权重 + dlib 关键点模型
    (str(HERE / "weights" / "best.pt"), "weights"),
    (str(HERE / "weights" / "shape_predictor_68_face_landmarks.dat"), "weights"),
    # YOLOv5 模型定义文件（yaml）
    (str(HERE / "models"), "models"),
]

# matplotlib 数据（中文字体注册需要）
try:
    import matplotlib
    mpl_data = Path(matplotlib.get_data_path())
    datas.append((str(mpl_data), "matplotlib/mpl-data"))
except Exception:
    pass

# ---------------------------------------------------------------
# 隐藏导入 —— PyInstaller 静态扫不到的依赖
# ---------------------------------------------------------------
hiddenimports = [
    # MySQL connector 的 plugin 系统
    "mysql.connector.plugins",
    "mysql.connector.plugins.mysql_native_password",
    "mysql.connector.plugins.caching_sha2_password",
    "mysql.connector.locales",
    "mysql.connector.locales.eng",
    "mysql.connector.locales.eng.client_error",
    # bcrypt 内部
    "bcrypt._bcrypt",
    # PySide2 后端
    "PySide2.QtPrintSupport",
    "PySide2.QtSvg",
    # matplotlib Qt 后端
    "matplotlib.backends.backend_qt5agg",
    "matplotlib.backends.backend_agg",
    # reportlab 字体子模块
    "reportlab.pdfbase._fontdata_enc_winansi",
    "reportlab.pdfbase._fontdata_enc_macroman",
    "reportlab.pdfbase._fontdata_enc_standard",
    "reportlab.pdfbase._fontdata_enc_symbol",
    "reportlab.pdfbase._fontdata_enc_zapfdingbats",
    "reportlab.pdfbase._fontdata_enc_pdfdoc",
    "reportlab.pdfbase._fontdata_enc_macexpert",
    "reportlab.pdfbase._fontdata_widths_courier",
    "reportlab.pdfbase._fontdata_widths_courierbold",
    "reportlab.pdfbase._fontdata_widths_courieroblique",
    "reportlab.pdfbase._fontdata_widths_courierboldoblique",
    "reportlab.pdfbase._fontdata_widths_helvetica",
    "reportlab.pdfbase._fontdata_widths_helveticabold",
    "reportlab.pdfbase._fontdata_widths_helveticaoblique",
    "reportlab.pdfbase._fontdata_widths_helveticaboldoblique",
    "reportlab.pdfbase._fontdata_widths_timesroman",
    "reportlab.pdfbase._fontdata_widths_timesbold",
    "reportlab.pdfbase._fontdata_widths_timesitalic",
    "reportlab.pdfbase._fontdata_widths_timesbolditalic",
    "reportlab.pdfbase._fontdata_widths_symbol",
    "reportlab.pdfbase._fontdata_widths_zapfdingbats",
    # 项目自身的延迟导入
    "myframe", "myfatigue", "mydetect",
]

# ---------------------------------------------------------------
# 排除项 —— 不需要的大依赖（缩小体积）
# ---------------------------------------------------------------
excludes = [
    "tkinter", "test", "unittest", "pydoc",
    "PyQt5", "PyQt6", "PySide6",  # 我们用 PySide2
    "IPython", "jupyter", "notebook",
    "scipy.weave",
    "wandb",  # YOLOv5 utils 里引入的可选项，不需要
]

# ---------------------------------------------------------------
a = Analysis(
    ["main_app.py"],
    pathex=[str(HERE)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[str(HERE / "hook-runtime.py")],
    excludes=excludes,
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
    exclude_binaries=True,         # onedir 模式
    name="EyeDrive",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,                     # 不要 upx，对 PyTorch DLL 不友好
    console=False,                 # GUI 应用，不显示控制台
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(HERE / "icon.ico") if (HERE / "icon.ico").exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="EyeDrive",
)
