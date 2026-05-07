"""
EyeDrive 主窗口（阶段 2）
布局：左侧 Sidebar + 右侧（顶部 TopBar + 中央 QStackedWidget）
"""
from PySide2.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
)
from PySide2.QtCore import Qt, Signal

from widgets import Sidebar, TopBar
from pages import (
    DetectionPage, HistoryPage, ProfilePage,
    AdminUserPage, AdminDashboardPage, AboutPage,
)
from ui_theme import BG


class MainWindow(QMainWindow):
    """应用主窗口"""

    logout_requested = Signal()  # 退出登录信号（让 main_app.py 重新显示登录窗口）

    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.pages = {}  # key -> page widget

        self.setWindowTitle("EyeDrive - 驾驶员安全检测系统")
        self.resize(1320, 820)
        self.setMinimumSize(1180, 720)

        self._build_ui()
        # 默认显示第一个页面
        self.switch_page("detection")

    def _build_ui(self):
        # 中央 widget
        central = QWidget()
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # 侧边栏
        self.sidebar = Sidebar(self.user)
        self.sidebar.page_changed.connect(self.switch_page)
        root_layout.addWidget(self.sidebar)

        # 右侧容器
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # 顶部栏
        self.top_bar = TopBar(self.user)
        self.top_bar.logout_requested.connect(self.on_logout)
        right_layout.addWidget(self.top_bar)

        # 中央 QStackedWidget 多页面切换
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background: {BG};")
        right_layout.addWidget(self.stack)

        # 注册所有页面
        self._register_page("detection", DetectionPage(self.user))
        self._register_page("history", HistoryPage(self.user))
        self._register_page("profile", ProfilePage(self.user))
        if self.user.get("role") == "admin":
            self._register_page("admin_users", AdminUserPage(self.user))
            self._register_page("admin_dashboard", AdminDashboardPage(self.user))
        self._register_page("about", AboutPage(self.user))

        root_layout.addWidget(right, 1)
        self.setCentralWidget(central)

    def _register_page(self, key, widget):
        self.pages[key] = widget
        self.stack.addWidget(widget)

    def switch_page(self, key):
        """切换页面（带异常捕获，避免一次失败永久卡住）"""
        import traceback
        from PySide2.QtWidgets import QMessageBox

        print(f"[switch_page] 切换到: {key}")
        if key not in self.pages:
            print(f"[switch_page] ERROR: 页面 '{key}' 不存在！可用: {list(self.pages.keys())}")
            return

        # 1) 旧页面 on_hide
        cur = self.stack.currentWidget()
        if hasattr(cur, "on_hide"):
            try:
                cur.on_hide()
            except Exception:
                print(f"[switch_page] on_hide 异常:\n{traceback.format_exc()}")

        # 2) 切换 widget
        widget = self.pages[key]
        self.stack.setCurrentWidget(widget)

        # 3) 顶部标题 + sidebar 同步
        try:
            self.top_bar.set_title(getattr(widget, "page_title", ""))
            self.sidebar.set_active(key)
        except Exception:
            print(f"[switch_page] 更新顶部栏异常:\n{traceback.format_exc()}")

        # 4) 新页面 on_show（最容易出错的地方，必须捕获）
        if hasattr(widget, "on_show"):
            try:
                widget.on_show()
            except Exception:
                err = traceback.format_exc()
                print(f"[switch_page] {key}.on_show() 异常:\n{err}")
                QMessageBox.warning(
                    self, f"加载 {key} 页面出错",
                    f"页面切换成功，但加载数据时出错：\n\n{err[-800:]}"
                )

    def on_logout(self):
        from auth import clear_current_user
        clear_current_user()
        self.logout_requested.emit()
        self.close()

    def closeEvent(self, event):
        """主窗口关闭时确保所有页面优雅清理"""
        for page in self.pages.values():
            if hasattr(page, "closeEvent"):
                try:
                    page.closeEvent(event)
                except Exception:
                    pass
        super().closeEvent(event)
