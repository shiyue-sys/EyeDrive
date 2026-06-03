# EyeDrive 打包构建指南

## 一、Windows .exe 打包

### 准备工作

```bash
# 在项目的 Python 环境（python3.8）里安装 PyInstaller
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple pyinstaller
```

### 一键打包

双击 **`build.bat`**，或在命令行：

```bash
cd E:\SRPAPP\EyeDrive\EyeDrive
build.bat
```

### 打包产物

成功后会生成：

```
dist/
└── EyeDrive/                  ← 整个文件夹拷给别人即可运行
    ├── EyeDrive.exe           ← 双击启动
    ├── config.json            ← 用户首次启动会自动复制一份在这
    ├── _internal/             ← 所有依赖、模型、Python 运行时
    │   ├── weights/
    │   ├── models/
    │   ├── PySide2/
    │   ├── torch/
    │   └── ...
    └── （首次运行后自动出现）
        avatars/                ← 用户上传的头像
```

预计大小：**1.5–2.5 GB**（PyTorch 占绝大部分）。

### 部署到其他电脑

1. 把 `dist/EyeDrive/` 整个文件夹拷过去（任意位置）
2. 目标电脑需要安装 **MySQL 8.0** 并能连接（127.0.0.1:3306 或远程）
3. 打开 `EyeDrive/config.json` 填入 MySQL 密码
4. 双击 `EyeDrive.exe` 启动
5. 默认管理员：`admin / admin123`（首次登录强制改密）

### 常见问题排查

| 现象 | 排查方向 |
|---|---|
| 双击 .exe 一闪而过 | 临时把 spec 里 `console=False` 改成 `True` 重新打包，看错误输出 |
| 启动报"找不到 best.pt" | 检查 spec 里 `datas` 是否正确列出 `weights/best.pt` |
| 打包后启动很慢（10+秒） | 正常，PyTorch + dlib 模型加载就是慢；onedir 模式比 onefile 快 |
| 杀毒软件误报 | PyInstaller 通病。可以加数字签名或白名单豁免 |
| 反复打包占满 C 盘 | `pyinstaller --clean` 已清理；额外清 `%TEMP%\_MEI*` |

### 单文件 .exe 模式（不推荐）

如果非要打成一个单一 .exe 文件（启动慢但便于分发）：把 `eyedrive.spec` 末尾的 `COLLECT(...)` 那段注释掉，并把 `EXE(...)` 中的 `exclude_binaries=True` 改为 `False`，再加上 `a.binaries, a.zipfiles, a.datas` 参数。但 PyTorch + dlib + matplotlib 的单文件包大概率超过 2GB，启动需要 10–30 秒解压，体验不如 onedir。

---

## 二、为 Android 化做准备的代码改造

当前代码已经做了三处解耦，方便未来移植：

### 2.1 `paths.py` 路径抽象层
所有"哪里读 / 哪里写"都走这一个文件，未来 Android 平台只要重写这个文件即可。

### 2.2 `database/*` 数据访问层
`UserDAO`、`SessionDAO` 都是纯静态方法，和 UI 完全解耦。
未来要做 REST API 时，把这些 DAO 包一层 FastAPI 路由就能直接跑：

```python
# 未来 api_server.py 大概长这样
from fastapi import FastAPI
from database import UserDAO, SessionDAO

app = FastAPI()

@app.post("/login")
def login(username: str, password: str):
    return UserDAO.authenticate(username, password)

@app.get("/sessions")
def list_my_sessions(user_id: int):
    return SessionDAO.list_by_user(user_id)
```

### 2.3 检测算法独立
`pages/detection_page.py` 里的眨眼/哈欠/点头/分心算法都是纯函数（输入帧或开合度，输出计数）。未来移植时可以直接拷走。

---

## 三、Android 化路线图（未来版本）

> 当下不动手，但留个清晰指引。

### 推荐方案：客户端–服务器架构

```
[Android 客户端]                  [云服务器 / 局域网 PC]
┌─────────────────────┐         ┌──────────────────────────┐
│ Flutter / Kotlin    │         │ FastAPI                  │
│  - 摄像头采集帧      │ ──────> │  - YOLOv5 推理（GPU）    │
│  - WebSocket 上行    │         │  - dlib 面部关键点       │
│  - 实时状态显示      │ <────── │  - 业务逻辑              │
│  - 本地缓存历史      │         │  - MySQL                 │
│  - 登录/资料管理     │         │  - 会话/用户/报告 API    │
└─────────────────────┘         └──────────────────────────┘
```

### 工作分解（参考）

| 步骤 | 内容 | 预计工时 |
|---|---|---|
| 1 | 把 EyeDrive 的 DAO 包成 FastAPI 服务（复用现有 90% 代码） | 1–2 天 |
| 2 | 把检测函数包成 `/detect/frame` API | 1 天 |
| 3 | 部署服务器 + 解决 GPU 推理 + Auth Token | 2 天 |
| 4 | 用 Flutter 写 Android 客户端的登录/主页/历史 UI | 5–7 天 |
| 5 | 客户端摄像头流上行（WebSocket / HTTP） | 2–3 天 |
| 6 | 性能优化（帧率/延迟）、稳定性 | 3 天 |
| **合计** | | **约 3 周** |

### 备选方案：纯端上推理（不依赖服务器）

把 YOLOv5 转成 ONNX 或 TFLite，dlib 换成 MediaPipe Face Mesh。
优点：无需服务器、隐私好
缺点：手机算力有限（FPS 5–15），模型精度会下降
适合：单机版，不需要管理员后台

### 数据库迁移

Android 客户端不能直接连 MySQL，需要：
- 客户端：用 SQLite 缓存本地数据
- 服务器：MySQL 保留作为权威数据源
- 同步：客户端定期 push 离线检测结果到服务端
