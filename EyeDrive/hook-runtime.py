"""
PyInstaller runtime hook
在 PyInstaller 引导后、用户代码启动前执行。
用来修复一些必须在最早期处理的事情。
"""
import os
import sys

# 打包后，让 sys.path 包含 .exe 所在目录（让 import paths 能找到我们的 paths.py）
if getattr(sys, "frozen", False):
    exe_dir = os.path.dirname(os.path.abspath(sys.executable))
    if exe_dir not in sys.path:
        sys.path.insert(0, exe_dir)
    # _internal 也加上
    internal = os.path.join(exe_dir, "_internal")
    if os.path.exists(internal) and internal not in sys.path:
        sys.path.insert(0, internal)

# 解决 OpenCV-Python 在打包时的 Qt plugin 路径冲突
# OpenCV 自带一份 Qt plugin，会跟 PySide2 冲突
if getattr(sys, "frozen", False):
    os.environ.pop("QT_PLUGIN_PATH", None)
    os.environ.pop("QT_QPA_PLATFORM_PLUGIN_PATH", None)
