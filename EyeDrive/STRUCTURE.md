# EyeDrive 项目结构

```
EyeDrive/
│
├── 🚀 启动入口（顶层关键文件）
│   ├── main_app.py            ── 主入口（启动这个）
│   ├── main_window.py         ── 主窗口（侧边栏 + 多页面架构）
│   ├── paths.py               ── 路径管理（开发/打包通用）
│   ├── ui_theme.py            ── 全局主题与样式工具
│   ├── config.json            ── 用户配置（数据库密码、阈值等）
│   ├── config.example.json    ── 配置示例
│   └── requirements_app.txt   ── 应用依赖列表
│
├── 🔍 检测核心（顶层 Python 模块，被 detection_page 直接 import）
│   ├── myframe.py             ── 检测帧入口（汇总 yolo + dlib）
│   ├── mydetect.py            ── YOLOv5 推理（手机/喝水/吸烟）
│   └── myfatigue.py           ── dlib 疲劳检测（眨眼/哈欠/点头）
│
├── 🔐 auth/                   ── 登录、注册、改密、会话上下文
├── 💾 database/               ── 数据库连接 + DAO（用户/会话）
├── 📄 pages/                  ── 应用页面（检测/历史/资料/管理 ...）
├── 🧩 widgets/                ── 公共 UI 组件（侧边栏/顶栏）
├── ⚙️  services/              ── 业务服务（PDF/Excel 导出）
│
├── 🤖 models/                 ── YOLOv5 模型定义（.yaml + .py）
├── 🛠 utils/                  ── YOLOv5 自带工具（不要修改）
├── 📦 weights/                ── 模型权重文件（best.pt + dlib .dat）
│
├── 🎓 training/               ── 模型训练脚本（不参与运行时）
│
├── 🖼  images/                ── 项目素材
├── 📁 avatars/                ── 用户上传的头像（运行时生成）
│
├── 🏗 打包相关
│   ├── eyedrive.spec          ── PyInstaller 配置
│   ├── build.bat              ── 一键打包脚本
│   ├── hook-runtime.py        ── 运行时钩子
│   └── BUILD_GUIDE.md         ── 完整打包说明 + Android 路线图
│
├── 📦 _legacy/                ── 遗留代码（不参与运行，可随时删）
│   └── README.md              ── 说明这里都是什么
│
└── 📜 STRUCTURE.md            ── 本文件
```

## 各模块职责一句话总结

| 模块 | 作用 |
|---|---|
| **main_app.py** | 启动入口；顺序：初始化路径 → 应用样式 → 数据库就绪 → 登录 → 主窗口 |
| **main_window.py** | 主窗口：左侧 Sidebar + 顶部 TopBar + 中央 QStackedWidget |
| **paths.py** | 抽象"开发模式 vs PyInstaller 打包模式"的路径差异 |
| **ui_theme.py** | 颜色常量 + QSS 助手函数 + 表格美化工具，所有页面共享 |
| **myframe / mydetect / myfatigue** | 检测核心三件套，被 `pages/detection_page.py` 直接调用 |
| **auth/** | 登录窗口、注册对话框、改密对话框、当前用户上下文 |
| **database/** | MySQL 连接、自动建库建表、UserDAO、SessionDAO |
| **pages/** | DetectionPage / HistoryPage / ProfilePage / AdminUserPage / AdminDashboardPage / AboutPage |
| **widgets/** | Sidebar（左侧导航）+ TopBar（顶栏） |
| **services/** | 业务层（无 UI 依赖）—— PDF / Excel 报告导出。**未来 Android 化复用这一层** |
| **models/** | YOLOv5 网络结构（来自 ultralytics/yolov5） |
| **utils/** | YOLOv5 工具（来自 ultralytics/yolov5） |
| **weights/** | 已训练好的权重 |
| **training/** | 训练脚本（开发期使用，运行时不需要） |

## 引入关系图（运行时核心）

```
main_app.py
    │
    ├─→ paths.py          (路径环境)
    ├─→ ui_theme.py       (全局样式)
    ├─→ database/         (建库 + DAO)
    └─→ auth.LoginWindow ─→ database.UserDAO
              │
              ↓ 登录成功
    main_window.MainWindow
        │
        ├─→ widgets.Sidebar
        ├─→ widgets.TopBar
        └─→ pages.{Detection,History,Profile,...}Page
                │
                ├─→ database.{UserDAO,SessionDAO}
                ├─→ services.exporter   (导出报告)
                └─→ myframe / mydetect / myfatigue  (仅 DetectionPage)
```

## 添加新功能时去哪？

| 想做什么 | 放在哪 |
|---|---|
| 新加一个页面 | `pages/xxx_page.py` + 在 `pages/__init__.py` 注册 + 在 `main_window.py` 加菜单项 |
| 新加一种数据库操作 | `database/xxx_dao.py` |
| 新加一种导出格式 | `services/exporter.py` 加新函数 |
| 新加可复用 UI 组件 | `widgets/xxx.py` |
| 改全局颜色/样式 | `ui_theme.py` |
| 改检测算法 | `myfatigue.py` 或 `mydetect.py` |
