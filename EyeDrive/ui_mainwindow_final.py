# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'mainwindow_final.ui'
##
## Created by: Qt User Interface Compiler version 5.15.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2.QtWidgets import *


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1400, 800)
        MainWindow.setStyleSheet(u"QMainWindow {\n"
"    background-color: #0a0e27;\n"
"    color: #ffffff;\n"
"    font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;\n"
"}\n"
"QGroupBox {\n"
"    font-weight: bold;\n"
"    border: 2px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 16px;\n"
"    margin-top: 15px;\n"
"    padding-top: 15px;\n"
"    background-color: rgba(15, 18, 53, 0.7);\n"
"    backdrop-filter: blur(10px);\n"
"}\n"
"QGroupBox::title {\n"
"    subcontrol-origin: margin;\n"
"    left: 15px;\n"
"    padding: 0 10px 0 10px;\n"
"    color: #00d4ff;\n"
"    font-size: 14px;\n"
"    font-weight: bold;\n"
"    text-shadow: 0 0 10px rgba(0, 212, 255, 0.5);\n"
"}\n"
"QLabel {\n"
"    color: #ffffff;\n"
"    font-size: 13px;\n"
"}\n"
"QTextBrowser {\n"
"    background-color: #000000;\n"
"    color: #00ff88;\n"
"    border: 1px solid rgba(0, 212, 255, 0.2);\n"
"    border-radius: 8px;\n"
"    font-family: 'Consolas', 'Monaco', 'Courier New', monospace;\n"
"    font-size: 12px;\n"
"    padding: 8px;\n"
"}\n"
"QProgressBar {\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 8px;\n"
"    text-align: center;\n"
"    background-color: rgba(0, 0, 0, 0.5);\n"
"    height: 20px;\n"
"}\n"
"QProgressBar::chunk {\n"
"    border-radius: 8px;\n"
"    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,\n"
"        stop:0 #00d4ff, stop:1 #00ff88);\n"
"}\n"
"QPushButton {\n"
"    border: none;\n"
"    border-radius: 25px;\n"
"    color: white;\n"
"    padding: 8px 20px;\n"
"    font-weight: bold;\n"
"    font-size: 13px;\n"
"    transition: all 0.3s ease;\n"
"}\n"
"QPushButton:hover {\n"
"    transform: translateY(-2px);\n"
"    box-shadow: 0 5px 15px rgba(0, 212, 255, 0.4);\n"
"}\n"
"QPushButton:pressed {\n"
"    transform: translateY(0);\n"
"}\n"
"QMenuBar {\n"
"    background-color: rgba(10, 14, 39, 0.9);\n"
"    color: #ffffff;\n"
"    border-bottom: 1px solid rgba(0, 212, 255, 0.2);\n"
"}\n"
"QMenuBar::item {\n"
"    padding: 5px 15px;\n"
"    border-radius: 4px;\n"
"}\n"
"QMenuBar::item:selected {\n"
"    background-color: rgba(0, 212, 255, 0.2);\n"
"}\n"
"QMenu {\n"
"    background-color: rgba(15, 18, 53, 0.95);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 8px;\n"
"    padding: 5px;\n"
"}\n"
"QMenu::item {\n"
"    padding: 8px 25px 8px 20px;\n"
"    border-radius: 4px;\n"
"}\n"
"QMenu::item:selected {\n"
"    background-color: rgba(0, 212, 255, 0.2);\n"
"}\n"
"QMenu::separator {\n"
"    height: 1px;\n"
"    background-color: rgba(0, 212, 255, 0.2);\n"
"    margin: 5px 10px;\n"
"}")
        self.actionOpenCamera = QAction(MainWindow)
        self.actionOpenCamera.setObjectName(u"actionOpenCamera")
        self.actionExit = QAction(MainWindow)
        self.actionExit.setObjectName(u"actionExit")
        self.actionFullScreen = QAction(MainWindow)
        self.actionFullScreen.setObjectName(u"actionFullScreen")
        self.actionFullScreen.setCheckable(True)
        self.actionAbout = QAction(MainWindow)
        self.actionAbout.setObjectName(u"actionAbout")
        self.actionExportCSV = QAction(MainWindow)
        self.actionExportCSV.setObjectName(u"actionExportCSV")
        self.actionExportJSON = QAction(MainWindow)
        self.actionExportJSON.setObjectName(u"actionExportJSON")
        self.actionChartAnalysis = QAction(MainWindow)
        self.actionChartAnalysis.setObjectName(u"actionChartAnalysis")
        self.actionStatReport = QAction(MainWindow)
        self.actionStatReport.setObjectName(u"actionStatReport")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.horizontalLayout = QHBoxLayout(self.centralwidget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.videoGroupBox = QGroupBox(self.centralwidget)
        self.videoGroupBox.setObjectName(u"videoGroupBox")
        self.verticalLayout_3 = QVBoxLayout(self.videoGroupBox)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.videoLabel = QLabel(self.videoGroupBox)
        self.videoLabel.setObjectName(u"videoLabel")
        self.videoLabel.setMinimumSize(QSize(850, 550))
        self.videoLabel.setMaximumSize(QSize(850, 550))
        self.videoLabel.setStyleSheet(u"QLabel {\n"
"    background-color: #000000;\n"
"    border: 3px solid #00d4ff;\n"
"    border-radius: 16px;\n"
"    font-size: 18px;\n"
"    color: #888;\n"
"    box-shadow: 0 0 20px rgba(0, 212, 255, 0.5);\n"
"}")
        self.videoLabel.setAlignment(Qt.AlignCenter)

        self.verticalLayout_3.addWidget(self.videoLabel)

        self.horizontalLayout_6 = QHBoxLayout()
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.fpsLabel = QLabel(self.videoGroupBox)
        self.fpsLabel.setObjectName(u"fpsLabel")
        self.fpsLabel.setStyleSheet(u"QLabel {\n"
"    color: #00d4ff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 5px 15px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"}")

        self.horizontalLayout_6.addWidget(self.fpsLabel)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)

        self.horizontalLayout_6.addItem(self.horizontalSpacer)

        self.cameraButton = QPushButton(self.videoGroupBox)
        self.cameraButton.setObjectName(u"cameraButton")
        self.cameraButton.setStyleSheet(u"QPushButton {\n"
"    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,\n"
"        stop:0 #00ff88, stop:1 #00d4ff);\n"
"    border: none;\n"
"    border-radius: 25px;\n"
"    color: white;\n"
"    padding: 10px 30px;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    min-width: 120px;\n"
"    transition: all 0.3s ease;\n"
"}\n"
"QPushButton:hover {\n"
"    transform: translateY(-2px);\n"
"    box-shadow: 0 5px 20px rgba(0, 212, 255, 0.6);\n"
"}\n"
"QPushButton:pressed {\n"
"    transform: translateY(0);\n"
"    box-shadow: 0 2px 10px rgba(0, 212, 255, 0.4);\n"
"}")

        self.horizontalLayout_6.addWidget(self.cameraButton)


        self.verticalLayout_3.addLayout(self.horizontalLayout_6)


        self.horizontalLayout.addWidget(self.videoGroupBox)

        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.fatigueGroupBox = QGroupBox(self.centralwidget)
        self.fatigueGroupBox.setObjectName(u"fatigueGroupBox")
        self.verticalLayout_4 = QVBoxLayout(self.fatigueGroupBox)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.horizontalLayout_7 = QHBoxLayout()
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.fatigueStatusLabel = QLabel(self.fatigueGroupBox)
        self.fatigueStatusLabel.setObjectName(u"fatigueStatusLabel")

        self.horizontalLayout_7.addWidget(self.fatigueStatusLabel)

        self.fatigueValueLabel = QLabel(self.fatigueGroupBox)
        self.fatigueValueLabel.setObjectName(u"fatigueValueLabel")
        self.fatigueValueLabel.setStyleSheet(u"QLabel {\n"
"    color: #00ff88;\n"
"    font-weight: bold;\n"
"    font-size: 16px;\n"
"    padding: 5px 15px;\n"
"    background-color: rgba(0, 255, 136, 0.1);\n"
"    border: 1px solid rgba(0, 255, 136, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 80px;\n"
"    text-align: center;\n"
"}")

        self.horizontalLayout_7.addWidget(self.fatigueValueLabel)

        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)

        self.horizontalLayout_7.addItem(self.horizontalSpacer_2)

        self.perclosLabel = QLabel(self.fatigueGroupBox)
        self.perclosLabel.setObjectName(u"perclosLabel")
        self.perclosLabel.setStyleSheet(u"QLabel {\n"
"    color: #00d4ff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 5px 15px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"}")

        self.horizontalLayout_7.addWidget(self.perclosLabel)


        self.verticalLayout_4.addLayout(self.horizontalLayout_7)

        self.fatigueProgressLabel = QLabel(self.fatigueGroupBox)
        self.fatigueProgressLabel.setObjectName(u"fatigueProgressLabel")

        self.verticalLayout_4.addWidget(self.fatigueProgressLabel)

        self.fatigueProgressBar = QProgressBar(self.fatigueGroupBox)
        self.fatigueProgressBar.setObjectName(u"fatigueProgressBar")
        self.fatigueProgressBar.setValue(0)

        self.verticalLayout_4.addWidget(self.fatigueProgressBar)

        self.horizontalLayout_8 = QHBoxLayout()
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.blinkLabel = QLabel(self.fatigueGroupBox)
        self.blinkLabel.setObjectName(u"blinkLabel")
        self.blinkLabel.setStyleSheet(u"QLabel {\n"
"    color: #ffffff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 10px 20px;\n"
"    background-color: rgba(0, 212, 255, 0.15);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 150px;\n"
"    text-align: center;\n"
"}")

        self.horizontalLayout_8.addWidget(self.blinkLabel)

        self.yawnLabel = QLabel(self.fatigueGroupBox)
        self.yawnLabel.setObjectName(u"yawnLabel")
        self.yawnLabel.setStyleSheet(u"QLabel {\n"
"    color: #ffffff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 10px 20px;\n"
"    background-color: rgba(0, 212, 255, 0.15);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 150px;\n"
"    text-align: center;\n"
"}")

        self.horizontalLayout_8.addWidget(self.yawnLabel)


        self.verticalLayout_4.addLayout(self.horizontalLayout_8)

        self.horizontalLayout_9 = QHBoxLayout()
        self.horizontalLayout_9.setObjectName(u"horizontalLayout_9")
        self.eyeAspectLabel = QLabel(self.fatigueGroupBox)
        self.eyeAspectLabel.setObjectName(u"eyeAspectLabel")
        self.eyeAspectLabel.setStyleSheet(u"QLabel {\n"
"    color: #ffffff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 10px 20px;\n"
"    background-color: rgba(0, 212, 255, 0.15);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 150px;\n"
"    text-align: center;\n"
"}")

        self.horizontalLayout_9.addWidget(self.eyeAspectLabel)

        self.mouthAspectLabel = QLabel(self.fatigueGroupBox)
        self.mouthAspectLabel.setObjectName(u"mouthAspectLabel")
        self.mouthAspectLabel.setStyleSheet(u"QLabel {\n"
"    color: #ffffff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 10px 20px;\n"
"    background-color: rgba(0, 212, 255, 0.15);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 150px;\n"
"    text-align: center;\n"
"}")

        self.horizontalLayout_9.addWidget(self.mouthAspectLabel)


        self.verticalLayout_4.addLayout(self.horizontalLayout_9)


        self.verticalLayout_2.addWidget(self.fatigueGroupBox)

        self.behaviorGroupBox = QGroupBox(self.centralwidget)
        self.behaviorGroupBox.setObjectName(u"behaviorGroupBox")
        self.verticalLayout_5 = QVBoxLayout(self.behaviorGroupBox)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.horizontalLayout_10 = QHBoxLayout()
        self.horizontalLayout_10.setObjectName(u"horizontalLayout_10")
        self.behaviorStatusLabel = QLabel(self.behaviorGroupBox)
        self.behaviorStatusLabel.setObjectName(u"behaviorStatusLabel")
        self.behaviorStatusLabel.setStyleSheet(u"QLabel {\n"
"    color: #00ff88;\n"
"    font-weight: bold;\n"
"    font-size: 16px;\n"
"    padding: 8px 20px;\n"
"    background-color: rgba(0, 255, 136, 0.1);\n"
"    border: 2px solid rgba(0, 255, 136, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    text-align: center;\n"
"    min-width: 200px;\n"
"}")

        self.horizontalLayout_10.addWidget(self.behaviorStatusLabel)


        self.verticalLayout_5.addLayout(self.horizontalLayout_10)

        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.phoneIconLabel = QLabel(self.behaviorGroupBox)
        self.phoneIconLabel.setObjectName(u"phoneIconLabel")
        self.phoneIconLabel.setAlignment(Qt.AlignCenter)
        self.phoneIconLabel.setStyleSheet(u"QLabel {\n"
"    font-size: 24px;\n"
"    padding: 10px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 60px;\n"
"}")

        self.gridLayout.addWidget(self.phoneIconLabel, 0, 0, 1, 1)

        self.phoneLabel = QLabel(self.behaviorGroupBox)
        self.phoneLabel.setObjectName(u"phoneLabel")
        self.phoneLabel.setStyleSheet(u"QLabel {\n"
"    color: #ffffff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 10px 15px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 120px;\n"
"}")

        self.gridLayout.addWidget(self.phoneLabel, 0, 1, 1, 1)

        self.phoneIndicator = QLabel(self.behaviorGroupBox)
        self.phoneIndicator.setObjectName(u"phoneIndicator")
        self.phoneIndicator.setStyleSheet(u"QLabel {\n"
"    color: #ff4444;\n"
"    font-size: 24px;\n"
"    padding: 10px;\n"
"    background-color: rgba(255, 68, 68, 0.1);\n"
"    border: 2px solid #ff4444;\n"
"    border-radius: 50%;\n"
"    margin: 5px;\n"
"    min-width: 50px;\n"
"    min-height: 50px;\n"
"    text-shadow: 0 0 10px rgba(255, 68, 68, 0.5);\n"
"}")
        self.phoneIndicator.setAlignment(Qt.AlignCenter)

        self.gridLayout.addWidget(self.phoneIndicator, 0, 2, 1, 1)

        self.smokeIconLabel = QLabel(self.behaviorGroupBox)
        self.smokeIconLabel.setObjectName(u"smokeIconLabel")
        self.smokeIconLabel.setAlignment(Qt.AlignCenter)
        self.smokeIconLabel.setStyleSheet(u"QLabel {\n"
"    font-size: 24px;\n"
"    padding: 10px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 60px;\n"
"}")

        self.gridLayout.addWidget(self.smokeIconLabel, 1, 0, 1, 1)

        self.smokeLabel = QLabel(self.behaviorGroupBox)
        self.smokeLabel.setObjectName(u"smokeLabel")
        self.smokeLabel.setStyleSheet(u"QLabel {\n"
"    color: #ffffff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 10px 15px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 120px;\n"
"}")

        self.gridLayout.addWidget(self.smokeLabel, 1, 1, 1, 1)

        self.smokeIndicator = QLabel(self.behaviorGroupBox)
        self.smokeIndicator.setObjectName(u"smokeIndicator")
        self.smokeIndicator.setStyleSheet(u"QLabel {\n"
"    color: #ff4444;\n"
"    font-size: 24px;\n"
"    padding: 10px;\n"
"    background-color: rgba(255, 68, 68, 0.1);\n"
"    border: 2px solid #ff4444;\n"
"    border-radius: 50%;\n"
"    margin: 5px;\n"
"    min-width: 50px;\n"
"    min-height: 50px;\n"
"    text-shadow: 0 0 10px rgba(255, 68, 68, 0.5);\n"
"}")
        self.smokeIndicator.setAlignment(Qt.AlignCenter)

        self.gridLayout.addWidget(self.smokeIndicator, 1, 2, 1, 1)

        self.drinkIconLabel = QLabel(self.behaviorGroupBox)
        self.drinkIconLabel.setObjectName(u"drinkIconLabel")
        self.drinkIconLabel.setAlignment(Qt.AlignCenter)
        self.drinkIconLabel.setStyleSheet(u"QLabel {\n"
"    font-size: 24px;\n"
"    padding: 10px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 60px;\n"
"}")

        self.gridLayout.addWidget(self.drinkIconLabel, 2, 0, 1, 1)

        self.drinkLabel = QLabel(self.behaviorGroupBox)
        self.drinkLabel.setObjectName(u"drinkLabel")
        self.drinkLabel.setStyleSheet(u"QLabel {\n"
"    color: #ffffff;\n"
"    font-weight: bold;\n"
"    font-size: 14px;\n"
"    padding: 10px 15px;\n"
"    background-color: rgba(0, 212, 255, 0.1);\n"
"    border: 1px solid rgba(0, 212, 255, 0.3);\n"
"    border-radius: 12px;\n"
"    margin: 5px;\n"
"    min-width: 120px;\n"
"}")

        self.gridLayout.addWidget(self.drinkLabel, 2, 1, 1, 1)

        self.drinkIndicator = QLabel(self.behaviorGroupBox)
        self.drinkIndicator.setObjectName(u"drinkIndicator")
        self.drinkIndicator.setStyleSheet(u"QLabel {\n"
"    color: #ff4444;\n"
"    font-size: 24px;\n"
"    padding: 10px;\n"
"    background-color: rgba(255, 68, 68, 0.1);\n"
"    border: 2px solid #ff4444;\n"
"    border-radius: 50%;\n"
"    margin: 5px;\n"
"    min-width: 50px;\n"
"    min-height: 50px;\n"
"    text-shadow: 0 0 10px rgba(255, 68, 68, 0.5);\n"
"}")
        self.drinkIndicator.setAlignment(Qt.AlignCenter)

        self.gridLayout.addWidget(self.drinkIndicator, 2, 2, 1, 1)


        self.verticalLayout_5.addLayout(self.gridLayout)


        self.verticalLayout_2.addWidget(self.behaviorGroupBox)

        self.logGroupBox = QGroupBox(self.centralwidget)
        self.logGroupBox.setObjectName(u"logGroupBox")
        self.verticalLayout = QVBoxLayout(self.logGroupBox)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.logTextBrowser = QTextBrowser(self.logGroupBox)
        self.logTextBrowser.setObjectName(u"logTextBrowser")
        self.logTextBrowser.setMaximumSize(QSize(16777215, 200))

        self.verticalLayout.addWidget(self.logTextBrowser)

        self.horizontalLayout_11 = QHBoxLayout()
        self.horizontalLayout_11.setObjectName(u"horizontalLayout_11")
        self.horizontalSpacer_3 = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)

        self.horizontalLayout_11.addItem(self.horizontalSpacer_3)

        self.clearLogButton = QPushButton(self.logGroupBox)
        self.clearLogButton.setObjectName(u"clearLogButton")
        self.clearLogButton.setStyleSheet(u"QPushButton {\n"
"    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,\n"
"        stop:0 #ff4444, stop:1 #ff8888);\n"
"    border: none;\n"
"    border-radius: 12px;\n"
"    color: white;\n"
"    padding: 8px 20px;\n"
"    font-weight: bold;\n"
"    font-size: 13px;\n"
"    min-width: 100px;\n"
"    transition: all 0.3s ease;\n"
"}\n"
"QPushButton:hover {\n"
"    transform: translateY(-2px);\n"
"    box-shadow: 0 5px 15px rgba(255, 68, 68, 0.4);\n"
"}\n"
"QPushButton:pressed {\n"
"    transform: translateY(0);\n"
"    box-shadow: 0 2px 10px rgba(255, 68, 68, 0.2);\n"
"}")

        self.horizontalLayout_11.addWidget(self.clearLogButton)


        self.verticalLayout.addLayout(self.horizontalLayout_11)


        self.verticalLayout_2.addWidget(self.logGroupBox)


        self.horizontalLayout.addLayout(self.verticalLayout_2)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 1400, 30))
        self.fileMenu = QMenu(self.menubar)
        self.fileMenu.setObjectName(u"fileMenu")
        self.viewMenu = QMenu(self.menubar)
        self.viewMenu.setObjectName(u"viewMenu")
        self.analysisMenu = QMenu(self.menubar)
        self.analysisMenu.setObjectName(u"analysisMenu")
        self.helpMenu = QMenu(self.menubar)
        self.helpMenu.setObjectName(u"helpMenu")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.menubar.addAction(self.fileMenu.menuAction())
        self.menubar.addAction(self.viewMenu.menuAction())
        self.menubar.addAction(self.analysisMenu.menuAction())
        self.menubar.addAction(self.helpMenu.menuAction())
        self.fileMenu.addAction(self.actionOpenCamera)
        self.fileMenu.addAction(self.actionExportCSV)
        self.fileMenu.addAction(self.actionExportJSON)
        self.fileMenu.addSeparator()
        self.fileMenu.addAction(self.actionExit)
        self.viewMenu.addAction(self.actionFullScreen)
        self.analysisMenu.addAction(self.actionChartAnalysis)
        self.analysisMenu.addAction(self.actionStatReport)
        self.helpMenu.addAction(self.actionAbout)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"驾驶员行为检测系统", None))
        self.actionOpenCamera.setText(QCoreApplication.translate("MainWindow", u"打开摄像头", None))
        self.actionExit.setText(QCoreApplication.translate("MainWindow", u"退出", None))
        self.actionFullScreen.setText(QCoreApplication.translate("MainWindow", u"全屏显示", None))
        self.actionAbout.setText(QCoreApplication.translate("MainWindow", u"关于", None))
        self.actionExportCSV.setText(QCoreApplication.translate("MainWindow", u"导出CSV数据", None))
        self.actionExportJSON.setText(QCoreApplication.translate("MainWindow", u"导出JSON数据", None))
        self.actionChartAnalysis.setText(QCoreApplication.translate("MainWindow", u"生成图表分析", None))
        self.actionStatReport.setText(QCoreApplication.translate("MainWindow", u"查看统计报告", None))
        self.videoGroupBox.setTitle(QCoreApplication.translate("MainWindow", u"视频监控", None))
        self.videoLabel.setText(QCoreApplication.translate("MainWindow", u"请打开摄像头", None))
        self.fpsLabel.setText(QCoreApplication.translate("MainWindow", u"FPS: 0.00", None))
        self.cameraButton.setText(QCoreApplication.translate("MainWindow", u"打开摄像头", None))
        self.fatigueGroupBox.setTitle(QCoreApplication.translate("MainWindow", u"疲劳检测", None))
        self.fatigueStatusLabel.setText(QCoreApplication.translate("MainWindow", u"状态：", None))
        self.fatigueValueLabel.setText(QCoreApplication.translate("MainWindow", u"清醒", None))
        self.perclosLabel.setText(QCoreApplication.translate("MainWindow", u"Perclos: 0.000", None))
        self.fatigueProgressLabel.setText(QCoreApplication.translate("MainWindow", u"疲劳程度：", None))
        self.blinkLabel.setText(QCoreApplication.translate("MainWindow", u"眨眼次数：0", None))
        self.yawnLabel.setText(QCoreApplication.translate("MainWindow", u"哈欠次数：0", None))
        self.eyeAspectLabel.setText(QCoreApplication.translate("MainWindow", u"眼睛开合：0.000", None))
        self.mouthAspectLabel.setText(QCoreApplication.translate("MainWindow", u"嘴巴开合：0.000", None))
        self.behaviorGroupBox.setTitle(QCoreApplication.translate("MainWindow", u"行为检测", None))
        self.behaviorStatusLabel.setText(QCoreApplication.translate("MainWindow", u"分心状态：正常", None))
        self.phoneIconLabel.setText(QCoreApplication.translate("MainWindow", u"📱", None))
        self.phoneLabel.setText(QCoreApplication.translate("MainWindow", u"手机：未检测", None))
        self.phoneIndicator.setText(QCoreApplication.translate("MainWindow", u"●", None))
        self.smokeIconLabel.setText(QCoreApplication.translate("MainWindow", u"🚬", None))
        self.smokeLabel.setText(QCoreApplication.translate("MainWindow", u"抽烟：未检测", None))
        self.smokeIndicator.setText(QCoreApplication.translate("MainWindow", u"●", None))
        self.drinkIconLabel.setText(QCoreApplication.translate("MainWindow", u"🥤", None))
        self.drinkLabel.setText(QCoreApplication.translate("MainWindow", u"喝水：未检测", None))
        self.drinkIndicator.setText(QCoreApplication.translate("MainWindow", u"●", None))
        self.logGroupBox.setTitle(QCoreApplication.translate("MainWindow", u"系统日志", None))
        self.clearLogButton.setText(QCoreApplication.translate("MainWindow", u"清空日志", None))
        self.fileMenu.setTitle(QCoreApplication.translate("MainWindow", u"文件", None))
        self.viewMenu.setTitle(QCoreApplication.translate("MainWindow", u"视图", None))
        self.analysisMenu.setTitle(QCoreApplication.translate("MainWindow", u"分析", None))
        self.helpMenu.setTitle(QCoreApplication.translate("MainWindow", u"帮助", None))
    # retranslateUi

    # 消息框显示函数
    def printf(self, mes):
        self.logTextBrowser.append(mes)  # 在指定的区域显示提示信息
        cursor = self.logTextBrowser.textCursor()
        self.logTextBrowser.moveCursor(cursor.End)
