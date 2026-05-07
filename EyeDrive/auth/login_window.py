"""登录窗口"""
from PySide2.QtWidgets import (
    QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QWidget, QFrame, QSpacerItem, QSizePolicy, QApplication,
)
from PySide2.QtCore import Qt, Signal
from PySide2.QtGui import QFont, QIcon

from database import UserDAO
from .session import set_current_user
from .register_dialog import RegisterDialog
from .change_password_dialog import ChangePasswordDialog


class LoginWindow(QDialog):
    """登录窗口。登录成功后 self.logged_in_user 保存登录用户信息，self.accept() 关闭。"""

    login_succeeded = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.logged_in_user = None
        self.setWindowTitle("EyeDrive - 登录")
        self.setFixedSize(400, 460)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self._build_ui()

    def _build_ui(self):
        # 整体样式
        self.setStyleSheet(
            """
            QDialog { background-color: #f5f7fb; }
            QLabel#title { font-size: 22px; font-weight: bold; color: #1a73e8; }
            QLabel#subtitle { color: #5f6368; font-size: 12px; }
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
            QPushButton#secondary {
                background: transparent;
                color: #1a73e8;
                border: none;
                font-size: 13px;
            }
            QPushButton#secondary:hover { color: #1557b0; text-decoration: underline; }
            """
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(15)

        # 标题
        title = QLabel("EyeDrive")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("驾驶员疲劳与分心检测系统")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(20)

        # 用户名
        layout.addWidget(QLabel("用户名"))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入用户名")
        layout.addWidget(self.username_input)

        # 密码
        layout.addWidget(QLabel("密码"))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)

        layout.addSpacing(10)

        # 登录按钮
        self.login_btn = QPushButton("登 录")
        self.login_btn.setObjectName("primary")
        self.login_btn.clicked.connect(self.on_login)
        layout.addWidget(self.login_btn)

        # 注册链接
        register_layout = QHBoxLayout()
        register_layout.addStretch()
        register_layout.addWidget(QLabel("还没有账号？"))
        self.register_btn = QPushButton("立即注册")
        self.register_btn.setObjectName("secondary")
        self.register_btn.setCursor(Qt.PointingHandCursor)
        self.register_btn.clicked.connect(self.on_register)
        register_layout.addWidget(self.register_btn)
        register_layout.addStretch()
        layout.addLayout(register_layout)

        layout.addStretch()

        # 回车登录
        self.password_input.returnPressed.connect(self.on_login)
        self.username_input.returnPressed.connect(lambda: self.password_input.setFocus())

    def on_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        if not username or not password:
            QMessageBox.warning(self, "提示", "请输入用户名和密码")
            return

        try:
            user = UserDAO.authenticate(username, password)
        except ValueError as e:
            QMessageBox.warning(self, "登录失败", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "错误", f"登录时发生异常：\n{e}")
            return

        # 检查是否需要强制改密
        if user.get("must_change_password"):
            QMessageBox.information(
                self, "首次登录", "为了账户安全，请先修改默认密码"
            )
            dlg = ChangePasswordDialog(user_id=user["id"], require_old=False, parent=self)
            if dlg.exec_() != QDialog.Accepted:
                QMessageBox.information(self, "提示", "未修改密码，已取消登录")
                return
            # 重新查询用户信息（must_change_password 已清零）
            user = UserDAO.get_by_id(user["id"])

        set_current_user(user)
        self.logged_in_user = user
        self.login_succeeded.emit(user)
        self.accept()

    def on_register(self):
        dlg = RegisterDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            # 注册成功后自动填用户名
            self.username_input.setText(dlg.created_username)
            self.password_input.clear()
            self.password_input.setFocus()
            QMessageBox.information(self, "注册成功", "请使用新账号登录")
