"""
EyeDrive 主入口（阶段 2 起）
启动流程：
  1. 检查/初始化数据库
  2. 显示登录窗口 -> 主窗口（侧边栏 + 多页面）
  3. 退出登录 -> 回到登录窗口
"""
import os
import sys
import traceback

# 让本目录始终在 sys.path 顶部（PyInstaller onefile 模式有时不会自动加）
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

# 启动早期：配置模型路径环境变量 + 拷贝默认 config（如果是首次启动 .exe）
try:
    from paths import setup_env, ensure_default_config
    setup_env()
    ensure_default_config()
except Exception:
    pass

from PySide2.QtWidgets import QApplication, QMessageBox


def show_error(msg, title="错误"):
    QMessageBox.critical(None, title, msg)


def run_login_then_main():
    """登录成功 -> 显示主窗口；返回 True 表示用户退出登录想重新登录，False 表示彻底退出"""
    from auth import LoginWindow, clear_current_user
    from main_window import MainWindow

    login = LoginWindow()
    if login.exec_() != login.Accepted:
        return False  # 用户关闭登录窗口

    user = login.logged_in_user

    main_win = MainWindow(user)

    # 用一个简单标志记录是否要重新登录
    state = {"relogin": False}

    def on_logout():
        state["relogin"] = True

    main_win.logout_requested.connect(on_logout)
    main_win.show()

    app = QApplication.instance()
    app.exec_()
    clear_current_user()
    return state["relogin"]


def install_excepthook():
    """全局异常钩子：把未捕获的 Python 异常显示出来，避免静默失败"""
    def hook(exc_type, exc_value, exc_tb):
        err = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        print("[未捕获异常]\n" + err, file=sys.stderr)
        try:
            QMessageBox.critical(None, "应用错误", err[-1500:])
        except Exception:
            pass
    sys.excepthook = hook


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    install_excepthook()

    # 全局字体（让 emoji 在 Win 上能正常显示）
    try:
        from PySide2.QtGui import QFont
        from ui_theme import app_stylesheet
        font = QFont("Microsoft YaHei UI", 9)
        app.setFont(font)
        app.setStyleSheet(app_stylesheet())
    except Exception:
        pass

    # 数据库初始化
    try:
        from database import ensure_database_ready
        is_first_run, msg = ensure_database_ready()
        if is_first_run:
            QMessageBox.information(None, "首次运行", msg)
    except FileNotFoundError as e:
        show_error(str(e), "配置文件缺失")
        sys.exit(1)
    except RuntimeError as e:
        show_error(str(e), "数据库初始化失败")
        sys.exit(1)
    except Exception:
        show_error(f"未知错误：\n{traceback.format_exc()}")
        sys.exit(1)

    # 登录 - 主窗口循环（支持退出登录后重新登录）
    while True:
        relogin = run_login_then_main()
        if not relogin:
            break

    sys.exit(0)


if __name__ == "__main__":
    main()
