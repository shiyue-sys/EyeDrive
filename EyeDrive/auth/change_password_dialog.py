"""修改密码对话框（用于首次登录强制改密 + 用户主动改密）"""
from PySide2.QtWidgets import (
    QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox,
)
from PySide2.QtCore import Qt
from database import UserDAO


class ChangePasswordDialog(QDialog):
    """修改密码对话框

    require_old=True 时需要输入旧密码（用户主动改密场景）
    require_old=False 时不需要旧密码（首次登录强制改密场景）
    """

    def __init__(self, user_id, require_old=True, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.require_old = require_old
        self.setWindowTitle("修改密码")
        self.setFixedSize(380, 380 if require_old else 320)
        self.setStyleSheet(
            """
            QDialog { background-color: #f5f7fb; }
            QLineEdit {
                background: white;
                border: 1px solid #dadce0;
                border-radius: 4px;
                padding: 8px 10px;
                font-size: 14px;
            }
            QLineEdit:focus { border: 1px solid #1a73e8; }
            QPushButton#primary {
                background-color: #1a73e8;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton#primary:hover { background-color: #1557b0; }
            """
        )
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(10)

        title = QLabel("修改密码")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a73e8;")
        layout.addWidget(title)

        if not self.require_old:
            tip = QLabel("首次登录请设置新密码")
            tip.setAlignment(Qt.AlignCenter)
            tip.setStyleSheet("color: #ea4335;")
            layout.addWidget(tip)

        layout.addSpacing(10)

        if self.require_old:
            layout.addWidget(QLabel("旧密码"))
            self.old_input = QLineEdit()
            self.old_input.setEchoMode(QLineEdit.Password)
            layout.addWidget(self.old_input)

        layout.addWidget(QLabel("新密码"))
        self.new_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.Password)
        self.new_input.setPlaceholderText("至少6位")
        layout.addWidget(self.new_input)

        layout.addWidget(QLabel("确认新密码"))
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.confirm_input)

        self.submit_btn = QPushButton("确 认")
        self.submit_btn.setObjectName("primary")
        self.submit_btn.clicked.connect(self.on_submit)
        layout.addWidget(self.submit_btn)

        layout.addStretch()

    def on_submit(self):
        new_pwd = self.new_input.text()
        confirm = self.confirm_input.text()

        if self.require_old:
            old_pwd = self.old_input.text()
            if not old_pwd:
                QMessageBox.warning(self, "提示", "请输入旧密码")
                return
            if not UserDAO.verify_old_password(self.user_id, old_pwd):
                QMessageBox.warning(self, "错误", "旧密码不正确")
                return

        if len(new_pwd) < 6:
            QMessageBox.warning(self, "提示", "新密码至少 6 位")
            return
        if new_pwd != confirm:
            QMessageBox.warning(self, "提示", "两次输入的新密码不一致")
            return

        try:
            UserDAO.change_password(self.user_id, new_pwd, clear_must_change=True)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"修改密码失败：\n{e}")
            return

        QMessageBox.information(self, "成功", "密码已修改")
        self.accept()
