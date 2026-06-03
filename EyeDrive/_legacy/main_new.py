# AI辅助生成：DeepSeek-R1-0528, 2026-03-28
# 图表分析功能集成：2026-04-13
import sys
import os
import time
import json
import csv
from datetime import datetime
from threading import Thread
from PySide2 import QtWidgets, QtCore, QtGui
from PySide2.QtWidgets import QMainWindow, QFileDialog, QMessageBox
from PySide2.QtCore import QDir, QTimer, Slot, QThread, Signal
from PySide2.QtGui import QPixmap, QImage
from ui_mainwindow_final import Ui_MainWindow
import cv2
import myframe

# 尝试导入图表分析器
try:
    from chart_analyzer import ChartAnalyzer
    CHART_ANALYZER_AVAILABLE = True
except ImportError:
    CHART_ANALYZER_AVAILABLE = False
    print("⚠️ 图表分析器不可用，请确保已安装pandas和matplotlib")

# 定义变量
EYE_AR_THRESH = 0.25        # 眼睛长宽比 
EYE_AR_CONSEC_FRAMES = 1    # 闪烁阈值 - 修改为1（连续一帧低于0.28就算为一次眨眼）
MAR_THRESH = 0.65           # 打哈欠长宽比
MOUTH_AR_CONSEC_FRAMES = 3  # 闪烁阈值

DISTRACTION_LABEL_ALIASES = {
    "phone": "phone",
    "cellphone": "phone",
    "cell_phone": "phone",
    "mobile": "phone",
    "mobile_phone": "phone",
    "using_phone": "phone",
    "use_phone": "phone",
    "texting": "phone",
    "calling": "phone",
    "drink": "drink",
    "drinking": "drink",
    "cup": "drink",
    "bottle": "drink",
    "water_bottle": "drink",
    "smoke": "smoke",
    "smoking": "smoke",
    "cigarette": "smoke",
}


def normalize_detection_label(label):
    """把不同数据集里的同义标签统一成应用端使用的 phone/drink/smoke。"""
    key = str(label).strip().lower().replace("-", "_").replace(" ", "_")
    return DISTRACTION_LABEL_ALIASES.get(key, key)

class DetectionThread(QThread):
    """检测线程，用于处理视频帧"""
    frame_processed = Signal(object, float, float, list, float, bool)
    
    def __init__(self):
        super().__init__()
        self.cap = None
        self.running = False
        self.fps = 0.0
        self.last_time = time.time()
        self.frame_count = 0
        
    def start_camera(self, camera_id=0):
        """启动摄像头"""
        self.cap = cv2.VideoCapture(camera_id)
        if not self.cap.isOpened():
            return False
        self.running = True
        return True
        
    def stop(self):
        """停止线程"""
        self.running = False
        self.wait()
        if self.cap:
            self.cap.release()
            
    def run(self):
        """线程主循环"""
        while self.running and self.cap and self.cap.isOpened():
            success, frame = self.cap.read()
            if not success:
                continue
                
            # 计算FPS
            self.frame_count += 1
            current_time = time.time()
            if current_time - self.last_time >= 1.0:
                self.fps = self.frame_count / (current_time - self.last_time)
                self.frame_count = 0
                self.last_time = current_time
            
            # 检测
            ret, processed_frame = myframe.frametest(frame)
            lab, eye, mouth, nod = ret
            
            # 发射信号（增加nod点头检测结果）
            self.frame_processed.emit(processed_frame, eye, mouth, lab, self.fps, nod)

class DataRecorder:
    """数据记录器"""
    def __init__(self):
        self.records = []
        self.session_start = datetime.now()
        self.session_id = self.session_start.strftime("%Y%m%d_%H%M%S")
        
    def add_record(self, timestamp, fatigue_level, behaviors, eye_aspect, mouth_aspect, blink_count, yawn_count, nod_count, distraction_status, distraction_details):
        """添加记录"""
        record = {
            "timestamp": timestamp,
            "fatigue_level": fatigue_level,
            "behaviors": behaviors,
            "eye_aspect": eye_aspect,
            "mouth_aspect": mouth_aspect,
            "blink_count": blink_count,
            "yawn_count": yawn_count,
            "nod_count": nod_count,  # 新增：点头次数
            "distraction_status": distraction_status,  # 新增：分心状态（正常/警告）
            "distraction_details": distraction_details  # 新增：分心行为详情
        }
        self.records.append(record)
        return record
        
    def export_csv(self, filename=None):
        """导出为CSV"""
        if not filename:
            filename = f"driving_report_{self.session_id}.csv"
            
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                "timestamp", "fatigue_level", "behaviors", 
                "eye_aspect", "mouth_aspect", "blink_count", "yawn_count", "nod_count",
                "distraction_status", "distraction_details"
            ])
            writer.writeheader()
            writer.writerows(self.records)
            
        return filename
        
    def export_json(self, filename=None):
        """导出为JSON"""
        if not filename:
            filename = f"driving_report_{self.session_id}.json"
            
        report = {
            "session_id": self.session_id,
            "session_start": self.session_start.isoformat(),
            "session_end": datetime.now().isoformat(),
            "total_records": len(self.records),
            "records": self.records
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
            
        return filename
        
    def get_statistics(self):
        """获取统计信息"""
        if not self.records:
            return {}
            
        total_fatigue = sum(1 for r in self.records if r["fatigue_level"] == "疲劳")
        total_distracted = sum(1 for r in self.records if r["behaviors"])
        
        stats = {
            "total_records": len(self.records),
            "fatigue_percentage": (total_fatigue / len(self.records)) * 100 if self.records else 0,
            "distracted_percentage": (total_distracted / len(self.records)) * 100 if self.records else 0,
            "avg_eye_aspect": sum(r["eye_aspect"] for r in self.records) / len(self.records) if self.records else 0,
            "avg_mouth_aspect": sum(r["mouth_aspect"] for r in self.records) / len(self.records) if self.records else 0,
            "total_blinks": self.records[-1]["blink_count"] if self.records else 0,
            "total_yawns": self.records[-1]["yawn_count"] if self.records else 0,
            "total_nods": self.records[-1]["nod_count"] if self.records else 0
        }
        
        return stats

class AudioAlert:
    """声音预警系统"""
    def __init__(self):
        self.alert_playing = False
        self.last_fatigue_alert_time = 0
        self.last_distraction_alert_time = 0
        self.fatigue_alert_cooldown = 5  # 疲劳预警冷却时间（秒）
        self.distraction_alert_cooldown = 4  # 分心预警冷却时间（秒）
        
        # 新增：疲劳持续计时相关
        self.fatigue_start_time = 0          # 疲劳状态开始时间
        self.fatigue_consecutive = False     # 是否连续处于疲劳状态
        self.fatigue_5s_alerted = False      # 是否已经触发过5秒急促报警
        self.last_urgent_beep_time = 0       # 上次急促报警时间（用于持续报警）
        
        # 新增：进度条一半报警
        self.half_progress_alerted = False   # 是否已经触发过半进度报警
        
    def play_alert(self, alert_type):
        """播放预警声音"""
        current_time = time.time()
        
        if alert_type == "fatigue":
            # 检查疲劳预警冷却时间
            if current_time - self.last_fatigue_alert_time < self.fatigue_alert_cooldown:
                return
            self.last_fatigue_alert_time = current_time
        elif alert_type == "distraction":
            # 检查分心预警冷却时间
            if current_time - self.last_distraction_alert_time < self.distraction_alert_cooldown:
                return
            self.last_distraction_alert_time = current_time
        
        # 这里使用系统声音，实际可以替换为自定义音频文件
        try:
            import winsound
            if alert_type == "fatigue":
                # 疲劳预警 - 较急促的声音（只在真正疲劳时报警）
                winsound.Beep(800, 500)
                time.sleep(0.3)
                winsound.Beep(600, 500)
            elif alert_type == "distraction":
                # 分心预警 - 警告音（减少频率）
                winsound.Beep(1000, 300)
                time.sleep(0.2)
                winsound.Beep(1000, 300)
            elif alert_type == "severe":
                # 严重预警 - 紧急音
                for _ in range(2):  # 减少次数
                    winsound.Beep(1200, 200)
                    time.sleep(0.1)
            elif alert_type == "urgent_fatigue":
                # 急促疲劳报警 - 持续3秒的连续报警声
                for _ in range(6):
                    winsound.Beep(1500, 250)
                    time.sleep(0.25)
            # 已取消进度条过半报警功能
            self.alert_playing = True
        except ImportError:
            # 如果winsound不可用，使用print模拟
            print(f"[ALERT] {alert_type.upper()} alert triggered!")
    
    def reset_fatigue_tracking(self):
        """重置疲劳持续跟踪状态（当疲劳状态解除时调用）"""
        self.fatigue_consecutive = False
        self.fatigue_start_time = 0
        self.fatigue_5s_alerted = False
    
    def reset_half_progress_alert(self):
        """重置进度条一半报警状态"""
        self.half_progress_alerted = False

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setupUi(self)
        
        # 初始化变量
        self.counter = 0                 # 眨眼帧计数器
        self.total_blinks = 0            # 眨眼总数
        self.mcounter = 0                # 打哈欠帧计数器
        self.total_yawns = 0             # 打哈欠总数
        self.action_counter = 0          # 分心行为计数器（保留兼容性）
        self.roll = 0                    # 整个循环内的帧计数
        self.roll_eye = 0                # 循环内闭眼帧数
        self.roll_mouth = 0              # 循环内打哈欠数
        self.current_fatigue_level = "清醒"  # 当前疲劳等级
        self.current_behaviors = []      # 当前检测到的行为
        
        # 分心行为状态跟踪 - 修复的状态管理
        self.phone_last_detected = 0      # 手机最后检测到的绝对帧数
        self.smoke_last_detected = 0      # 抽烟最后检测到的绝对帧数
        self.drink_last_detected = 0      # 喝水最后检测到的绝对帧数
        self.distraction_timeout = 10     # 分心行为超时帧数（约0.3秒，假设30fps）
        self.total_frames = 0             # 总帧数计数器（不会重置）
        
        # 点头检测相关
        self.nod_counter = 0              # 连续点头帧计数器
        self.total_nods = 0               # 点头总次数
        self.nod_fatigue_triggered = False  # 是否已因点头触发疲劳
        self.nod_fatigue_trigger_time = 0   # 点头触发疲劳的时间
        self.nod_fatigue_cooldown = 2       # 点头判疲劳冷却时间（秒）
        self.nod_window = []              # 8帧滑动窗口，记录每帧是否点头
        self.nod_window_size = 30         # 滑动窗口大小
        self.nod_threshold = 2            # 窗口内点头次数阈值（30帧内2次点头判疲劳）
        
        # 初始化组件
        self.data_recorder = DataRecorder()
        self.audio_alert = AudioAlert()
        self.detection_thread = DetectionThread()
        self.detection_thread.frame_processed.connect(self.update_ui)
        
        # 添加菜单项
        self.actionExportCSV = QtWidgets.QAction("导出CSV", self)
        self.actionExportJSON = QtWidgets.QAction("导出JSON", self)
        self.actionStatistics = QtWidgets.QAction("查看统计", self)
        self.actionExportData = QtWidgets.QAction("导出数据...", self)
        
        # 添加图表分析菜单项
        self.actionGenerateCharts = QtWidgets.QAction("生成图表分析", self)
        self.actionExportAllAnalysis = QtWidgets.QAction("导出完整分析报告", self)
        
        # 添加到文件菜单
        self.fileMenu.addSeparator()
        self.fileMenu.addAction(self.actionExportCSV)
        self.fileMenu.addAction(self.actionExportJSON)
        self.fileMenu.addAction(self.actionExportData)
        self.fileMenu.addAction(self.actionStatistics)
        
        # 添加图表分析子菜单
        self.chartMenu = self.fileMenu.addMenu("📊 图表分析")
        self.chartMenu.addAction(self.actionGenerateCharts)
        self.chartMenu.addAction(self.actionExportAllAnalysis)
        
        # 连接信号和槽
        self.cameraButton.clicked.connect(self.toggle_camera)
        self.clearLogButton.clicked.connect(self.clear_log)
        self.actionOpenCamera.triggered.connect(self.toggle_camera)
        self.actionExportCSV.triggered.connect(self.export_csv)
        self.actionExportJSON.triggered.connect(self.export_json)
        self.actionExportData.triggered.connect(self.export_data_dialog)
        self.actionStatistics.triggered.connect(self.show_statistics)
        self.actionGenerateCharts.triggered.connect(self.generate_charts)
        self.actionExportAllAnalysis.triggered.connect(self.export_all_analysis)
        self.actionExit.triggered.connect(self.close)
        self.actionFullScreen.triggered.connect(self.toggle_fullscreen)
        self.actionAbout.triggered.connect(self.show_about)
        
        # 应用样式
        self.apply_enhanced_styles()
        
    def apply_enhanced_styles(self):
        """应用增强样式"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0f172a;
                color: #e2e8f0;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #334155;
                border-radius: 10px;
                margin-top: 15px;
                padding-top: 20px;
                background-color: #1e293b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                color: #60a5fa;
                font-size: 16px;
                background-color: #0f172a;
                border-radius: 8px;
                padding: 5px 15px;
            }
            QPushButton {
                background-color: #3b82f6;
                border: none;
                border-radius: 8px;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
                min-height: 35px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
        """)
        
        # 设置窗口标题
        self.setWindowTitle("👁️ EyeDrive - 让AI读懂你的驾驶状态")
            
    def toggle_camera(self):
        """切换摄像头状态"""
        if self.detection_thread.running:
            self.stop_camera()
        else:
            self.start_camera()
            
    def start_camera(self):
        """启动摄像头"""
        if self.detection_thread.start_camera():
            self.detection_thread.start()
            self.cameraButton.setText("📷 关闭摄像头")
            self.cameraButton.setStyleSheet("background-color: #ef4444;")
            self.videoLabel.setText("正在启动摄像头...")
            self.printf("🚀 摄像头已启动")
            self.printf("📊 开始执行疲劳检测...")
            self.printf(f"📅 会话ID: {self.data_recorder.session_id}")
        else:
            QMessageBox.warning(self, "错误", "无法打开摄像头")
            
    def stop_camera(self):
        """停止摄像头"""
        self.detection_thread.stop()
        self.cameraButton.setText("📷 打开摄像头")
        self.cameraButton.setStyleSheet("background-color: #10b981;")
        self.videoLabel.setText("请打开摄像头开始检测")
        self.printf("🛑 摄像头已关闭")
        self.printf("💾 数据已保存到内存")
        
    def update_ui(self, frame, eye, mouth, labels, fps, nod=False):
        """更新UI显示"""
        # 更新总帧数（不会重置）
        self.total_frames += 1
        
        # 更新FPS
        self.fpsLabel.setText(f"🎮 FPS: {fps:.2f}")
        
        # 更新眼睛和嘴巴开合度
        self.eyeAspectLabel.setText(f"👁️ 眼睛开合: {eye:.3f}")
        self.mouthAspectLabel.setText(f"👄 嘴巴开合: {mouth:.3f}")
        
        # 点头检测 - 30帧滑动窗口内2次点头直接判疲劳
        # 维护滑动窗口
        self.nod_window.append(nod)
        if len(self.nod_window) > self.nod_window_size:
            self.nod_window.pop(0)
        
        # 统计点头总次数
        if nod:
            self.total_nods += 1
            self.yawnLabel.setText(f"😮 哈欠: {self.total_yawns} | 🙇 点头: {self.total_nods}")
        
        # 点头判疲劳冷却检查：触发后2秒内不再重复触发
        if self.nod_fatigue_triggered:
            if time.time() - self.nod_fatigue_trigger_time >= self.nod_fatigue_cooldown:
                self.nod_fatigue_triggered = False
                self.nod_window = []  # 清空滑动窗口，重新计数
        
        # 检查窗口内点头次数是否达到阈值
        window_nod_count = sum(self.nod_window)
        if window_nod_count >= self.nod_threshold and not self.nod_fatigue_triggered:
            self.nod_fatigue_triggered = True
            self.nod_fatigue_trigger_time = time.time()
            self.current_fatigue_level = "疲劳"
            self.fatigueValueLabel.setText("😴 疲劳（打瞌睡）")
            self.fatigueValueLabel.setStyleSheet("color: #ef4444; font-weight: bold;")
            self.fatigueProgressBar.setValue(100)
            self.printf(f"🚨 连续30帧内检测到{window_nod_count}次点头打瞌睡（阈值2次），直接判定为疲劳！")
            # 触发3秒急促报警
            Thread(target=self.audio_alert.play_alert, args=("urgent_fatigue",)).start()
            # 开始疲劳持续计时
            if not self.audio_alert.fatigue_consecutive:
                self.audio_alert.fatigue_consecutive = True
                self.audio_alert.fatigue_start_time = time.time()
                self.audio_alert.fatigue_5s_alerted = False
        
        # 分心行为检测 - 最终修复的状态管理
        distraction_detected = False
        current_behaviors = []
        
        # 更新行为检测状态
        for raw_label in labels:
            label = normalize_detection_label(raw_label)
            if label == "phone":
                distraction_detected = True
                current_behaviors.append(label)
                self.phoneLabel.setText("<font color=red>📱 手机: 检测到</font>")
                self.phoneIndicator.setStyleSheet("background-color: #22c55e; border: 3px solid #22c55e;")
                # 记录检测时间 - 使用总帧数，避免roll重置问题
                self.phone_last_detected = self.total_frames
            elif label == "smoke":
                distraction_detected = True
                current_behaviors.append(label)
                self.smokeLabel.setText("<font color=red>🚬 抽烟: 检测到</font>")
                self.smokeIndicator.setStyleSheet("background-color: #22c55e; border: 3px solid #22c55e;")
                self.smoke_last_detected = self.total_frames
            elif label == "drink":
                distraction_detected = True
                current_behaviors.append(label)
                self.drinkLabel.setText("<font color=red>🥤 喝水: 检测到</font>")
                self.drinkIndicator.setStyleSheet("background-color: #22c55e; border: 3px solid #22c55e;")
                self.drink_last_detected = self.total_frames
        
        # 最终修复的状态重置逻辑
        # 每个行为独立管理，如果超过10帧未检测到，则重置该行为状态
        current_frame = self.total_frames
        
        # 检查手机状态
        if current_frame - self.phone_last_detected > self.distraction_timeout:
            self.phoneLabel.setText("📱 手机: 未检测")
            self.phoneIndicator.setStyleSheet("background-color: #ef4444; border: 3px solid #ef4444;")
        
        # 检查抽烟状态
        if current_frame - self.smoke_last_detected > self.distraction_timeout:
            self.smokeLabel.setText("🚬 抽烟: 未检测")
            self.smokeIndicator.setStyleSheet("background-color: #ef4444; border: 3px solid #ef4444;")
        
        # 检查喝水状态
        if current_frame - self.drink_last_detected > self.distraction_timeout:
            self.drinkLabel.setText("🥤 喝水: 未检测")
            self.drinkIndicator.setStyleSheet("background-color: #ef4444; border: 3px solid #ef4444;")
        
        # 更新整体分心状态 - 最终修复：使用总帧数计算
        phone_active = (current_frame - self.phone_last_detected <= self.distraction_timeout)
        smoke_active = (current_frame - self.smoke_last_detected <= self.distraction_timeout)
        drink_active = (current_frame - self.drink_last_detected <= self.distraction_timeout)
        
        any_distraction = phone_active or smoke_active or drink_active
        
        if any_distraction:
            self.behaviorStatusLabel.setText("⚠️ 分心状态: 警告")
            self.behaviorStatusLabel.setStyleSheet("color: #ef4444; font-weight: bold;")
            # 只在首次检测或重新检测时触发预警
            if distraction_detected:
                self.audio_alert.play_alert("distraction")
        else:
            self.behaviorStatusLabel.setText("✅ 分心状态: 正常")
            self.behaviorStatusLabel.setStyleSheet("color: #22c55e; font-weight: bold;")
        
        # 疲劳检测 - 眨眼判断
        if eye < EYE_AR_THRESH:
            self.counter += 1
            self.roll_eye += 1
        else:
            if self.counter >= EYE_AR_CONSEC_FRAMES:
                self.total_blinks += 1
                self.blinkLabel.setText(f"👁️ 眨眼: {self.total_blinks}")
                self.counter = 0
                
        # 疲劳检测 - 哈欠判断
        if mouth > MAR_THRESH:
            self.mcounter += 1
            self.roll_mouth += 1
        else:
            if self.mcounter >= MOUTH_AR_CONSEC_FRAMES:
                self.total_yawns += 1
                self.yawnLabel.setText(f"😮 哈欠: {self.total_yawns}")
                self.mcounter = 0
                
        # 疲劳模型计算
        self.roll += 1
        fatigue_detected = False
        
        if self.roll == 75:
            perclos = (self.roll_eye / self.roll) * 0.9 + (self.roll_mouth / self.roll) * 0.2
            self.perclosLabel.setText(f"📊 Perclos: {perclos:.3f}")
            
            # 更新疲劳进度条
            fatigue_percentage = min(int(perclos * 100 / 0.38), 100)
            self.fatigueProgressBar.setValue(fatigue_percentage)
            
            # 判断疲劳状态（恢复原来的阈值：Perclos > 0.38报警）
            if perclos > 0.38:
                self.current_fatigue_level = "疲劳"
                self.fatigueValueLabel.setText("😴 疲劳")
                self.fatigueValueLabel.setStyleSheet("color: #ef4444; font-weight: bold;")
                self.printf(f"📈 过去75帧中，Perclos得分为{perclos:.3f}")
                self.printf("⚠️ 当前处于疲劳状态")
                fatigue_detected = True
                
                # 触发5秒急促报警
                Thread(target=self.audio_alert.play_alert, args=("urgent_fatigue",)).start()
                self.printf("🚨 触发5秒急促疲劳报警！")
                
                # 疲劳持续计时 - 首次进入疲劳状态时记录开始时间
                if not self.audio_alert.fatigue_consecutive:
                    self.audio_alert.fatigue_consecutive = True
                    self.audio_alert.fatigue_start_time = time.time()
                    self.audio_alert.fatigue_5s_alerted = False
                    self.printf("⏱️ 开始疲劳持续计时...")
            else:
                self.current_fatigue_level = "清醒"
                self.fatigueValueLabel.setText("😊 清醒")
                self.fatigueValueLabel.setStyleSheet("color: #22c55e; font-weight: bold;")
                self.printf(f"📈 过去75帧中，Perclos得分为{perclos:.3f}")
                self.printf("✅ 当前处于清醒状态")
                # 疲劳状态解除，重置持续计时
                if self.audio_alert.fatigue_consecutive:
                    self.audio_alert.reset_fatigue_tracking()
                    self.printf("🔄 疲劳状态解除，重置持续计时")
            
            # 已取消进度条过半报警功能
                
            # 重置计数器
            self.roll = 0
            self.roll_eye = 0
            self.roll_mouth = 0
            self.printf("🔄 重新开始执行疲劳检测...")
            
        # 记录数据（每30帧记录一次）
        if self.roll % 30 == 0:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 确定分心状态和详情
            distraction_status = "警告" if any_distraction else "正常"
            
            # 构建分心行为详情
            distraction_details = []
            if phone_active:
                distraction_details.append("手机")
            if smoke_active:
                distraction_details.append("抽烟")
            if drink_active:
                distraction_details.append("喝水")
            
            # 如果没有分心行为，显示"无"
            distraction_details_str = "、".join(distraction_details) if distraction_details else "无"
            
            self.data_recorder.add_record(
                timestamp=timestamp,
                fatigue_level=self.current_fatigue_level,
                behaviors=current_behaviors,
                eye_aspect=eye,
                mouth_aspect=mouth,
                blink_count=self.total_blinks,
                yawn_count=self.total_yawns,
                nod_count=self.total_nods,
                distraction_status=distraction_status,
                distraction_details=distraction_details_str
            )
        
        # 显示视频帧
        show = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        show_image = QImage(show.data, show.shape[1], show.shape[0], QImage.Format_RGB888)
        self.videoLabel.setPixmap(QPixmap.fromImage(show_image).scaled(
            self.videoLabel.size(), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        
    def export_csv(self):
        """导出CSV文件"""
        try:
            filename = self.data_recorder.export_csv()
            self.printf(f"💾 CSV文件已导出: {filename}")
            QMessageBox.information(self, "导出成功", f"CSV文件已导出到:\n{filename}")
        except Exception as e:
            self.printf(f"❌ CSV导出失败: {str(e)}")
            QMessageBox.warning(self, "导出失败", f"CSV导出失败:\n{str(e)}")
            
    def export_json(self):
        """导出JSON文件"""
        try:
            filename = self.data_recorder.export_json()
            self.printf(f"💾 JSON文件已导出: {filename}")
            QMessageBox.information(self, "导出成功", f"JSON文件已导出到:\n{filename}")
        except Exception as e:
            self.printf(f"❌ JSON导出失败: {str(e)}")
            QMessageBox.warning(self, "导出失败", f"JSON导出失败:\n{str(e)}")
            
    def export_data_dialog(self):
        """导出数据对话框"""
        options = QFileDialog.Options()
        filename, _ = QFileDialog.getSaveFileName(
            self, "导出数据", "driving_report", "CSV文件 (*.csv);;JSON文件 (*.json)", options=options)
        
        if filename:
            if filename.endswith('.csv'):
                try:
                    self.data_recorder.export_csv(filename)
                    self.printf(f"💾 CSV文件已导出: {filename}")
                    QMessageBox.information(self, "导出成功", f"CSV文件已导出到:\n{filename}")
                except Exception as e:
                    self.printf(f"❌ CSV导出失败: {str(e)}")
                    QMessageBox.warning(self, "导出失败", f"CSV导出失败:\n{str(e)}")
            elif filename.endswith('.json'):
                try:
                    self.data_recorder.export_json(filename)
                    self.printf(f"💾 JSON文件已导出: {filename}")
                    QMessageBox.information(self, "导出成功", f"JSON文件已导出到:\n{filename}")
                except Exception as e:
                    self.printf(f"❌ JSON导出失败: {str(e)}")
                    QMessageBox.warning(self, "导出失败", f"JSON导出失败:\n{str(e)}")
                    
    def show_statistics(self):
        """显示统计信息"""
        stats = self.data_recorder.get_statistics()
        
        if not stats:
            QMessageBox.information(self, "统计信息", "暂无数据记录")
            return
            
        stats_text = f"""
📊 驾驶行为统计报告

📅 会话ID: {self.data_recorder.session_id}
⏰ 开始时间: {self.data_recorder.session_start.strftime('%Y-%m-%d %H:%M:%S')}
📈 总记录数: {stats['total_records']}

📋 疲劳分析:
• 疲劳比例: {stats['fatigue_percentage']:.1f}%
• 平均眼睛开合度: {stats['avg_eye_aspect']:.3f}
• 平均嘴巴开合度: {stats['avg_mouth_aspect']:.3f}

⚠️ 分心行为:
• 分心比例: {stats['distracted_percentage']:.1f}%
• 总眨眼次数: {stats['total_blinks']}
• 总哈欠次数: {stats['total_yawns']}
• 总点头次数: {stats['total_nods']}

💡 建议:
{self.get_suggestions(stats)}
        """
        
        QMessageBox.information(self, "统计信息", stats_text)
        self.printf("📊 已显示统计信息")
        
    def get_suggestions(self, stats):
        """根据统计数据生成建议"""
        suggestions = []
        
        if stats['fatigue_percentage'] > 30:
            suggestions.append("• 疲劳比例较高，建议增加休息时间")
        elif stats['fatigue_percentage'] > 15:
            suggestions.append("• 疲劳比例适中，注意适时休息")
        else:
            suggestions.append("• 疲劳控制良好，继续保持")
            
        if stats['distracted_percentage'] > 20:
            suggestions.append("• 分心行为较多，请专注驾驶")
        elif stats['distracted_percentage'] > 10:
            suggestions.append("• 分心行为需注意改进")
        else:
            suggestions.append("• 驾驶专注度良好")
            
        if stats['total_blinks'] > 50:
            suggestions.append("• 眨眼频繁，注意眼睛疲劳")
            
        if stats['total_yawns'] > 10:
            suggestions.append("• 哈欠次数较多，可能需要休息")
            
        if stats['total_nods'] > 5:
            suggestions.append("• 点头打瞌睡次数较多，建议立即停车休息")
        elif stats['total_nods'] > 2:
            suggestions.append("• 检测到点头打瞌睡行为，请注意保持清醒")
            
        return "\n".join(suggestions)
        
    def clear_log(self):
        """清空日志"""
        self.logTextBrowser.clear()
        self.printf("🗑️ 日志已清空")
        
    def printf(self, message):
        """在日志区域显示消息"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.logTextBrowser.append(f"[{timestamp}] {message}")
        cursor = self.logTextBrowser.textCursor()
        self.logTextBrowser.moveCursor(cursor.End)
        
    def toggle_fullscreen(self):
        """切换全屏模式"""
        if self.isFullScreen():
            self.showNormal()
            self.actionFullScreen.setChecked(False)
        else:
            self.showFullScreen()
            self.actionFullScreen.setChecked(True)
            
    def generate_charts(self):
        """生成图表分析"""
        if not CHART_ANALYZER_AVAILABLE:
            QMessageBox.warning(self, "功能不可用", 
                "图表分析器不可用，请确保已安装以下依赖：\n"
                "pip install pandas matplotlib\n\n"
                "然后重新启动程序。")
            return
            
        if not self.data_recorder.records:
            QMessageBox.information(self, "无数据", "暂无数据记录，无法生成图表")
            return
            
        try:
            # 首先导出CSV文件
            csv_file = self.data_recorder.export_csv()
            self.printf(f"📊 正在生成图表分析，数据文件: {csv_file}")
            
            # 创建图表分析器
            analyzer = ChartAnalyzer(csv_file)
            
            # 询问用户保存位置
            options = QFileDialog.Options()
            save_dir = QFileDialog.getExistingDirectory(
                self, "选择图表保存目录", 
                f"charts_{self.data_recorder.session_id}",
                options=options)
            
            if not save_dir:
                self.printf("❌ 用户取消了图表生成")
                return
                
            # 生成图表
            self.printf("📈 正在生成分心行为时间线图表...")
            timeline_file = os.path.join(save_dir, "distraction_timeline.png")
            analyzer.analyze_distraction_timeline(timeline_file)
            
            self.printf("📊 正在生成行为模式分析图表...")
            patterns_file = os.path.join(save_dir, "behavior_patterns.png")
            analyzer.analyze_behavior_patterns(patterns_file)
            
            self.printf("📄 正在生成总结报告...")
            report_file = os.path.join(save_dir, "summary_report.txt")
            analyzer.generate_summary_report(report_file)
            
            # 显示成功消息
            success_msg = f"""
✅ 图表分析生成完成！

📁 保存目录: {save_dir}
📈 生成的文件:
  • {os.path.basename(timeline_file)} - 分心行为时间线图
  • {os.path.basename(patterns_file)} - 行为模式分析图
  • {os.path.basename(report_file)} - 详细分析报告

📊 图表已保存为PNG格式，可直接查看或打印。
"""
            
            QMessageBox.information(self, "图表生成成功", success_msg)
            self.printf("✅ 图表分析已成功生成并保存")
            
            # 清理临时CSV文件
            if os.path.exists(csv_file):
                os.remove(csv_file)
                self.printf(f"🗑️ 已清理临时文件: {csv_file}")
                
        except Exception as e:
            error_msg = f"生成图表时发生错误:\n{str(e)}"
            self.printf(f"❌ {error_msg}")
            QMessageBox.critical(self, "图表生成失败", error_msg)
            
    def export_all_analysis(self):
        """导出完整分析报告"""
        if not CHART_ANALYZER_AVAILABLE:
            QMessageBox.warning(self, "功能不可用", 
                "图表分析器不可用，请确保已安装以下依赖：\n"
                "pip install pandas matplotlib\n\n"
                "然后重新启动程序。")
            return
            
        if not self.data_recorder.records:
            QMessageBox.information(self, "无数据", "暂无数据记录，无法生成分析报告")
            return
            
        try:
            # 首先导出CSV文件
            csv_file = self.data_recorder.export_csv()
            self.printf(f"📊 正在生成完整分析报告，数据文件: {csv_file}")
            
            # 创建图表分析器
            analyzer = ChartAnalyzer(csv_file)
            
            # 询问用户保存位置
            options = QFileDialog.Options()
            save_dir = QFileDialog.getExistingDirectory(
                self, "选择分析报告保存目录", 
                f"analysis_{self.data_recorder.session_id}",
                options=options)
            
            if not save_dir:
                self.printf("❌ 用户取消了分析报告生成")
                return
                
            # 导出所有分析结果
            self.printf("📁 正在导出所有分析结果...")
            output_dir = analyzer.export_all_analysis(save_dir)
            
            # 显示成功消息
            success_msg = f"""
✅ 完整分析报告生成完成！

📁 保存目录: {output_dir}
📈 生成的内容:
  • distraction_timeline.png - 分心行为时间线图
  • behavior_patterns.png - 行为模式分析图
  • summary_report.txt - 详细分析报告

📊 所有分析结果已打包保存，可直接查看或分享。
"""
            
            QMessageBox.information(self, "分析报告生成成功", success_msg)
            self.printf("✅ 完整分析报告已成功生成并保存")
            
            # 清理临时CSV文件
            if os.path.exists(csv_file):
                os.remove(csv_file)
                self.printf(f"🗑️ 已清理临时文件: {csv_file}")
                
        except Exception as e:
            error_msg = f"生成分析报告时发生错误:\n{str(e)}"
            self.printf(f"❌ {error_msg}")
            QMessageBox.critical(self, "分析报告生成失败", error_msg)
            
    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于", 
            "👁️ EyeDrive - 让AI读懂你的驾驶状态 v1.1\n\n"
            "✨ 功能特色：\n"
            "• 疲劳检测（眨眼、打哈欠）\n"
            "• 分心行为检测（手机、抽烟、喝水）\n"
            "• 实时视频监控\n"
            "• 声音预警系统\n"
            "• 数据记录与导出\n"
            "• 图表分析与可视化\n\n"
            "🛠️ 技术栈：\n"
            "• 基于YOLOv5和Dlib实现\n"
            "• PySide2现代化界面\n"
            "• 多线程处理架构\n"
            "• CSV/JSON数据导出\n"
            "• Matplotlib图表生成")
        
    def closeEvent(self, event):
        """窗口关闭事件"""
        if self.detection_thread.running:
            self.detection_thread.stop()
            
        # 询问是否导出数据
        if self.data_recorder.records:
            reply = QMessageBox.question(
                self, '导出数据',
                '检测到未导出的数据，是否在关闭前导出？\n\n'
                '建议：\n'
                '• 导出CSV/JSON数据\n'
                '• 生成图表分析报告',
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                QMessageBox.Yes)
                
            if reply == QMessageBox.Yes:
                self.export_data_dialog()
            elif reply == QMessageBox.Cancel:
                event.ignore()
                return
                
        event.accept()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
                
