"""顶部栏：显示当前用户信息 + 退出登录"""
from PySide2.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QPushButton, QFrame, QMessageBox,
)
from PySide2.QtCore import Qt, Signal
from ui_theme import BORDER, DANGER, SURFACE, TEXT, MUTED, outline_button_qss


class TopBar(QWidget):
    """顶部栏"""

    logout_requested = Signal()

    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setFixedHeight(64)
        self.setStyleSheet(
            f"background: {SURFACE}; border-bottom: 1px solid {BORDER};"
        )
        self._build_ui()

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(14)

        # 页面标题（右侧动态切换会调用 set_title）
        self.title_label = QLabel("")
        self.title_label.setStyleSheet(
            f"font-size: 17px; font-weight: bold; color: {TEXT};"
        )
        layout.addWidget(self.title_label)

        layout.addStretch()

        # 用户信息
        role_text = "管理员" if self.user.get("role") == "admin" else "用户"
        user_info = QLabel(f"👤 {self.user.get('nickname') or self.user.get('username')} · {role_text}")
        user_info.setStyleSheet(f"color: {MUTED}; font-size: 13px;")
        layout.addWidget(user_info)

        # 分隔
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet(f"color: {BORDER};")
        layout.addWidget(sep)

        # 退出按钮
        self.logout_btn = QPushButton("退出登录")
        self.logout_btn.setCursor(Qt.PointingHandCursor)
        # hover 用很深的红底，避免在深色主题上闪白
        self.logout_btn.setStyleSheet(outline_button_qss(DANGER, "#2a0712"))
        self.logout_btn.clicked.connect(self._on_logout)
        layout.addWidget(self.logout_btn)

    def set_title(self, title):
        self.title_label.setText(title)

    def _on_logout(self):
        ret = QMessageBox.question(
            self, "确认", "确定要退出登录吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if ret == QMessageBox.Yes:
            self.logout_requested.emit()
