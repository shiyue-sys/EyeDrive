"""管理员全员数据看板（阶段 6 完整版）"""
import os
import time
from PySide2.QtWidgets import (
    QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QWidget, QGridLayout,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QComboBox, QFileDialog,
)
from PySide2.QtCore import Qt
from PySide2.QtGui import QColor, QBrush

from .base_page import BasePage
from database import UserDAO, SessionDAO


# ----- 卡片 -----
class SummaryCard(QWidget):
    def __init__(self, icon, title, color="#1a73e8", parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            "QWidget { background: white; border-radius: 8px; "
            "border: 1px solid #e5e7eb; }"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        title_label = QLabel(f"{icon}  {title}")
        title_label.setStyleSheet("color: #6b7280; font-size: 13px; border: none;")
        layout.addWidget(title_label)

        self.value_label = QLabel("0")
        self.value_label.setStyleSheet(
            f"color: {color}; font-size: 26px; font-weight: bold; border: none;"
        )
        layout.addWidget(self.value_label)

    def set_value(self, v):
        self.value_label.setText(str(v))


class AdminDashboardPage(BasePage):
    page_title = "全员数据"

    def __init__(self, user=None, parent=None):
        super().__init__(user, parent)
        self.all_sessions = []
        self.all_users = []
        self._build_ui()

    def _build_ui(self):
        # 顶部
        head = QHBoxLayout()
        title = QLabel("📈 全员数据")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1f2937;")
        head.addWidget(title)
        head.addStretch()

        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.setStyleSheet(
            """
            QPushButton {
                background: #1a73e8; color: white; border: none;
                border-radius: 4px; padding: 6px 14px; font-size: 13px;
            }
            QPushButton:hover { background: #1557b0; }
            """
        )
        self.refresh_btn.clicked.connect(self.refresh)
        head.addWidget(self.refresh_btn)

        # 导出
        self.export_btn = QPushButton("📊 导出全员 Excel")
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.setStyleSheet(
            """
            QPushButton {
                background: #10b981; color: white; border: none;
                border-radius: 4px; padding: 6px 14px; font-size: 13px;
            }
            QPushButton:hover { background: #059669; }
            """
        )
        self.export_btn.clicked.connect(self._on_export_excel)
        head.addWidget(self.export_btn)

        self._main_layout.addLayout(head)

        # 汇总卡片
        cards = QGridLayout()
        cards.setSpacing(10)
        self.card_users = SummaryCard("👥", "总用户数", "#1a73e8")
        self.card_sessions = SummaryCard("📋", "总会话数", "#0ea5e9")
        self.card_minutes = SummaryCard("⏱", "总检测时长(分)", "#6366f1")
        self.card_fatigue = SummaryCard("⚠️", "疲劳会话数", "#ef4444")
        self.card_blinks = SummaryCard("👁", "总眨眼", "#0ea5e9")
        self.card_yawns = SummaryCard("😮", "总哈欠", "#f59e0b")
        self.card_phone = SummaryCard("📱", "用手机", "#8b5cf6")
        self.card_smoke = SummaryCard("🚬", "吸烟", "#dc2626")

        cards.addWidget(self.card_users, 0, 0)
        cards.addWidget(self.card_sessions, 0, 1)
        cards.addWidget(self.card_minutes, 0, 2)
        cards.addWidget(self.card_fatigue, 0, 3)
        cards.addWidget(self.card_blinks, 1, 0)
        cards.addWidget(self.card_yawns, 1, 1)
        cards.addWidget(self.card_phone, 1, 2)
        cards.addWidget(self.card_smoke, 1, 3)
        self._main_layout.addLayout(cards)

        # Tab：会话列表 / 用户排行
        self.tab = QTabWidget()
        self.tab.setStyleSheet(
            """
            QTabWidget::pane { border: 1px solid #e5e7eb; border-radius: 8px; background: white; }
            QTabBar::tab {
                background: #f3f4f6; padding: 8px 18px; margin-right: 2px;
                border-top-left-radius: 6px; border-top-right-radius: 6px;
                font-size: 13px; color: #4b5563;
            }
            QTabBar::tab:selected { background: white; color: #1a73e8; font-weight: bold; }
            """
        )

        # ---- 全员会话 ----
        self.session_table = QTableWidget()
        self.session_table.setColumnCount(11)
        self.session_table.setHorizontalHeaderLabels([
            "会话ID", "用户名", "昵称", "开始时间", "时长(秒)", "来源",
            "眨眼", "哈欠", "点头", "手机/喝水/吸烟", "疲劳"
        ])
        self.session_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.session_table.horizontalHeader().setStyleSheet(
            "QHeaderView::section { background: #f3f4f6; color: #4b5563; "
            "padding: 6px; border: none; border-bottom: 1px solid #e5e7eb; }"
        )
        self.session_table.setStyleSheet(
            "QTableWidget { background: white; border: none; gridline-color: #f3f4f6; }"
            "QTableWidget::item { padding: 6px; }"
        )
        self.session_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.session_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.session_table.setAlternatingRowColors(True)
        self.tab.addTab(self.session_table, "📋  全员会话")

        # ---- 用户排行 ----
        self.rank_widget = QWidget()
        rank_layout = QVBoxLayout(self.rank_widget)
        rank_layout.setContentsMargins(8, 8, 8, 8)

        rank_head = QHBoxLayout()
        rank_head.addWidget(QLabel("排序方式："))
        self.rank_combo = QComboBox()
        self.rank_combo.addItem("按检测次数（多→少）", "sessions")
        self.rank_combo.addItem("按疲劳次数（多→少）", "fatigue")
        self.rank_combo.addItem("按分心次数（多→少）", "distract")
        self.rank_combo.addItem("按总检测时长（多→少）", "duration")
        self.rank_combo.setStyleSheet(
            "QComboBox { background: white; border: 1px solid #d1d5db; "
            "border-radius: 4px; padding: 6px 10px; }"
        )
        self.rank_combo.currentIndexChanged.connect(self._update_rank_table)
        rank_head.addWidget(self.rank_combo)
        rank_head.addStretch()
        rank_layout.addLayout(rank_head)

        self.rank_table = QTableWidget()
        self.rank_table.setColumnCount(8)
        self.rank_table.setHorizontalHeaderLabels([
            "排名", "用户名", "昵称", "检测次数", "总时长(分)",
            "疲劳次数", "分心总数", "高风险标记"
        ])
        self.rank_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.rank_table.horizontalHeader().setStyleSheet(
            "QHeaderView::section { background: #f3f4f6; color: #4b5563; "
            "padding: 6px; border: none; border-bottom: 1px solid #e5e7eb; }"
        )
        self.rank_table.setStyleSheet(
            "QTableWidget { background: white; border: none; gridline-color: #f3f4f6; }"
            "QTableWidget::item { padding: 6px; }"
        )
        self.rank_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.rank_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.rank_table.setAlternatingRowColors(True)
        rank_layout.addWidget(self.rank_table, 1)

        self.tab.addTab(self.rank_widget, "🏆  用户排行")

        self._main_layout.addWidget(self.tab, 1)

    # ---------- 数据 ----------
    def on_show(self):
        self.refresh()

    def refresh(self):
        try:
            self.all_users = UserDAO.list_all()
            self.all_sessions = SessionDAO.list_all(limit=5000)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载数据失败：\n{e}")
            return

        self._update_summary()
        self._update_session_table()
        self._update_rank_table()

    def _update_summary(self):
        s = self.all_sessions
        self.card_users.set_value(len(self.all_users))
        self.card_sessions.set_value(len(s))
        total_secs = sum(x.get("duration_seconds") or 0 for x in s)
        self.card_minutes.set_value(round(total_secs / 60, 1))
        self.card_fatigue.set_value(sum(1 for x in s if x.get("fatigue_level") == "疲劳"))
        self.card_blinks.set_value(sum(x.get("total_blinks") or 0 for x in s))
        self.card_yawns.set_value(sum(x.get("total_yawns") or 0 for x in s))
        self.card_phone.set_value(sum(x.get("total_phone") or 0 for x in s))
        self.card_smoke.set_value(sum(x.get("total_smoke") or 0 for x in s))

    def _update_session_table(self):
        self.session_table.setRowCount(len(self.all_sessions))
        for row, s in enumerate(self.all_sessions):
            def fmt_dt(dt):
                if not dt:
                    return "—"
                if isinstance(dt, str):
                    return dt
                return dt.strftime("%Y-%m-%d %H:%M")

            items = [
                str(s.get("id", "")),
                s.get("username") or "—",
                s.get("nickname") or "—",
                fmt_dt(s.get("start_time")),
                str(s.get("duration_seconds") or "—"),
                "摄像头" if s.get("video_source") == "camera" else "视频文件",
                str(s.get("total_blinks") or 0),
                str(s.get("total_yawns") or 0),
                str(s.get("total_nods") or 0),
                f"{s.get('total_phone') or 0}/{s.get('total_drink') or 0}/{s.get('total_smoke') or 0}",
                s.get("fatigue_level") or "—",
            ]
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                if col == 10 and val == "疲劳":
                    item.setForeground(QBrush(QColor("#dc2626")))
                self.session_table.setItem(row, col, item)

    def _update_rank_table(self):
        # 按用户聚合
        agg = {}
        for s in self.all_sessions:
            uid = s.get("user_id")
            if not uid:
                continue
            entry = agg.setdefault(uid, dict(
                user_id=uid, username=s.get("username") or "",
                nickname=s.get("nickname") or "",
                sessions=0, duration=0, fatigue=0, distract=0,
            ))
            entry["sessions"] += 1
            entry["duration"] += s.get("duration_seconds") or 0
            if s.get("fatigue_level") == "疲劳":
                entry["fatigue"] += 1
            entry["distract"] += (s.get("total_phone") or 0) + (s.get("total_drink") or 0) + (s.get("total_smoke") or 0)

        # 把没参与过检测的用户也加上（0 数据）
        for u in self.all_users:
            if u["id"] not in agg:
                agg[u["id"]] = dict(
                    user_id=u["id"], username=u.get("username") or "",
                    nickname=u.get("nickname") or "",
                    sessions=0, duration=0, fatigue=0, distract=0,
                )

        sort_key = self.rank_combo.currentData() or "sessions"
        sorted_list = sorted(agg.values(), key=lambda x: x[sort_key], reverse=True)

        self.rank_table.setRowCount(len(sorted_list))
        for row, e in enumerate(sorted_list):
            mins = round(e["duration"] / 60, 1)
            high_risk = (e["fatigue"] >= 3) or (e["distract"] >= 20)
            risk_text = "⚠️ 高风险" if high_risk else "✓ 正常"

            items = [
                str(row + 1),
                e["username"],
                e["nickname"] or "—",
                str(e["sessions"]),
                str(mins),
                str(e["fatigue"]),
                str(e["distract"]),
                risk_text,
            ]
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                if col == 0:
                    f = item.font(); f.setBold(True); item.setFont(f)
                    if row < 3:
                        item.setForeground(QBrush(QColor("#f59e0b")))  # 前三名标橙色
                if col == 7:
                    if high_risk:
                        item.setForeground(QBrush(QColor("#dc2626")))
                        f = item.font(); f.setBold(True); item.setFont(f)
                    else:
                        item.setForeground(QBrush(QColor("#10b981")))
                self.rank_table.setItem(row, col, item)

    # ---------- 导出 ----------
    def _on_export_excel(self):
        if not self.all_sessions:
            QMessageBox.information(self, "提示", "没有可导出的数据")
            return

        ts = time.strftime("%Y%m%d_%H%M%S")
        path, _ = QFileDialog.getSaveFileName(
            self, "保存全员 Excel 报告",
            f"EyeDrive_全员报告_{ts}.xlsx", "Excel 文件 (*.xlsx)"
        )
        if not path:
            return

        try:
            from utils.exporter import export_excel
            # 用一个虚拟 user_info 表示"全员"
            fake_user = {
                "username": "[全部用户]",
                "nickname": "管理员视图",
                "role": "admin",
            }
            export_excel(self.all_sessions, fake_user, path)
        except ImportError as e:
            QMessageBox.critical(
                self, "缺少依赖",
                f"导出失败：\n{e}\n\n请安装：pip install openpyxl"
            )
            return
        except Exception as e:
            import traceback
            QMessageBox.critical(
                self, "导出失败",
                f"{e}\n\n{traceback.format_exc()[-600:]}"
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
