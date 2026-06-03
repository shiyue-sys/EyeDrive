"""
统一路径管理：兼容开发模式 + PyInstaller 打包后

打包后的目录结构（onedir 模式）：
  EyeDrive/                    <- 安装目录（next to .exe）
    EyeDrive.exe
    config.json                <- 用户可编辑（不会被覆盖）
    avatars/                   <- 用户头像（写入）
    _internal/
      weights/                 <- 模型文件（只读）
      models/
      utils/
      ...

读 config.json / avatars 用 user_data_dir()  —— 永远是 .exe 旁边的可写目录
读 weights / models 等只读资源用 resource_path() —— 在 _MEIPASS 或 _internal
"""
import os
import sys
from pathlib import Path


def is_frozen():
    """是否处于 PyInstaller 打包后的运行模式"""
    return getattr(sys, "frozen", False)


def app_root():
    """
    返回 .exe 所在目录（已打包）或项目根目录（开发模式）。
    这是用户可写、可编辑的目录。
    """
    if is_frozen():
        # PyInstaller 打包后，sys.executable 是 .exe 路径
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resource_path(*parts):
    """
    返回打包资源（只读）的实际路径。
    打包后位于 _MEIPASS（onefile）或 _internal（onedir）。
    开发模式直接返回项目内路径。
    """
    if is_frozen():
        # onefile 模式：sys._MEIPASS 存在
        # onedir 模式：资源在 _internal/，但相对于 .exe 还是要走 sys._MEIPASS（PyInstaller 会自动设置）
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent / "_internal"))
    else:
        base = Path(__file__).resolve().parent
    return base.joinpath(*parts)


def user_data_dir():
    """用户数据目录（可写）：放 config / avatars / 日志等"""
    return app_root()


def config_path():
    """config.json 所在路径（可编辑，永远在 .exe 旁边）"""
    return user_data_dir() / "config.json"


def avatars_dir():
    """头像目录（首次访问时自动创建）"""
    p = user_data_dir() / "avatars"
    p.mkdir(parents=True, exist_ok=True)
    return p


def weights_path(filename):
    """模型文件路径（只读，打包时已嵌入）"""
    return resource_path("weights", filename)


# 启动时把 weights 路径暴露给 mydetect.py 的环境变量（mydetect.py 会读 EYEDRIVE_WEIGHTS）
def setup_env():
    """在所有 import 之前调用，配置环境变量让其它模块读到正确路径"""
    if "EYEDRIVE_WEIGHTS" not in os.environ:
        os.environ["EYEDRIVE_WEIGHTS"] = str(weights_path("best.pt"))


def ensure_default_config():
    """
    打包模式下，如果 .exe 旁边没有 config.json，从打包资源里复制一份过去。
    这样用户首次启动能拿到一个默认配置文件去修改。
    """
    if not is_frozen():
        return  # 开发模式不处理

    target = config_path()
    if target.exists():
        return  # 用户已有配置，不要覆盖

    bundled = resource_path("config.json")
    if bundled.exists():
        import shutil
        shutil.copy(str(bundled), str(target))
