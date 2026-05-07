"""顶部栏：显示当前用户信息 + 退出登录"""
from PySide2.QtWidgets import (
    QWidget, QHBoxLayout, QLabel, QPushButton, QFrame, QMessageBox,
)
from PySide2.QtCore import Qt, Signal


class TopBar(QWidget):
    """顶部栏"""

    logout_requested = Signal()

    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setFixedHeight(56)
        self.setStyleSheet(
            "background: #ffffff; border-bottom: 1px solid #e5e7eb;"
        )
        self._build_ui()

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(12)

        # 页面标题（右侧动态切换会调用 set_title）
        self.title_label = QLabel("")
        self.title_label.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #1f2937;"
        )
        layout.addWidget(self.title_label)

        layout.addStretch()

        # 用户信息
        role_text = "管理员" if self.user.get("role") == "admin" else "用户"
        user_info = QLabel(f"👤 {self.user.get('nickname') or self.user.get('username')} · {role_text}")
        user_info.setStyleSheet("color: #4b5563; font-size: 13px;")
        layout.addWidget(user_info)

        # 分隔
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet("color: #e5e7eb;")
        layout.addWidget(sep)

        # 退出按钮
        self.logout_btn = QPushButton("退出登录")
        self.logout_btn.setCursor(Qt.PointingHandCursor)
        self.logout_btn.setStyleSheet(
            """
            QPushButton {
                background: transparent;
                color: #ef4444;
                border: 1px solid #ef4444;
                border-radius: 4px;
                padding: 6px 14px;
                font-size: 13px;
            }
            QPushButton:hover { background: #fee2e2; }
            """
        )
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
