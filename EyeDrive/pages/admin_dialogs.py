"""管理员相关对话框"""
import re
from PySide2.QtWidgets import (
    QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QComboBox, QCheckBox,
)
from PySide2.QtCore import Qt
from database import UserDAO
from ui_theme import BG, BORDER, MUTED, PRIMARY, PRIMARY_HOVER, SLATE, SURFACE


_DIALOG_QSS = f"""
QDialog {{ background: {BG}; }}
QLineEdit, QComboBox {{
    background: {SURFACE}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 8px 10px; font-size: 14px;
}}
QLineEdit:focus {{ border: 1px solid {PRIMARY}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QPushButton#primary {{
    background: {PRIMARY}; color: white; border: none;
    border-radius: 6px; padding: 10px; font-size: 14px; font-weight: bold;
}}
QPushButton#primary:hover {{ background: {PRIMARY_HOVER}; }}
QPushButton#secondary {{
    background: {SURFACE}; color: {SLATE}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 10px; font-size: 14px;
}}
"""


# =====================================================================
# 创建用户
# =====================================================================
class CreateUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.created_user_id = None
        self.setWindowTitle("创建新用户")
        self.resize(460, 540)
        self.setMinimumSize(430, 510)
        self.setStyleSheet(_DIALOG_QSS)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(10)

        title = QLabel("创建新用户")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {PRIMARY};")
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

        layout.addWidget(QLabel("邮箱"))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("可选")
        layout.addWidget(self.email_input)

        layout.addWidget(QLabel("初始密码 *"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("至少6位")
        layout.addWidget(self.password_input)

        layout.addWidget(QLabel("角色 *"))
        self.role_combo = QComboBox()
        self.role_combo.addItem("普通用户", "user")
        self.role_combo.addItem("管理员", "admin")
        layout.addWidget(self.role_combo)

        self.must_change_cb = QCheckBox("强制用户首次登录修改密码")
        self.must_change_cb.setChecked(True)
        layout.addWidget(self.must_change_cb)

        layout.addStretch()

        btns = QHBoxLayout()
        cancel = QPushButton("取消")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        btns.addWidget(cancel)

        ok = QPushButton("创建")
        ok.setObjectName("primary")
        ok.clicked.connect(self._on_submit)
        btns.addWidget(ok)
        layout.addLayout(btns)

    def _on_submit(self):
        username = self.username_input.text().strip()
        nickname = self.nickname_input.text().strip() or None
        email = self.email_input.text().strip() or None
        pwd = self.password_input.text()
        role = self.role_combo.currentData()

        if not re.match(r"^[A-Za-z0-9_]{3,20}$", username):
            QMessageBox.warning(self, "格式错误", "用户名需为 3-20 位字母/数字/下划线")
            return
        if len(pwd) < 6:
            QMessageBox.warning(self, "格式错误", "密码至少 6 位")
            return

        try:
            self.created_user_id = UserDAO.create_user(
                username=username, password=pwd, role=role,
                nickname=nickname, email=email,
                must_change_password=self.must_change_cb.isChecked(),
            )
        except ValueError as e:
            QMessageBox.warning(self, "创建失败", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "错误", f"创建用户失败：\n{e}")
            return

        self.accept()


# =====================================================================
# 编辑用户（管理员视角）
# =====================================================================
class EditUserDialog(QDialog):
    def __init__(self, user, current_admin_id, parent=None):
        super().__init__(parent)
        self.user = user
        self.current_admin_id = current_admin_id
        self.setWindowTitle(f"编辑用户：{user.get('username')}")
        self.resize(460, 430)
        self.setMinimumSize(430, 400)
        self.setStyleSheet(_DIALOG_QSS)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(10)

        title = QLabel(f"编辑用户：{self.user.get('username')}")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {PRIMARY};")
        layout.addWidget(title)
        layout.addSpacing(10)

        layout.addWidget(QLabel("昵称"))
        self.nickname_input = QLineEdit(self.user.get("nickname") or "")
        layout.addWidget(self.nickname_input)

        layout.addWidget(QLabel("邮箱"))
        self.email_input = QLineEdit(self.user.get("email") or "")
        layout.addWidget(self.email_input)

        layout.addWidget(QLabel("角色"))
        self.role_combo = QComboBox()
        self.role_combo.addItem("普通用户", "user")
        self.role_combo.addItem("管理员", "admin")
        cur_role = self.user.get("role", "user")
        self.role_combo.setCurrentIndex(0 if cur_role == "user" else 1)

        # 不能修改自己的角色
        if self.user.get("id") == self.current_admin_id:
            self.role_combo.setEnabled(False)
            tip = QLabel("⚠️ 不能修改自己的角色")
            tip.setStyleSheet("color: #f59e0b; font-size: 11px;")
            layout.addWidget(self.role_combo)
            layout.addWidget(tip)
        else:
            layout.addWidget(self.role_combo)

        layout.addStretch()

        btns = QHBoxLayout()
        cancel = QPushButton("取消")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        btns.addWidget(cancel)

        ok = QPushButton("保存")
        ok.setObjectName("primary")
        ok.clicked.connect(self._on_submit)
        btns.addWidget(ok)
        layout.addLayout(btns)

    def _on_submit(self):
        nickname = self.nickname_input.text().strip()
        email = self.email_input.text().strip()
        new_role = self.role_combo.currentData()

        if not nickname:
            QMessageBox.warning(self, "提示", "昵称不能为空")
            return

        try:
            UserDAO.update_profile(self.user["id"], nickname=nickname, email=email or None)

            # 角色变更
            if new_role != self.user.get("role") and self.user.get("id") != self.current_admin_id:
                # 如果要把当前唯一管理员降级为普通用户，禁止
                if self.user.get("role") == "admin" and new_role == "user":
                    if UserDAO.count_admins() <= 1:
                        QMessageBox.warning(
                            self, "操作禁止",
                            "系统至少需要保留一个活跃的管理员，无法降级当前用户"
                        )
                        return
                UserDAO.update_role(self.user["id"], new_role)
        except Exception as e:
            QMessageBox.critical(self, "保存失败", str(e))
            return

        self.accept()


# =====================================================================
# 重置密码
# =====================================================================
class AdminResetPasswordDialog(QDialog):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setWindowTitle(f"重置密码：{user.get('username')}")
        self.resize(430, 330)
        self.setMinimumSize(400, 310)
        self.setStyleSheet(_DIALOG_QSS)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(10)

        title = QLabel("重置用户密码")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {PRIMARY};")
        layout.addWidget(title)

        info = QLabel(
            f"将为用户 <b>{self.user.get('username')}</b> 设置新密码。"
            f"<br>用户下次登录时将被强制要求修改密码。"
        )
        info.setTextFormat(Qt.RichText)
        info.setWordWrap(True)
        info.setStyleSheet(f"color: {MUTED}; font-size: 12px;")
        layout.addWidget(info)

        layout.addSpacing(10)

        layout.addWidget(QLabel("新密码 *"))
        self.new_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.Password)
        self.new_input.setPlaceholderText("至少6位")
        layout.addWidget(self.new_input)

        layout.addStretch()

        btns = QHBoxLayout()
        cancel = QPushButton("取消")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        btns.addWidget(cancel)

        ok = QPushButton("确认重置")
        ok.setObjectName("primary")
        ok.clicked.connect(self._on_submit)
        btns.addWidget(ok)
        layout.addLayout(btns)

    def _on_submit(self):
        pwd = self.new_input.text()
        if len(pwd) < 6:
            QMessageBox.warning(self, "提示", "密码至少 6 位")
            return
        try:
            UserDAO.admin_reset_password(self.user["id"], pwd)
        except Exception as e:
            QMessageBox.critical(self, "失败", str(e))
            return
        QMessageBox.information(self, "成功", "密码已重置")
        self.accept()
