"""历史记录页面（阶段 4 实现）

功能：
  • 顶部统计汇总卡片（总会话数、总眨眼/哈欠/点头/手机/喝水/吸烟）
  • 中间：分页式（QTabWidget）：① 趋势图表  ② 会话明细表
  • 时间筛选（最近 7 天 / 30 天 / 全部）
"""
from datetime import datetime, timedelta
from PySide2.QtWidgets import (
    QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QWidget,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
    QComboBox, QGridLayout, QMessageBox, QSizePolicy,
)
from PySide2.QtCore import Qt
from PySide2.QtGui import QColor, QBrush

# 关键：让 matplotlib 找到 PySide2 而不是 PyQt5
import os
os.environ.setdefault("QT_API", "pyside2")

import matplotlib
matplotlib.use("Qt5Agg", force=True)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# 中文字体
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False

from .base_page import BasePage
from database import SessionDAO


# =====================================================================
# 汇总卡片
# =====================================================================
class SummaryCard(QWidget):
    def __init__(self, icon, title, color="#1a73e8", parent=None):
        super().__init__(parent)
        self.color = color
        self.setStyleSheet(
            f"QWidget {{ background: white; border-radius: 8px; "
            f"border: 1px solid #e5e7eb; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        title_label = QLabel(f"{icon}  {title}")
        title_label.setStyleSheet("color: #6b7280; font-size: 13px; border: none;")
        layout.addWidget(title_label)

        self.value_label = QLabel("0")
        self.value_label.setStyleSheet(
            f"color: {color}; font-size: 28px; font-weight: bold; border: none;"
        )
        layout.addWidget(self.value_label)

    def set_value(self, v):
        self.value_label.setText(str(v))


# =====================================================================
# 历史记录页
# =====================================================================
class HistoryPage(BasePage):
    page_title = "历史记录"

    def __init__(self, user=None, parent=None):
        super().__init__(user, parent)
        self.sessions = []
        self._build_ui()

    def _build_ui(self):
        # 顶部标题 + 筛选
        head = QHBoxLayout()
        title = QLabel("📊 历史记录")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1f2937;")
        head.addWidget(title)
        head.addStretch()

        head.addWidget(QLabel("时间范围："))
        self.range_combo = QComboBox()
        self.range_combo.addItems(["最近 7 天", "最近 30 天", "最近 90 天", "全部"])
        self.range_combo.setStyleSheet(
            "QComboBox { padding: 6px 10px; border: 1px solid #d1d5db; "
            "border-radius: 4px; background: white; }"
        )
        self.range_combo.currentIndexChanged.connect(self.refresh)
        head.addWidget(self.range_combo)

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

        # 导出按钮
        self.export_excel_btn = QPushButton("📊 Excel")
        self._style_export_btn(self.export_excel_btn, "#10b981", "#059669")
        self.export_excel_btn.clicked.connect(lambda: self._on_export("excel"))
        head.addWidget(self.export_excel_btn)

        self.export_pdf_btn = QPushButton("📄 PDF")
        self._style_export_btn(self.export_pdf_btn, "#8b5cf6", "#7c3aed")
        self.export_pdf_btn.clicked.connect(lambda: self._on_export("pdf"))
        head.addWidget(self.export_pdf_btn)

        self._main_layout.addLayout(head)

        # 汇总卡片
        cards_grid = QGridLayout()
        cards_grid.setSpacing(10)
        self.card_sessions = SummaryCard("📋", "检测会话", "#1a73e8")
        self.card_blinks = SummaryCard("👁", "眨眼总数", "#0ea5e9")
        self.card_yawns = SummaryCard("😮", "哈欠总数", "#f59e0b")
        self.card_nods = SummaryCard("🙇", "点头总数", "#ef4444")
        self.card_phone = SummaryCard("📱", "用手机", "#8b5cf6")
        self.card_drink = SummaryCard("🥤", "喝水", "#10b981")
        self.card_smoke = SummaryCard("🚬", "吸烟", "#dc2626")
        self.card_duration = SummaryCard("⏱", "总时长(分)", "#6366f1")

        cards_grid.addWidget(self.card_sessions, 0, 0)
        cards_grid.addWidget(self.card_blinks, 0, 1)
        cards_grid.addWidget(self.card_yawns, 0, 2)
        cards_grid.addWidget(self.card_nods, 0, 3)
        cards_grid.addWidget(self.card_phone, 1, 0)
        cards_grid.addWidget(self.card_drink, 1, 1)
        cards_grid.addWidget(self.card_smoke, 1, 2)
        cards_grid.addWidget(self.card_duration, 1, 3)
        self._main_layout.addLayout(cards_grid)

        # Tab：图表 / 会话表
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

        # ----- 图表 Tab -----
        self.chart_widget = QWidget()
        chart_layout = QVBoxLayout(self.chart_widget)
        chart_layout.setContentsMargins(8, 8, 8, 8)
        self.figure = Figure(figsize=(8, 5), dpi=90, tight_layout=True)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        chart_layout.addWidget(self.canvas)
        self.tab.addTab(self.chart_widget, "📈  趋势图表")

        # ----- 会话表 Tab -----
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "ID", "开始时间", "结束时间", "时长(秒)", "来源",
            "眨眼", "哈欠", "点头", "手机/喝水/吸烟", "疲劳"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setStyleSheet(
            "QHeaderView::section { background: #f3f4f6; color: #4b5563; "
            "padding: 6px; border: none; border-bottom: 1px solid #e5e7eb; }"
        )
        self.table.setStyleSheet(
            "QTableWidget { background: white; border: none; gridline-color: #f3f4f6; }"
            "QTableWidget::item { padding: 6px; }"
            "QTableWidget::item:selected { background: #dbeafe; color: #1a73e8; }"
        )
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.tab.addTab(self.table, "📋  会话明细")

        self._main_layout.addWidget(self.tab, 1)

    # ---------- 数据加载 ----------
    def on_show(self):
        self.refresh()

    def refresh(self):
        try:
            sessions = SessionDAO.list_by_user(self.user["id"], limit=1000)
        except Exception as e:
            QMessageBox.critical(self, "数据库错误", f"加载历史记录失败：\n{e}")
            return

        # 时间筛选
        now = datetime.now()
        days_map = {0: 7, 1: 30, 2: 90, 3: None}
        days = days_map.get(self.range_combo.currentIndex(), 7)
        if days is not None:
            cutoff = now - timedelta(days=days)
            sessions = [s for s in sessions if s.get("start_time") and s["start_time"] >= cutoff]

        self.sessions = sessions
        self._update_summary()
        self._update_table()
        self._update_chart()

    def _update_summary(self):
        s = self.sessions
        self.card_sessions.set_value(len(s))
        self.card_blinks.set_value(sum(x.get("total_blinks") or 0 for x in s))
        self.card_yawns.set_value(sum(x.get("total_yawns") or 0 for x in s))
        self.card_nods.set_value(sum(x.get("total_nods") or 0 for x in s))
        self.card_phone.set_value(sum(x.get("total_phone") or 0 for x in s))
        self.card_drink.set_value(sum(x.get("total_drink") or 0 for x in s))
        self.card_smoke.set_value(sum(x.get("total_smoke") or 0 for x in s))
        total_secs = sum(x.get("duration_seconds") or 0 for x in s)
        self.card_duration.set_value(round(total_secs / 60, 1))

    def _update_table(self):
        self.table.setRowCount(len(self.sessions))
        for row, s in enumerate(self.sessions):
            def fmt_dt(dt):
                if not dt:
                    return "—"
                if isinstance(dt, str):
                    return dt
                return dt.strftime("%Y-%m-%d %H:%M:%S")

            items = [
                str(s.get("id", "")),
                fmt_dt(s.get("start_time")),
                fmt_dt(s.get("end_time")),
                str(s.get("duration_seconds") or "—"),
                "摄像头" if s.get("video_source") == "camera" else f"文件({s.get('source_detail') or ''})",
                str(s.get("total_blinks") or 0),
                str(s.get("total_yawns") or 0),
                str(s.get("total_nods") or 0),
                f"{s.get('total_phone') or 0}/{s.get('total_drink') or 0}/{s.get('total_smoke') or 0}",
                s.get("fatigue_level") or "—",
            ]
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                if col == 9 and val == "疲劳":
                    item.setForeground(QBrush(QColor("#dc2626")))
                self.table.setItem(row, col, item)

    def _update_chart(self):
        """绘制按日期分组的事件统计柱状图"""
        self.figure.clear()

        if not self.sessions:
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, "暂无数据\n开始一次检测后，数据将在这里展示",
                    ha="center", va="center", fontsize=14, color="#9ca3af",
                    transform=ax.transAxes)
            ax.axis("off")
            self.canvas.draw()
            return

        # 按日期聚合
        agg = {}
        for s in self.sessions:
            dt = s.get("start_time")
            if not dt:
                continue
            key = dt.strftime("%m-%d") if hasattr(dt, "strftime") else str(dt)[:10]
            entry = agg.setdefault(key, {"blinks": 0, "yawns": 0, "nods": 0,
                                         "phone": 0, "drink": 0, "smoke": 0})
            entry["blinks"] += s.get("total_blinks") or 0
            entry["yawns"] += s.get("total_yawns") or 0
            entry["nods"] += s.get("total_nods") or 0
            entry["phone"] += s.get("total_phone") or 0
            entry["drink"] += s.get("total_drink") or 0
            entry["smoke"] += s.get("total_smoke") or 0

        days = sorted(agg.keys())
        if not days:
            return

        # 上下两个子图
        ax1 = self.figure.add_subplot(211)
        ax2 = self.figure.add_subplot(212)

        # 上：疲劳类（眨眼/哈欠/点头）—— 折线图
        blinks = [agg[d]["blinks"] for d in days]
        yawns = [agg[d]["yawns"] for d in days]
        nods = [agg[d]["nods"] for d in days]

        ax1.plot(days, blinks, "o-", label="眨眼", color="#0ea5e9", linewidth=2)
        ax1.plot(days, yawns, "s-", label="哈欠", color="#f59e0b", linewidth=2)
        ax1.plot(days, nods, "^-", label="点头", color="#ef4444", linewidth=2)
        ax1.set_title("疲劳指标趋势", fontsize=12, fontweight="bold")
        ax1.legend(loc="upper left", fontsize=9)
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.set_ylabel("次数")

        # 下：分心类（手机/喝水/吸烟）—— 堆叠柱状图
        phones = [agg[d]["phone"] for d in days]
        drinks = [agg[d]["drink"] for d in days]
        smokes = [agg[d]["smoke"] for d in days]

        x = range(len(days))
        ax2.bar(x, phones, label="手机", color="#8b5cf6")
        ax2.bar(x, drinks, bottom=phones, label="喝水", color="#10b981")
        bottom2 = [p + d for p, d in zip(phones, drinks)]
        ax2.bar(x, smokes, bottom=bottom2, label="吸烟", color="#dc2626")
        ax2.set_xticks(list(x))
        ax2.set_xticklabels(days, rotation=30, ha="right", fontsize=9)
        ax2.set_title("分心行为趋势", fontsize=12, fontweight="bold")
        ax2.legend(loc="upper left", fontsize=9)
        ax2.grid(True, linestyle="--", alpha=0.4, axis="y")
        ax2.set_ylabel("次数")

        self.canvas.draw()

    # ---------- 导出 ----------
    def _style_export_btn(self, btn, color, hover):
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background: {color}; color: white; border: none;
                border-radius: 4px; padding: 6px 14px; font-size: 13px;
            }}
            QPushButton:hover {{ background: {hover}; }}
            """
        )

    def _on_export(self, fmt):
        import os, time
        from PySide2.QtWidgets import QFileDialog

        if not self.sessions:
            QMessageBox.information(self, "提示", "当前没有可导出的会话数据")
            return

        ts = time.strftime("%Y%m%d_%H%M%S")
        default_name = f"EyeDrive_报告_{self.user.get('username','user')}_{ts}"
        if fmt == "excel":
            path, _ = QFileDialog.getSaveFileName(
                self, "保存 Excel 报告", default_name + ".xlsx",
                "Excel 文件 (*.xlsx)")
        else:
            path, _ = QFileDialog.getSaveFileName(
                self, "保存 PDF 报告", default_name + ".pdf",
                "PDF 文件 (*.pdf)")
        if not path:
            return

        try:
            from utils.exporter import export_excel, export_pdf
            if fmt == "excel":
                export_excel(self.sessions, self.user, path)
            else:
                export_pdf(self.sessions, self.user, path)
        except ImportError as e:
            QMessageBox.critical(
                self, "缺少依赖",
                f"导出失败，缺少必需的 Python 包：\n{e}\n\n请在终端运行：\n"
                f"pip install reportlab openpyxl")
            return
        except Exception as e:
            import traceback
            QMessageBox.critical(
                self, "导出失败",
                f"导出报告时发生错误：\n{e}\n\n{traceback.format_exc()[-600:]}")
            return

        ret = QMessageBox.information(
            self, "导出成功",
            f"报告已保存到：\n{path}\n\n是否打开所在文件夹？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
        if ret == QMessageBox.Yes:
            try:
                os.startfile(os.path.dirname(path))
            except Exception:
                pass
