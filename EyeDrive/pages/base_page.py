"""所有页面的基类"""
from PySide2.QtWidgets import QWidget, QVBoxLayout


class BasePage(QWidget):
    """所有页面的基类，提供统一的样式与 user 上下文"""

    page_title = "页面"

    def __init__(self, user=None, parent=None):
        super().__init__(parent)
        self.user = user
        self.setStyleSheet("background: #f5f7fb;")
        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(24, 20, 24, 20)
        self._main_layout.setSpacing(16)

    def on_show(self):
        """页面被切换显示时调用，子类可重写以刷新数据"""
        pass

    def on_hide(self):
        """页面被切换隐藏时调用"""
        pass
