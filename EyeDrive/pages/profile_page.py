"""个人资料页面（阶段 5 完整版）

功能：
  • 头像显示 + 上传
  • 编辑昵称 / 邮箱
  • 修改密码
  • 导出我的检测报告（PDF / Excel）
"""
import os
import shutil
import time
from pathlib import Path
from PySide2.QtWidgets import (
    QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QWidget, QGridLayout,
    QMessageBox, QDialog, QLineEdit, QFileDialog, QFrame, QSpacerItem, QSizePolicy,
)
from PySide2.QtCore import Qt
from PySide2.QtGui import QPixmap

from .base_page import BasePage
from auth.change_password_dialog import ChangePasswordDialog
from auth import session as auth_session
from database import UserDAO, SessionDAO
from utils.exporter import export_excel, export_pdf

BASE_DIR = Path(__file__).resolve().parent.parent
AVATAR_DIR = BASE_DIR / "avatars"
AVATAR_DIR.mkdir(exist_ok=True)


# =====================================================================
# 编辑资料对话框
# =====================================================================
class EditProfileDialog(QDialog):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("编辑资料")
        self.setFixedSize(380, 300)
        self.setStyleSheet(
            """
            QDialog { background: #f5f7fb; }
            QLineEdit {
                background: white; border: 1px solid #dadce0;
                border-radius: 4px; padding: 8px 10px; font-size: 14px;
            }
            QLineEdit:focus { border: 1px solid #1a73e8; }
            QPushButton#primary {
                background: #1a73e8; color: white; border: none;
                border-radius: 4px; padding: 10px; font-size: 14px; font-weight: bold;
            }
            QPushButton#primary:hover { background: #1557b0; }
            QPushButton#secondary {
                background: white; color: #4b5563; border: 1px solid #d1d5db;
                border-radius: 4px; padding: 10px; font-size: 14px;
            }
            """
        )
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(10)

        title = QLabel("编辑资料")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a73e8;")
        layout.addWidget(title)
        layout.addSpacing(10)

        layout.addWidget(QLabel("昵称"))
        self.nickname_input = QLineEdit(self.user.get("nickname") or "")
        layout.addWidget(self.nickname_input)

        layout.addWidget(QLabel("邮箱"))
        self.email_input = QLineEdit(self.user.get("email") or "")
        self.email_input.setPlaceholderText("可选")
        layout.addWidget(self.email_input)

        layout.addStretch()

        # 按钮
        btns = QHBoxLayout()
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setObjectName("primary")
        save_btn.clicked.connect(self._on_save)
        btns.addWidget(save_btn)
        layout.addLayout(btns)

    def _on_save(self):
        nickname = self.nickname_input.text().strip()
        email = self.email_input.text().strip()
        if not nickname:
            QMessageBox.warning(self, "提示", "昵称不能为空")
            return
        try:
            UserDAO.update_profile(self.user["id"], nickname=nickname, email=email or None)
        except Exception as e:
            QMessageBox.critical(self, "保存失败", str(e))
            return
        self.accept()


# =====================================================================
# 个人资料页面
# =====================================================================
class ProfilePage(BasePage):
    page_title = "个人资料"

    def __init__(self, user=None, parent=None):
        super().__init__(user, parent)
        self._build_ui()

    def _build_ui(self):
        # 标题
        title = QLabel("👤 个人资料")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1f2937;")
        self._main_layout.addWidget(title)

        subtitle = QLabel("管理您的账号信息与导出检测报告")
        subtitle.setStyleSheet("color: #6b7280; font-size: 13px;")
        self._main_layout.addWidget(subtitle)

        # 主卡片：头像 + 信息
        card = QWidget()
        card.setStyleSheet(
            "background: white; border-radius: 8px; border: 1px solid #e5e7eb;"
        )
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(28, 24, 28, 24)
        card_layout.setSpacing(28)

        # 左：头像
        avatar_box = QVBoxLayout()
        avatar_box.setSpacing(10)
        self.avatar_label = QLabel()
        self.avatar_label.setFixedSize(120, 120)
        self.avatar_label.setAlignment(Qt.AlignCenter)
        self.avatar_label.setStyleSheet(
            "background: #f3f4f6; border-radius: 60px; "
            "border: 2px solid #e5e7eb; font-size: 48px; color: #9ca3af;"
        )
        self._refresh_avatar()
        avatar_box.addWidget(self.avatar_label, 0, Qt.AlignCenter)

        upload_btn = QPushButton("📷  上传头像")
        upload_btn.setCursor(Qt.PointingHandCursor)
        upload_btn.setStyleSheet(
            """
            QPushButton {
                background: white; color: #1a73e8; border: 1px solid #1a73e8;
                border-radius: 4px; padding: 6px 12px; font-size: 12px;
            }
            QPushButton:hover { background: #eff6ff; }
            """
        )
        upload_btn.clicked.connect(self._on_upload_avatar)
        avatar_box.addWidget(upload_btn, 0, Qt.AlignCenter)
        card_layout.addLayout(avatar_box)

        # 中：信息
        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(40)
        info_grid.setVerticalSpacing(14)

        def add_row(row, key, value):
            k = QLabel(key)
            k.setStyleSheet("color: #6b7280; font-size: 13px; border: none;")
            v = QLabel(str(value) if value else "—")
            v.setStyleSheet("color: #1f2937; font-size: 14px; font-weight: 500; border: none;")
            v.setWordWrap(True)
            info_grid.addWidget(k, row, 0)
            info_grid.addWidget(v, row, 1)
            return v  # 返回 value label，方便后续刷新

        self.username_v = add_row(0, "用户名", self.user.get("username"))
        self.nickname_v = add_row(1, "昵称", self.user.get("nickname"))
        self.email_v = add_row(2, "邮箱", self.user.get("email"))
        self.role_v = add_row(3, "角色",
                              "管理员" if self.user.get("role") == "admin" else "普通用户")
        self.created_v = add_row(4, "注册时间", self.user.get("created_at"))
        self.last_login_v = add_row(5, "最后登录", self.user.get("last_login_at"))

        card_layout.addLayout(info_grid, 1)

        self._main_layout.addWidget(card)

        # 操作按钮
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.edit_btn = QPushButton("✏️  编辑资料")
        self._style_btn(self.edit_btn, "#1a73e8", "#1557b0")
        self.edit_btn.clicked.connect(self._on_edit_profile)
        btn_row.addWidget(self.edit_btn)

        self.change_pwd_btn = QPushButton("🔑  修改密码")
        self._style_btn(self.change_pwd_btn, "#f59e0b", "#d97706")
        self.change_pwd_btn.clicked.connect(self._on_change_password)
        btn_row.addWidget(self.change_pwd_btn)

        # 分隔
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet("color: #e5e7eb;")
        btn_row.addWidget(sep)

        self.export_excel_btn = QPushButton("📊  导出 Excel 报告")
        self._style_btn(self.export_excel_btn, "#10b981", "#059669")
        self.export_excel_btn.clicked.connect(lambda: self._on_export("excel"))
        btn_row.addWidget(self.export_excel_btn)

        self.export_pdf_btn = QPushButton("📄  导出 PDF 报告")
        self._style_btn(self.export_pdf_btn, "#8b5cf6", "#7c3aed")
        self.export_pdf_btn.clicked.connect(lambda: self._on_export("pdf"))
        btn_row.addWidget(self.export_pdf_btn)

        btn_row.addStretch()
        self._main_layout.addLayout(btn_row)
        self._main_layout.addStretch()

    def _style_btn(self, btn, color, hover):
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background: {color}; color: white; border: none;
                border-radius: 4px; padding: 10px 20px; font-size: 14px;
            }}
            QPushButton:hover {{ background: {hover}; }}
            """
        )

    # ---------- 头像 ----------
    def _refresh_avatar(self):
        path = self.user.get("avatar_path")
        if path and os.path.exists(path):
            pix = QPixmap(path).scaled(
                120, 120, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
            )
            # 圆形遮罩（简单做法：直接显示方形也行）
            self.avatar_label.setPixmap(pix)
            self.avatar_label.setStyleSheet(
                "background: white; border-radius: 60px; "
                "border: 2px solid #e5e7eb;"
            )
        else:
            # 显示首字母
            text = (self.user.get("nickname") or self.user.get("username") or "?")[0].upper()
            self.avatar_label.setText(text)
            self.avatar_label.setStyleSheet(
                "background: #1a73e8; color: white; border-radius: 60px; "
                "border: 2px solid #e5e7eb; font-size: 48px; font-weight: bold;"
            )

    def _on_upload_avatar(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择头像图片", "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return

        # 复制到 avatars 目录，命名为 user_{id}_{timestamp}.{ext}
        ext = os.path.splitext(path)[1].lower()
        new_filename = f"user_{self.user['id']}_{int(time.time())}{ext}"
        new_path = AVATAR_DIR / new_filename
        try:
            shutil.copy(path, new_path)
            UserDAO.update_profile(self.user["id"], avatar_path=str(new_path))
            self.user["avatar_path"] = str(new_path)
            # 同步到全局 session
            current = auth_session.current_user()
            if current:
                current["avatar_path"] = str(new_path)
            self._refresh_avatar()
            QMessageBox.information(self, "成功", "头像已更新")
        except Exception as e:
            QMessageBox.critical(self, "失败", f"上传头像失败：\n{e}")

    # ---------- 编辑资料 / 改密 ----------
    def _on_edit_profile(self):
        dlg = EditProfileDialog(self.user, parent=self)
        if dlg.exec_() == QDialog.Accepted:
            # 重新拉取最新信息
            updated = UserDAO.get_by_id(self.user["id"])
            if updated:
                self.user.update(updated)
                current = auth_session.current_user()
                if current:
                    current.update(updated)
                self.nickname_v.setText(self.user.get("nickname") or "—")
                self.email_v.setText(self.user.get("email") or "—")
                self._refresh_avatar()  # 昵称变了首字母也要更新

    def _on_change_password(self):
        dlg = ChangePasswordDialog(user_id=self.user["id"], require_old=True, parent=self)
        dlg.exec_()

    # ---------- 导出报告 ----------
    def _on_export(self, fmt):
        # 拉取该用户所有会话
        try:
            sessions = SessionDAO.list_by_user(self.user["id"], limit=10000)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载数据失败：\n{e}")
            return

        if not sessions:
            QMessageBox.information(self, "提示", "您还没有任何检测会话数据，无法导出报告")
            return

        # 选择保存位置
        ts = time.strftime("%Y%m%d_%H%M%S")
        default_name = f"EyeDrive_报告_{self.user['username']}_{ts}"
        if fmt == "excel":
            path, _ = QFileDialog.getSaveFileName(
                self, "保存 Excel 报告", default_name + ".xlsx",
                "Excel 文件 (*.xlsx)"
            )
        else:
            path, _ = QFileDialog.getSaveFileName(
                self, "保存 PDF 报告", default_name + ".pdf",
                "PDF 文件 (*.pdf)"
            )
        if not path:
            return

        try:
            if fmt == "excel":
                export_excel(sessions, self.user, path)
            else:
                export_pdf(sessions, self.user, path)
        except ImportError as e:
            QMessageBox.critical(
                self, "缺少依赖",
                f"导出失败，缺少必需的 Python 包：\n{e}\n\n请在终端运行：\n"
                f"pip install reportlab openpyxl"
            )
            return
        except Exception as e:
            import traceback
            QMessageBox.critical(
                self, "导出失败",
                f"导出报告时发生错误：\n{e}\n\n{traceback.format_exc()[-600:]}"
            )
            return

        ret = QMessageBox.information(
            self, "导出成功",
            f"报告已保存到：\n{path}\n\n是否打开所在文件夹？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes
        )
        if ret == QMessageBox.Yes:
            try:
                os.startfile(os.path.dirname(path))
            except Exception:
                pass

    def on_show(self):
        """每次进页面刷新一下用户信息（最后登录时间等可能已更新）"""
        try:
            updated = UserDAO.get_by_id(self.user["id"])
            if updated:
                self.user.update(updated)
                self.last_login_v.setText(str(updated.get("last_login_at") or "—"))
        except Exception:
            pass
