"""用户管理页面（阶段 6 完整版）"""
from PySide2.QtWidgets import (
    QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QWidget, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QComboBox,
    QFrame,
)
from PySide2.QtCore import Qt
from PySide2.QtGui import QColor, QBrush

from .base_page import BasePage
from .admin_dialogs import (
    CreateUserDialog, EditUserDialog, AdminResetPasswordDialog,
)
from database import UserDAO


class AdminUserPage(BasePage):
    page_title = "用户管理"

    def __init__(self, user=None, parent=None):
        super().__init__(user, parent)
        self.users = []
        self._build_ui()

    def _build_ui(self):
        # 标题 + 工具栏
        head_row = QHBoxLayout()
        title = QLabel("👥 用户管理")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1f2937;")
        head_row.addWidget(title)
        head_row.addStretch()

        head_row.addWidget(QLabel("搜索："))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("用户名 / 昵称 / 邮箱")
        self.search_input.setFixedWidth(220)
        self.search_input.setStyleSheet(
            "QLineEdit { background: white; border: 1px solid #d1d5db; "
            "border-radius: 4px; padding: 6px 10px; }"
            "QLineEdit:focus { border: 1px solid #1a73e8; }"
        )
        self.search_input.textChanged.connect(self.refresh)
        head_row.addWidget(self.search_input)

        head_row.addWidget(QLabel("角色："))
        self.role_combo = QComboBox()
        self.role_combo.addItem("全部", None)
        self.role_combo.addItem("管理员", "admin")
        self.role_combo.addItem("普通用户", "user")
        self.role_combo.setStyleSheet(
            "QComboBox { background: white; border: 1px solid #d1d5db; "
            "border-radius: 4px; padding: 6px 10px; }"
        )
        self.role_combo.currentIndexChanged.connect(self.refresh)
        head_row.addWidget(self.role_combo)

        # 创建用户按钮
        self.create_btn = QPushButton("➕  创建用户")
        self.create_btn.setCursor(Qt.PointingHandCursor)
        self.create_btn.setStyleSheet(
            """
            QPushButton {
                background: #1a73e8; color: white; border: none;
                border-radius: 4px; padding: 8px 16px;
                font-size: 13px; font-weight: bold;
            }
            QPushButton:hover { background: #1557b0; }
            """
        )
        self.create_btn.clicked.connect(self._on_create_user)
        head_row.addWidget(self.create_btn)

        self._main_layout.addLayout(head_row)

        # 提示信息
        self.info_label = QLabel("")
        self.info_label.setStyleSheet("color: #6b7280; font-size: 12px;")
        self._main_layout.addWidget(self.info_label)

        # 用户表格
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "用户名", "昵称", "邮箱", "角色", "状态",
            "最后登录", "注册时间", "操作"
        ])
        # 默认让所有列内容自适应，但操作列固定宽度
        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setSectionResizeMode(8, QHeaderView.Fixed)
        # 设置每列的合适宽度
        self.table.setColumnWidth(0, 50)    # ID
        self.table.setColumnWidth(1, 100)   # 用户名
        self.table.setColumnWidth(2, 100)   # 昵称
        self.table.setColumnWidth(3, 160)   # 邮箱
        self.table.setColumnWidth(4, 80)    # 角色
        self.table.setColumnWidth(5, 60)    # 状态
        self.table.setColumnWidth(6, 130)   # 最后登录
        self.table.setColumnWidth(7, 130)   # 注册时间
        self.table.setColumnWidth(8, 280)   # 操作（4 个按钮）
        self.table.horizontalHeader().setStyleSheet(
            "QHeaderView::section { background: #f3f4f6; color: #4b5563; "
            "padding: 8px; border: none; border-bottom: 1px solid #e5e7eb; }"
        )
        self.table.setStyleSheet(
            "QTableWidget { background: white; border: 1px solid #e5e7eb; "
            "border-radius: 8px; gridline-color: #f3f4f6; }"
            "QTableWidget::item { padding: 6px; }"
            "QTableWidget::item:selected { background: #dbeafe; color: #1a73e8; }"
        )
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setDefaultSectionSize(48)
        self._main_layout.addWidget(self.table, 1)

    # ---------- 数据 ----------
    def on_show(self):
        self.refresh()

    def refresh(self):
        keyword = self.search_input.text().strip()
        role = self.role_combo.currentData()
        try:
            users = UserDAO.search(keyword=keyword or None, role=role)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载用户列表失败：\n{e}")
            return

        self.users = users
        self.info_label.setText(
            f"共 {len(users)} 个用户  ·  其中管理员 {sum(1 for u in users if u.get('role')=='admin')} 名"
        )
        self._update_table()

    def _update_table(self):
        self.table.setRowCount(len(self.users))
        for row, u in enumerate(self.users):
            self._fill_row(row, u)

    def _fill_row(self, row, u):
        def fmt(v):
            if not v:
                return "—"
            if hasattr(v, "strftime"):
                return v.strftime("%Y-%m-%d %H:%M")
            return str(v)

        items = [
            str(u.get("id")),
            u.get("username") or "",
            u.get("nickname") or "—",
            u.get("email") or "—",
            "管理员" if u.get("role") == "admin" else "普通用户",
            "启用" if u.get("is_active") else "禁用",
            fmt(u.get("last_login_at")),
            fmt(u.get("created_at")),
        ]
        for col, val in enumerate(items):
            item = QTableWidgetItem(val)
            if col == 4 and u.get("role") == "admin":
                item.setForeground(QBrush(QColor("#1a73e8")))
                f = item.font()
                f.setBold(True)
                item.setFont(f)
            if col == 5 and not u.get("is_active"):
                item.setForeground(QBrush(QColor("#dc2626")))
            self.table.setItem(row, col, item)

        # 操作按钮容器
        op_widget = QWidget()
        op_layout = QHBoxLayout(op_widget)
        op_layout.setContentsMargins(4, 2, 4, 2)
        op_layout.setSpacing(4)

        edit_btn = QPushButton("编辑")
        self._mini_btn(edit_btn, "#1a73e8", "#1557b0")
        edit_btn.clicked.connect(lambda *args, uu=u: self._on_edit(uu))
        op_layout.addWidget(edit_btn)

        reset_btn = QPushButton("重置密码")
        self._mini_btn(reset_btn, "#f59e0b", "#d97706")
        reset_btn.clicked.connect(lambda *args, uu=u: self._on_reset(uu))
        op_layout.addWidget(reset_btn)

        if u.get("is_active"):
            toggle_btn = QPushButton("禁用")
            self._mini_btn(toggle_btn, "#6b7280", "#4b5563")
        else:
            toggle_btn = QPushButton("启用")
            self._mini_btn(toggle_btn, "#10b981", "#059669")
        toggle_btn.clicked.connect(lambda *args, uu=u: self._on_toggle_active(uu))
        op_layout.addWidget(toggle_btn)

        del_btn = QPushButton("删除")
        self._mini_btn(del_btn, "#ef4444", "#dc2626")
        del_btn.clicked.connect(lambda *args, uu=u: self._on_delete(uu))
        op_layout.addWidget(del_btn)

        self.table.setCellWidget(row, 8, op_widget)

    def _mini_btn(self, btn, color, hover):
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background: {color}; color: white; border: none;
                border-radius: 4px; padding: 5px 10px; font-size: 12px;
            }}
            QPushButton:hover {{ background: {hover}; }}
            QPushButton:disabled {{ background: #d1d5db; color: #6b7280; }}
            """
        )

    # ---------- 操作回调 ----------
    def _on_create_user(self):
        dlg = CreateUserDialog(self)
        if dlg.exec_() == dlg.Accepted:
            QMessageBox.information(self, "成功", "用户已创建")
            self.refresh()

    def _on_edit(self, u):
        dlg = EditUserDialog(u, self.user["id"], self)
        if dlg.exec_() == dlg.Accepted:
            self.refresh()

    def _on_reset(self, u):
        dlg = AdminResetPasswordDialog(u, self)
        dlg.exec_()

    def _on_toggle_active(self, u):
        # 不能禁用自己
        if u.get("id") == self.user["id"]:
            QMessageBox.warning(self, "操作禁止", "不能禁用您自己的账号")
            return
        # 如果要禁用唯一活跃管理员，禁止
        if u.get("is_active") and u.get("role") == "admin":
            if UserDAO.count_admins() <= 1:
                QMessageBox.warning(
                    self, "操作禁止",
                    "系统至少需要保留一个活跃的管理员"
                )
                return

        new_state = not u.get("is_active")
        action = "启用" if new_state else "禁用"
        ret = QMessageBox.question(
            self, "确认", f"确定要{action}用户 {u.get('username')} 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if ret != QMessageBox.Yes:
            return
        try:
            UserDAO.set_active(u["id"], new_state)
        except Exception as e:
            QMessageBox.critical(self, "失败", str(e))
            return
        self.refresh()

    def _on_delete(self, u):
        # 不能删自己
        if u.get("id") == self.user["id"]:
            QMessageBox.warning(self, "操作禁止", "不能删除您自己的账号")
            return
        # 不能删唯一活跃管理员
        if u.get("role") == "admin" and u.get("is_active"):
            if UserDAO.count_admins() <= 1:
                QMessageBox.warning(
                    self, "操作禁止",
                    "系统至少需要保留一个活跃的管理员"
                )
                return

        ret = QMessageBox.warning(
            self, "确认删除",
            f"确定要永久删除用户 <b>{u.get('username')}</b> 吗？"
            f"\n\n此操作将一并删除该用户的所有检测会话记录，且不可恢复！",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if ret != QMessageBox.Yes:
            return
        try:
            UserDAO.delete_user(u["id"])
        except Exception as e:
            QMessageBox.critical(self, "失败", str(e))
            return
        QMessageBox.information(self, "成功", "用户已删除")
        self.refresh()
