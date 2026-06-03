# EyeDrive

EyeDrive 是一款面向 Windows 桌面端的驾驶员疲劳与分心驾驶检测系统。项目基于 PySide2 构建图形界面，使用 MySQL 管理用户与检测记录，结合 YOLOv5 目标检测和 dlib 人脸关键点分析，实现实时检测、历史记录、个人资料、管理员统计和报表导出等功能。

## 功能特性

- 用户登录、注册、修改密码和会话管理
- 首次初始化数据库时自动创建默认管理员账号
- 基于摄像头的实时疲劳驾驶与分心行为检测
- 支持眨眼、打哈欠、点头、使用手机、喝水、抽烟等事件统计
- 支持个人检测历史、个人资料与头像管理
- 支持管理员用户管理、数据看板、用户排行和全员报表
- 支持 Excel/PDF 报表导出
- 暗色高科技风格 PySide2 前端界面
- 支持 PyInstaller 绿色版打包和 Inno Setup 安装包生成

## 项目结构

```text
EyeDrive/
├── auth/                 # 登录、注册、改密和会话相关界面
├── database/             # MySQL 连接、数据库初始化和 DAO 数据访问层
├── models/               # YOLOv5 模型结构文件
├── pages/                # 主程序各功能页面
├── services/             # 报表导出等共享服务
├── training/             # 模型重新训练辅助脚本
├── utils/                # YOLOv5 工具模块
├── weights/              # 本地模型权重，默认不上传 Git
├── widgets/              # 侧边栏、顶栏等共享组件
├── build.bat             # PyInstaller 打包脚本
├── build_installer.bat   # Inno Setup 安装包构建脚本
├── config.example.json   # 配置文件模板
├── eyedrive.spec         # PyInstaller 配置文件
├── installer.iss         # Inno Setup 安装包脚本
├── main_app.py           # 程序入口
└── ui_theme.py           # 全局界面主题
```

## 运行环境

- Windows 10/11
- Python 3.8 环境
- MySQL 8.0，或一台可以连接的 MySQL 兼容数据库服务器
- 用于实时检测的摄像头设备
- 项目所需 Python 依赖，包括 PySide2、torch、OpenCV、dlib、mysql-connector-python、bcrypt、pandas、matplotlib、openpyxl、reportlab 和 PyInstaller 等

当前项目主要使用名为 `python3.8` 的 Conda 环境进行开发。

## 配置说明

首次运行前，复制配置模板并填写本机或服务器的数据库连接信息：

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
copy config.example.json config.json
```

编辑 `config.json`：

```json
{
  "database": {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "YOUR_PASSWORD",
    "database": "eyedrive",
    "charset": "utf8mb4"
  }
}
```

程序首次启动时会自动创建数据库表。默认管理员账号也由 `config.json` 中的配置决定。

## 开发环境运行

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
conda activate python3.8
python main_app.py
```

如果无法连接数据库，登录、注册、历史记录、个人资料和管理员页面等功能将无法正常使用。

## 打包绿色版程序

使用 PyInstaller 生成 one-folder 绿色版：

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
conda activate python3.8
.\build.bat
```

输出目录：

```text
EyeDrive/dist/EyeDrive/
├── EyeDrive.exe
├── config.json
└── _internal/
```

部署绿色版时，需要把整个 `dist/EyeDrive/` 文件夹复制到目标 Windows 电脑，不能只复制 `EyeDrive.exe`。

## 打包安装包

先安装 Inno Setup 6，然后运行：

```powershell
cd E:\SRPAPP\EyeDrive\EyeDrive
.\build_installer.bat
```

输出目录：

```text
EyeDrive/installer/
├── EyeDrive_Setup.exe
├── EyeDrive_Setup-1.bin
└── EyeDrive_Setup-2.bin
```

由于程序体积较大，安装包可能会生成多个 `.bin` 分卷文件。交付给客户时，需要把 `EyeDrive_Setup.exe` 和所有生成的 `.bin` 文件放在一起发送，否则安装程序无法正常运行。

## 不上传 Git 的文件

仓库会有意忽略本地配置、运行数据、构建产物和大模型文件，包括：

- `EyeDrive/config.json`
- `EyeDrive/avatars/`
- `EyeDrive/build/`
- `EyeDrive/dist/`
- `EyeDrive/installer/`
- `EyeDrive/weights/*.pt`
- `EyeDrive/weights/*.dat`

模型权重建议通过安装包、发布附件、网盘或其他制品存储方式单独分发，不建议直接上传到 GitHub 源码仓库。

## Git 提交流程

常用提交流程：

```powershell
git status
git add .
git commit -m "说明这次修改"
git push
```

当前界面美化和打包相关改动位于 `ui-polish` 分支。
