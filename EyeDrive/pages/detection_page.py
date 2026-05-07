"""实时检测页面（阶段 3 实现）

把原 main_new.py 的检测逻辑移植到这里，并把每次会话保存到数据库。
"""
import os
import time
from datetime import datetime
from threading import Thread

import cv2
from PySide2.QtCore import Qt, QThread, Signal, QTimer
from PySide2.QtGui import QImage, QPixmap, QColor
from PySide2.QtWidgets import (
    QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QWidget, QFrame,
    QFileDialog, QMessageBox, QGridLayout, QPlainTextEdit, QSizePolicy,
)

from .base_page import BasePage
from database import SessionDAO, get_config

# ---- 检测阈值（从 config.json 读取） ----
_cfg = get_config().get("detection", {})
EYE_AR_THRESH = _cfg.get("eye_ar_thresh", 0.25)
EYE_AR_CONSEC_FRAMES = _cfg.get("eye_ar_consec_frames", 1)
MAR_THRESH = _cfg.get("mar_thresh", 0.65)
MOUTH_AR_CONSEC_FRAMES = _cfg.get("mouth_ar_consec_frames", 3)

# ---- 分心标签别名（兼容多数据集） ----
DISTRACTION_LABEL_ALIASES = {
    "phone": "phone", "cellphone": "phone", "cell_phone": "phone",
    "mobile": "phone", "mobile_phone": "phone", "using_phone": "phone",
    "use_phone": "phone", "texting": "phone", "calling": "phone",
    "drink": "drink", "drinking": "drink", "cup": "drink",
    "bottle": "drink", "water_bottle": "drink",
    "smoke": "smoke", "smoking": "smoke", "cigarette": "smoke",
}


def normalize_label(label):
    key = str(label).strip().lower().replace("-", "_").replace(" ", "_")
    return DISTRACTION_LABEL_ALIASES.get(key, key)


# =====================================================================
# 检测线程
# =====================================================================
class DetectionThread(QThread):
    """视频帧抓取 + 检测的后台线程"""

    frame_ready = Signal(object, float, float, list, float, bool)
    error_occurred = Signal(str)

    def __init__(self):
        super().__init__()
        self.cap = None
        self.running = False
        self.video_path = None
        self.last_time = time.time()
        self.frame_count = 0
        self.fps = 0.0

    def open_camera(self, camera_id=0):
        self.cap = cv2.VideoCapture(camera_id)
        return self.cap.isOpened()

    def open_video_file(self, path):
        self.cap = cv2.VideoCapture(path)
        self.video_path = path
        return self.cap.isOpened()

    def stop(self):
        self.running = False
        self.wait(2000)
        if self.cap:
            self.cap.release()
            self.cap = None

    def run(self):
        # 延迟导入 myframe（避免主线程启动 PyTorch/Dlib 阻塞 UI）
        try:
            import myframe
        except Exception as e:
            self.error_occurred.emit(f"加载检测模块失败：\n{e}")
            return

        self.running = True
        while self.running and self.cap and self.cap.isOpened():
            ok, frame = self.cap.read()
            if not ok:
                # 视频文件读完了
                break

            # FPS 统计
            self.frame_count += 1
            now = time.time()
            if now - self.last_time >= 1.0:
                self.fps = self.frame_count / (now - self.last_time)
                self.frame_count = 0
                self.last_time = now

            try:
                ret, processed = myframe.frametest(frame)
                labels, eye, mouth, nod = ret
                self.frame_ready.emit(processed, eye, mouth, labels, self.fps, nod)
            except Exception as e:
                self.error_occurred.emit(f"检测帧时出错：\n{e}")
                break


# =====================================================================
# 统计卡片
# =====================================================================
class StatCard(QWidget):
    def __init__(self, icon, title, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            "QWidget { background: white; border-radius: 8px; "
            "border: 1px solid #e5e7eb; }"
        )
        self.setFixedHeight(82)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(2)

        title_label = QLabel(f"{icon}  {title}")
        title_label.setStyleSheet("color: #6b7280; font-size: 12px; border: none;")
        layout.addWidget(title_label)

        self.value_label = QLabel("0")
        self.value_label.setStyleSheet(
            "color: #1f2937; font-size: 24px; font-weight: bold; border: none;"
        )
        layout.addWidget(self.value_label)

    def set_value(self, value):
        self.value_label.setText(str(value))


class StatusCard(QWidget):
    """有状态颜色变化的卡片"""

    def __init__(self, icon, title, parent=None):
        super().__init__(parent)
        self.icon = icon
        self.title = title
        self._update_style("#9ca3af")
        self.setFixedHeight(82)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(2)

        title_label = QLabel(f"{icon}  {title}")
        title_label.setStyleSheet("color: #6b7280; font-size: 12px; border: none;")
        layout.addWidget(title_label)

        self.status_label = QLabel("未检测")
        self.status_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; border: none;"
        )
        layout.addWidget(self.status_label)
        self._update_color("#9ca3af", "未检测")

    def _update_style(self, border_color):
        self.setStyleSheet(
            f"QWidget {{ background: white; border-radius: 8px; "
            f"border: 1px solid {border_color}; }}"
        )

    def _update_color(self, color, text):
        self._update_style(color)
        self.status_label.setText(text)
        self.status_label.setStyleSheet(
            f"color: {color}; font-size: 18px; font-weight: bold; border: none;"
        )

    def set_active(self, active):
        if active:
            self._update_color("#ef4444", "检测到")
        else:
            self._update_color("#9ca3af", "未检测")


# =====================================================================
# 检测页面
# =====================================================================
class DetectionPage(BasePage):
    page_title = "实时检测"

    def __init__(self, user=None, parent=None):
        super().__init__(user, parent)
        self.session_id = None  # 数据库 session id
        self.session_start_time = None
        self.video_source_type = "camera"
        self.video_source_detail = None

        # 计数器
        self._reset_counters()

        # UI
        self._build_ui()

        # 检测线程
        self.det_thread = DetectionThread()
        self.det_thread.frame_ready.connect(self.on_frame)
        self.det_thread.error_occurred.connect(self.on_error)

        # FPS 累积（用于计算 avg_fps）
        self._fps_samples = []

    def _reset_counters(self):
        self.total_blinks = 0
        self.total_yawns = 0
        self.total_nods = 0
        self.total_phone = 0
        self.total_drink = 0
        self.total_smoke = 0

        # 内部状态
        self.eye_counter = 0
        self.mouth_counter = 0
        self.total_frames = 0
        self.phone_last = -9999
        self.drink_last = -9999
        self.smoke_last = -9999
        self.distraction_timeout = 10
        self.fatigue_score = 0
        self.current_fatigue = "清醒"
        # 防重复计数：同一行为连续触发只计 1 次
        self.phone_active_prev = False
        self.drink_active_prev = False
        self.smoke_active_prev = False

    # ---------- UI ----------
    def _build_ui(self):
        title_row = QHBoxLayout()
        title = QLabel("📹 实时检测")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1f2937;")
        title_row.addWidget(title)
        title_row.addStretch()

        self.session_status_label = QLabel("● 未开始")
        self.session_status_label.setStyleSheet("color: #9ca3af; font-size: 13px;")
        title_row.addWidget(self.session_status_label)

        self._main_layout.addLayout(title_row)

        # 主区域：左视频 + 右统计
        body = QHBoxLayout()
        body.setSpacing(16)

        # ---- 左侧：视频显示 ----
        left = QVBoxLayout()
        left.setSpacing(10)

        self.video_label = QLabel()
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet(
            "background: #1f2937; color: #9ca3af; "
            "border-radius: 8px; font-size: 16px;"
        )
        self.video_label.setText("点击下方按钮开始检测")
        self.video_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        left.addWidget(self.video_label, 1)

        # 控制按钮
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(10)

        self.start_camera_btn = QPushButton("📷  打开摄像头")
        self.start_camera_btn.setCursor(Qt.PointingHandCursor)
        self._style_button(self.start_camera_btn, "#10b981", "#059669")
        self.start_camera_btn.clicked.connect(self.on_start_camera)
        ctrl_row.addWidget(self.start_camera_btn)

        self.open_file_btn = QPushButton("🎞  打开视频文件")
        self.open_file_btn.setCursor(Qt.PointingHandCursor)
        self._style_button(self.open_file_btn, "#1a73e8", "#1557b0")
        self.open_file_btn.clicked.connect(self.on_open_file)
        ctrl_row.addWidget(self.open_file_btn)

        self.stop_btn = QPushButton("⏹  停止检测")
        self.stop_btn.setCursor(Qt.PointingHandCursor)
        self._style_button(self.stop_btn, "#ef4444", "#dc2626")
        self.stop_btn.clicked.connect(self.on_stop)
        self.stop_btn.setEnabled(False)
        ctrl_row.addWidget(self.stop_btn)

        ctrl_row.addStretch()
        left.addLayout(ctrl_row)

        body.addLayout(left, 2)

        # ---- 右侧：统计 + 日志 ----
        right = QVBoxLayout()
        right.setSpacing(10)

        # 疲劳/分心总状态
        self.fatigue_label = QLabel("😊  清醒")
        self.fatigue_label.setAlignment(Qt.AlignCenter)
        self.fatigue_label.setStyleSheet(
            "background: #ecfdf5; color: #059669; font-size: 22px; "
            "font-weight: bold; padding: 16px; border-radius: 8px; "
            "border: 2px solid #10b981;"
        )
        self.fatigue_label.setMinimumHeight(70)
        right.addWidget(self.fatigue_label)

        # 统计卡片网格
        grid = QGridLayout()
        grid.setSpacing(10)
        self.blink_card = StatCard("👁", "眨眼次数")
        self.yawn_card = StatCard("😮", "哈欠次数")
        self.nod_card = StatCard("🙇", "点头次数")
        self.fps_card = StatCard("🎮", "FPS")
        self.phone_card = StatusCard("📱", "手机")
        self.drink_card = StatusCard("🥤", "喝水")
        self.smoke_card = StatusCard("🚬", "吸烟")
        self.eye_card = StatCard("📊", "眼睛开合")
        self.mouth_card = StatCard("📊", "嘴巴开合")

        grid.addWidget(self.blink_card, 0, 0)
        grid.addWidget(self.yawn_card, 0, 1)
        grid.addWidget(self.nod_card, 0, 2)
        grid.addWidget(self.phone_card, 1, 0)
        grid.addWidget(self.drink_card, 1, 1)
        grid.addWidget(self.smoke_card, 1, 2)
        grid.addWidget(self.eye_card, 2, 0)
        grid.addWidget(self.mouth_card, 2, 1)
        grid.addWidget(self.fps_card, 2, 2)
        right.addLayout(grid)

        # 日志区
        log_label = QLabel("📋  事件日志")
        log_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #374151;")
        right.addWidget(log_label)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumHeight(160)
        self.log_view.setStyleSheet(
            "background: white; border: 1px solid #e5e7eb; "
            "border-radius: 6px; font-family: Consolas; font-size: 12px;"
        )
        right.addWidget(self.log_view)

        body.addLayout(right, 1)
        self._main_layout.addLayout(body)

    def _style_button(self, btn, color, hover):
        btn.setStyleSheet(
            f"""
            QPushButton {{
                background: {color}; color: white; border: none;
                border-radius: 6px; padding: 10px 18px;
                font-size: 14px; font-weight: bold;
            }}
            QPushButton:hover {{ background: {hover}; }}
            QPushButton:disabled {{ background: #d1d5db; color: #6b7280; }}
            """
        )

    # ---------- 操作 ----------
    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_view.appendPlainText(f"[{ts}] {msg}")

    def _begin_session(self, source_type, source_detail=None):
        """启动新检测会话：清零计数 + 数据库建会话记录"""
        self._reset_counters()
        self._fps_samples = []
        self._refresh_stats_ui()

        try:
            self.session_id = SessionDAO.create_session(
                user_id=self.user["id"],
                video_source=source_type,
                source_detail=source_detail,
            )
        except Exception as e:
            QMessageBox.critical(self, "数据库错误", f"创建会话失败：\n{e}")
            return False

        self.session_start_time = datetime.now()
        self.video_source_type = source_type
        self.video_source_detail = source_detail
        self.session_status_label.setText("● 检测中")
        self.session_status_label.setStyleSheet("color: #ef4444; font-size: 13px;")
        self.start_camera_btn.setEnabled(False)
        self.open_file_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

        self.log(f"会话已开始（ID={self.session_id}, 来源={source_type}）")
        return True

    def on_start_camera(self):
        if not self.det_thread.open_camera(0):
            QMessageBox.warning(self, "错误", "无法打开摄像头，请检查设备")
            return
        if not self._begin_session("camera"):
            self.det_thread.stop()
            return
        self.det_thread.start()

    def on_open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "", "视频文件 (*.mp4 *.avi *.mov *.mkv)"
        )
        if not path:
            return
        if not self.det_thread.open_video_file(path):
            QMessageBox.warning(self, "错误", "无法打开该视频文件")
            return
        if not self._begin_session("file", source_detail=os.path.basename(path)):
            self.det_thread.stop()
            return
        self.det_thread.start()

    def on_stop(self):
        self.det_thread.stop()
        self._finalize_session()
        self.video_label.setText("检测已停止")
        self.video_label.setPixmap(QPixmap())
        self.start_camera_btn.setEnabled(True)
        self.open_file_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.session_status_label.setText("● 已结束")
        self.session_status_label.setStyleSheet("color: #9ca3af; font-size: 13px;")

    def _finalize_session(self):
        """结束会话：更新数据库统计"""
        if not self.session_id:
            return
        duration = None
        if self.session_start_time:
            duration = int((datetime.now() - self.session_start_time).total_seconds())
        avg_fps = (sum(self._fps_samples) / len(self._fps_samples)) if self._fps_samples else None

        try:
            SessionDAO.finish_session(
                session_id=self.session_id,
                totals={
                    "blinks": self.total_blinks,
                    "yawns": self.total_yawns,
                    "nods": self.total_nods,
                    "phone": self.total_phone,
                    "drink": self.total_drink,
                    "smoke": self.total_smoke,
                },
                avg_fps=avg_fps,
                fatigue_level=self.current_fatigue,
                duration_seconds=duration,
            )
            self.log(
                f"会话已结束。眨眼 {self.total_blinks} | 哈欠 {self.total_yawns} | "
                f"点头 {self.total_nods} | 手机 {self.total_phone} | "
                f"喝水 {self.total_drink} | 吸烟 {self.total_smoke}"
            )
        except Exception as e:
            QMessageBox.warning(self, "保存失败", f"会话总结保存失败：\n{e}")

        self.session_id = None
        self.session_start_time = None

    # ---------- 帧处理 ----------
    def on_frame(self, frame, eye, mouth, labels, fps, nod):
        self.total_frames += 1
        if fps:
            self._fps_samples.append(fps)
        self.fps_card.set_value(f"{fps:.1f}")

        # 显示视频
        self._show_frame(frame)

        # 数值显示
        self.eye_card.set_value(f"{eye:.3f}")
        self.mouth_card.set_value(f"{mouth:.3f}")

        # 眨眼判断
        if eye < EYE_AR_THRESH:
            self.eye_counter += 1
        else:
            if self.eye_counter >= EYE_AR_CONSEC_FRAMES:
                self.total_blinks += 1
                self.blink_card.set_value(self.total_blinks)
                self._save_event("blink", f"eye={eye:.3f}")
            self.eye_counter = 0

        # 哈欠判断
        if mouth > MAR_THRESH:
            self.mouth_counter += 1
        else:
            if self.mouth_counter >= MOUTH_AR_CONSEC_FRAMES:
                self.total_yawns += 1
                self.yawn_card.set_value(self.total_yawns)
                self._save_event("yawn", f"mouth={mouth:.3f}")
                self.log(f"😮 检测到哈欠（第 {self.total_yawns} 次）")
            self.mouth_counter = 0

        # 点头
        if nod:
            self.total_nods += 1
            self.nod_card.set_value(self.total_nods)
            self._save_event("nod")
            self.log(f"🙇 检测到点头（第 {self.total_nods} 次）")

        # 分心检测（labels 是 YOLOv5 返回的标签列表）
        phone_now = drink_now = smoke_now = False
        for raw in labels:
            label = normalize_label(raw)
            if label == "phone":
                phone_now = True
                self.phone_last = self.total_frames
            elif label == "drink":
                drink_now = True
                self.drink_last = self.total_frames
            elif label == "smoke":
                smoke_now = True
                self.smoke_last = self.total_frames

        # 持续帧判断 (10 帧内仍认为活跃)
        phone_active = (self.total_frames - self.phone_last <= self.distraction_timeout) and phone_now
        drink_active = (self.total_frames - self.drink_last <= self.distraction_timeout) and drink_now
        smoke_active = (self.total_frames - self.smoke_last <= self.distraction_timeout) and smoke_now

        self.phone_card.set_active(phone_active)
        self.drink_card.set_active(drink_active)
        self.smoke_card.set_active(smoke_active)

        # 边沿触发计数（从 false -> true 时计 1 次）
        if phone_active and not self.phone_active_prev:
            self.total_phone += 1
            self._save_event("phone")
            self.log(f"📱 检测到使用手机（第 {self.total_phone} 次）")
        if drink_active and not self.drink_active_prev:
            self.total_drink += 1
            self._save_event("drink")
            self.log(f"🥤 检测到喝水（第 {self.total_drink} 次）")
        if smoke_active and not self.smoke_active_prev:
            self.total_smoke += 1
            self._save_event("smoke")
            self.log(f"🚬 检测到吸烟（第 {self.total_smoke} 次）")

        self.phone_active_prev = phone_active
        self.drink_active_prev = drink_active
        self.smoke_active_prev = smoke_active

        # 简单疲劳评估：根据眨眼/哈欠/点头次数综合
        self._update_fatigue_level()

    def _show_frame(self, frame):
        """把 BGR ndarray 转成 QPixmap 并显示"""
        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb.shape
            qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
            pix = QPixmap.fromImage(qimg).scaled(
                self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            self.video_label.setPixmap(pix)
        except Exception as e:
            self.log(f"显示帧失败: {e}")

    def _update_fatigue_level(self):
        # 简单评分规则（阶段 4 的图表会展示更细的分析）
        score = self.total_yawns * 2 + self.total_nods * 3 + self.total_blinks * 0.1
        if self.total_frames > 0 and score / max(1, self.total_frames / 100) > 4:
            self.current_fatigue = "疲劳"
            self.fatigue_label.setText("😴  疲劳警告")
            self.fatigue_label.setStyleSheet(
                "background: #fee2e2; color: #dc2626; font-size: 22px; "
                "font-weight: bold; padding: 16px; border-radius: 8px; "
                "border: 2px solid #ef4444;"
            )
        else:
            self.current_fatigue = "清醒"
            self.fatigue_label.setText("😊  清醒")
            self.fatigue_label.setStyleSheet(
                "background: #ecfdf5; color: #059669; font-size: 22px; "
                "font-weight: bold; padding: 16px; border-radius: 8px; "
                "border: 2px solid #10b981;"
            )

    def _save_event(self, event_type, details=None):
        """异步把事件写库（用线程，避免阻塞 UI）"""
        if not self.session_id:
            return
        sid = self.session_id

        def _do():
            try:
                SessionDAO.add_event(sid, event_type, details)
            except Exception:
                pass

        Thread(target=_do, daemon=True).start()

    def _refresh_stats_ui(self):
        """会话开始时清空 UI 计数"""
        self.blink_card.set_value(0)
        self.yawn_card.set_value(0)
        self.nod_card.set_value(0)
        self.phone_card.set_active(False)
        self.drink_card.set_active(False)
        self.smoke_card.set_active(False)
        self.eye_card.set_value("0.000")
        self.mouth_card.set_value("0.000")
        self.fps_card.set_value("0.0")
        self.fatigue_label.setText("😊  清醒")
        self.fatigue_label.setStyleSheet(
            "background: #ecfdf5; color: #059669; font-size: 22px; "
            "font-weight: bold; padding: 16px; border-radius: 8px; "
            "border: 2px solid #10b981;"
        )
        self.log_view.clear()

    def on_error(self, msg):
        QMessageBox.critical(self, "检测错误", msg)
        self.on_stop()

    def on_hide(self):
        """切换到其他页面时如果还在检测，自动停止（避免后台资源占用）"""
        # 不自动停止 —— 让用户主动停。但下次切回来时仍正常运行。
        pass

    def closeEvent(self, event):
        # 主窗口关闭时停止检测
        if self.det_thread and self.det_thread.isRunning():
            self.det_thread.stop()
            self._finalize_session()
        super().closeEvent(event)
