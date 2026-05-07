"""左侧侧边栏：导航菜单"""
from PySide2.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QFrame, QSpacerItem, QSizePolicy,
)
from PySide2.QtCore import Qt, Signal


class SidebarButton(QPushButton):
    """侧边栏按钮（可选中状态）"""

    def __init__(self, icon_text, label, parent=None):
        super().__init__(parent)
        self.setText(f"  {icon_text}   {label}")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(46)
        self.setStyleSheet(
            """
            QPushButton {
                background: transparent;
                color: #cbd5e1;
                border: none;
                border-radius: 6px;
                padding: 9px 14px;
                text-align: left;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #0b1b31;
                color: #ffffff;
            }
            QPushButton:checked {
                background: #2563eb;
                color: white;
                font-weight: bold;
            }
            """
        )


class Sidebar(QWidget):
    """左侧导航栏"""

    page_changed = Signal(str)  # 发出 page key 字符串

    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.buttons = {}
        self.setFixedWidth(232)
        self.setStyleSheet("background: #020617;")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 20, 12, 12)
        layout.setSpacing(8)

        # Logo / 标题
        logo = QLabel("👁  EyeDrive")
        logo.setStyleSheet(
            "color: #ffffff; font-size: 21px; font-weight: bold; padding: 8px 12px;"
        )
        layout.addWidget(logo)

        subtitle = QLabel("驾驶员安全检测系统")
        subtitle.setStyleSheet("color: #94a3b8; font-size: 12px; padding: 0 12px;")
        layout.addWidget(subtitle)

        layout.addSpacing(20)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #123b63; background: #123b63; max-height: 1px;")
        layout.addWidget(line)

        layout.addSpacing(10)

        # 菜单项（普通用户可见）
        self._add_button("detection", "📹", "实时检测")
        self._add_button("history", "📊", "历史记录")
        self._add_button("profile", "👤", "个人资料")

        # 管理员专属菜单
        if self.user.get("role") == "admin":
            layout.addSpacing(10)
            admin_label = QLabel("管理员")
            admin_label.setStyleSheet(
                "color: #718096; font-size: 11px; padding: 4px 12px; "
                "letter-spacing: 1px; text-transform: uppercase;"
            )
            layout.addWidget(admin_label)
            self._add_button("admin_users", "👥", "用户管理")
            self._add_button("admin_dashboard", "📈", "全员数据")

        # 弹簧把"关于"推到底部
        layout.addStretch()

        # 关于
        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        line2.setStyleSheet("color: #123b63; background: #123b63; max-height: 1px;")
        layout.addWidget(line2)
        self._add_button("about", "ℹ️", "关于")

        # 把按钮加进 layout（前面已经临时存到 self.buttons）
        # 需要按字典顺序重排：detection, history, profile, [admin_users, admin_dashboard], about
        # 实际上 _add_button 已经按顺序加进 layout 了

        # 默认选中第一项
        first_key = next(iter(self.buttons))
        self.buttons[first_key].setChecked(True)

    def _add_button(self, key, icon, label):
        btn = SidebarButton(icon, label)
        # 用 *args 兼容 PySide2 的 clicked(bool) 签名识别问题
        btn.clicked.connect(lambda *args, k=key: self._on_click(k))
        self.buttons[key] = btn
        self.layout().addWidget(btn)

    def _on_click(self, key):
        # 单选效果：取消其他按钮的选中
        for k, btn in self.buttons.items():
            btn.setChecked(k == key)
        self.page_changed.emit(key)

    def set_active(self, key):
        """外部代码切换页面时调用"""
        if key in self.buttons:
            for k, btn in self.buttons.items():
                btn.setChecked(k == key)
