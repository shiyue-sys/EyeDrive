"""数据库连接 + 初始化"""
import json
import os
from pathlib import Path
import mysql.connector
from mysql.connector import errorcode

# 让 config.json 在开发模式 + 打包模式都能正确定位
try:
    from paths import config_path
    CONFIG_PATH = Path(config_path())
except ImportError:
    # 兜底：仍按旧路径找
    CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

_config_cache = None


def get_config():
    """读取 config.json 并缓存"""
    global _config_cache
    if _config_cache is None:
        if not CONFIG_PATH.exists():
            raise FileNotFoundError(f"配置文件不存在: {CONFIG_PATH}")
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            _config_cache = json.load(f)
    return _config_cache


def get_db_config():
    """获取数据库连接参数（不含 database，用于初次建库）"""
    cfg = get_config()["database"]
    return {
        "host": cfg["host"],
        "port": cfg["port"],
        "user": cfg["user"],
        "password": cfg["password"],
        "charset": cfg.get("charset", "utf8mb4"),
    }


def get_connection(with_database=True):
    """获取数据库连接"""
    params = get_db_config()
    if with_database:
        params["database"] = get_config()["database"]["database"]
    return mysql.connector.connect(**params)


def ensure_database_ready():
    """
    确保数据库和表都已存在；首次启动会自动建库、建表、创建默认管理员。
    返回: (is_first_run, message)
    """
    cfg = get_config()
    db_name = cfg["database"]["database"]

    # 1) 连接 MySQL（不指定 database），如果库不存在则创建
    try:
        conn = get_connection(with_database=False)
    except mysql.connector.Error as e:
        if e.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            raise RuntimeError(
                f"数据库连接失败：用户名或密码错误。请检查 config.json 中的 database.password 配置。\n详细错误: {e}"
            )
        raise RuntimeError(f"无法连接 MySQL：{e}")

    cursor = conn.cursor()
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    conn.commit()
    cursor.close()
    conn.close()

    # 2) 连接到目标数据库，建表
    conn = get_connection(with_database=True)
    cursor = conn.cursor()

    # users 表
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(64) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
            nickname VARCHAR(64) DEFAULT NULL,
            email VARCHAR(128) DEFAULT NULL,
            avatar_path VARCHAR(255) DEFAULT NULL,
            must_change_password TINYINT(1) NOT NULL DEFAULT 0,
            is_active TINYINT(1) NOT NULL DEFAULT 1,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            last_login_at DATETIME DEFAULT NULL,
            INDEX idx_role (role),
            INDEX idx_is_active (is_active)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )

    # detection_sessions 表
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS detection_sessions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            start_time DATETIME NOT NULL,
            end_time DATETIME DEFAULT NULL,
            video_source VARCHAR(32) NOT NULL DEFAULT 'camera',
            source_detail VARCHAR(255) DEFAULT NULL,
            total_blinks INT NOT NULL DEFAULT 0,
            total_yawns INT NOT NULL DEFAULT 0,
            total_nods INT NOT NULL DEFAULT 0,
            total_phone INT NOT NULL DEFAULT 0,
            total_drink INT NOT NULL DEFAULT 0,
            total_smoke INT NOT NULL DEFAULT 0,
            avg_fps FLOAT DEFAULT NULL,
            fatigue_level VARCHAR(16) DEFAULT NULL,
            duration_seconds INT DEFAULT NULL,
            INDEX idx_user_time (user_id, start_time),
            CONSTRAINT fk_session_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )

    # detection_events 表
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS detection_events (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            session_id INT NOT NULL,
            event_time DATETIME NOT NULL,
            event_type VARCHAR(32) NOT NULL,
            details TEXT DEFAULT NULL,
            INDEX idx_session_type (session_id, event_type),
            CONSTRAINT fk_event_session FOREIGN KEY (session_id) REFERENCES detection_sessions(id) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )

    # system_config 表
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS system_config (
            config_key VARCHAR(64) PRIMARY KEY,
            config_value TEXT NOT NULL,
            updated_by INT DEFAULT NULL,
            updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )

    conn.commit()

    # 3) 检查并创建默认管理员
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
    admin_count = cursor.fetchone()[0]

    is_first_run = admin_count == 0
    if is_first_run:
        # 延迟导入避免循环引用
        from .user_dao import UserDAO
        app_cfg = cfg["app"]
        UserDAO.create_user(
            username=app_cfg["default_admin_username"],
            password=app_cfg["default_admin_password"],
            role="admin",
            nickname="系统管理员",
            must_change_password=bool(app_cfg.get("default_admin_must_change_password", True)),
            _conn=conn,
        )

    cursor.close()
    conn.close()

    if is_first_run:
        return True, f"数据库已初始化，默认管理员账号：{cfg['app']['default_admin_username']} / {cfg['app']['default_admin_password']}（首次登录需修改密码）"
    return False, "数据库已就绪"
