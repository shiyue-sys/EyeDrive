"""所有页面的基类"""
from PySide2.QtWidgets import QWidget, QVBoxLayout
from ui_theme import BG


class BasePage(QWidget):
    """所有页面的基类，提供统一的样式与 user 上下文"""

    page_title = "页面"

    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.setStyleSheet(f"background: {BG};")
        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(28, 22, 28, 22)
        self._main_layout.setSpacing(18)

    def on_show(self):
        """页面被切换显示时调用，子类可重写以刷新数据"""
        pass

    def on_hide(self):
        """页面被切换隐藏时调用"""
        pass
