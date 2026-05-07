"""关于页面"""
from PySide2.QtWidgets import QLabel
from PySide2.QtCore import Qt
from .base_page import BasePage


class AboutPage(BasePage):
    page_title = "关于"

    def __init__(self, user=None, parent=None):
        super().__init__(user, parent)

        title = QLabel("ℹ️ 关于 EyeDrive")
        title.setStyleSheet("font-size: 22px; font-weight: bold; color: #1f2937;")
        self._main_layout.addWidget(title)

        info = QLabel(
            "<div style='line-height: 28px; color: #374151;'>"
            "<h3 style='color: #1a73e8; margin-bottom: 8px;'>EyeDrive 驾驶员安全检测系统</h3>"
            "<p><b>版本：</b>v2.0.0 (开发中)</p>"
            "<p><b>核心技术栈：</b>"
            "<br>• PySide2 - 桌面 GUI 框架"
            "<br>• YOLOv5 - 目标检测（手机/喝水/吸烟）"
            "<br>• dlib - 人脸关键点检测"
            "<br>• MySQL 8.0 - 数据存储"
            "<br>• OpenCV - 视频处理</p>"
            "<p><b>检测能力：</b>"
            "<br>• 疲劳行为：眨眼频率 / 打哈欠 / 点头打瞌睡"
            "<br>• 分心行为：使用手机 / 喝水 / 吸烟</p>"
            "</div>"
        )
        info.setTextFormat(Qt.RichText)
        info.setWordWrap(True)
        info.setStyleSheet(
            "background: white; border-radius: 8px; "
            "border: 1px solid #e5e7eb; padding: 24px;"
        )
        self._main_layout.addWidget(info)
        self._main_layout.addStretch()
