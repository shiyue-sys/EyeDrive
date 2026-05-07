"""注册对话框"""
import re
from PySide2.QtWidgets import (
    QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox,
)
from PySide2.QtCore import Qt
from database import UserDAO
from ui_theme import BG, PRIMARY, title_qss


class RegisterDialog(QDialog):
    """普通用户注册对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.created_username = None
        self.setWindowTitle("用户注册")
        self.resize(430, 480)
        self.setMinimumSize(400, 460)
        self.setStyleSheet(
            f"QDialog {{ background-color: {BG}; }}"
        )
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(10)

        title = QLabel("创建新账号")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"{title_qss(20)} color: {PRIMARY};")
        layout.addWidget(title)
        layout.addSpacing(10)

        layout.addWidget(QLabel("用户名 *"))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("3-20位，字母/数字/下划线")
        layout.addWidget(self.username_input)

        layout.addWidget(QLabel("昵称"))
        self.nickname_input = QLineEdit()
        self.nickname_input.setPlaceholderText("可选，默认与用户名相同")
        layout.addWidget(self.nickname_input)

        layout.addWidget(QLabel("密码 *"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("至少6位")
        layout.addWidget(self.password_input)

        layout.addWidget(QLabel("确认密码 *"))
        self.password2_input = QLineEdit()
        self.password2_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password2_input)

        self.submit_btn = QPushButton("注 册")
        self.submit_btn.setObjectName("primary")
        self.submit_btn.setMinimumHeight(42)
        self.submit_btn.clicked.connect(self.on_submit)
        layout.addWidget(self.submit_btn)

        layout.addStretch()

    def on_submit(self):
        username = self.username_input.text().strip()
        nickname = self.nickname_input.text().strip() or None
        pwd = self.password_input.text()
        pwd2 = self.password2_input.text()

        # 校验
        if not re.match(r"^[A-Za-z0-9_]{3,20}$", username):
            QMessageBox.warning(self, "格式错误", "用户名需为 3-20 位字母/数字/下划线")
            return
        if len(pwd) < 6:
            QMessageBox.warning(self, "格式错误", "密码至少 6 位")
            return
        if pwd != pwd2:
            QMessageBox.warning(self, "提示", "两次密码输入不一致")
            return

        try:
            UserDAO.create_user(
                username=username,
                password=pwd,
                role="user",
                nickname=nickname,
                must_change_password=False,
            )
        except ValueError as e:
            QMessageBox.warning(self, "注册失败", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "错误", f"注册时发生异常：\n{e}")
            return

        self.created_username = username
        self.accept()
