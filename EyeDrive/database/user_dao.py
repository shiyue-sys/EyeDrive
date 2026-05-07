"""用户数据访问层"""
import bcrypt
from datetime import datetime
from .db import get_connection


class UserDAO:
    """用户表的所有操作"""

    @staticmethod
    def _hash_password(password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def _verify_password(password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except Exception:
            return False

    # ---------- 创建 ----------
    @staticmethod
    def create_user(username, password, role="user", nickname=None, email=None,
                    must_change_password=False, _conn=None):
        """
        创建用户。若用户名已存在抛 ValueError。
        _conn: 内部使用，建库时复用同一连接
        """
        nickname = nickname or username
        password_hash = UserDAO._hash_password(password)

        own_conn = _conn is None
        conn = _conn or get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                raise ValueError(f"用户名 '{username}' 已存在")

            cursor.execute(
                """
                INSERT INTO users (username, password_hash, role, nickname, email, must_change_password)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (username, password_hash, role, nickname, email, 1 if must_change_password else 0),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            if own_conn:
                conn.close()

    # ---------- 认证 ----------
    @staticmethod
    def authenticate(username, password):
        """
        登录验证。
        返回 dict（用户信息，含 id/username/role/must_change_password 等）
        失败抛 ValueError，原因：用户不存在 / 密码错误 / 账号已禁用
        """
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM users WHERE username = %s",
                (username,),
            )
            user = cursor.fetchone()
            if not user:
                raise ValueError("用户名不存在")
            if not user["is_active"]:
                raise ValueError("账号已被禁用，请联系管理员")
            if not UserDAO._verify_password(password, user["password_hash"]):
                raise ValueError("密码错误")

            # 更新最后登录时间
            cursor.execute(
                "UPDATE users SET last_login_at = %s WHERE id = %s",
                (datetime.now(), user["id"]),
            )
            conn.commit()

            user.pop("password_hash", None)
            return user
        finally:
            cursor.close()
            conn.close()

    # ---------- 修改密码 ----------
    @staticmethod
    def change_password(user_id, new_password, clear_must_change=True):
        password_hash = UserDAO._hash_password(new_password)
        conn = get_connection()
        cursor = conn.cursor()
        try:
            if clear_must_change:
                cursor.execute(
                    "UPDATE users SET password_hash = %s, must_change_password = 0 WHERE id = %s",
                    (password_hash, user_id),
                )
            else:
                cursor.execute(
                    "UPDATE users SET password_hash = %s WHERE id = %s",
                    (password_hash, user_id),
                )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def verify_old_password(user_id, old_password):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT password_hash FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            if not row:
                return False
            return UserDAO._verify_password(old_password, row[0])
        finally:
            cursor.close()
            conn.close()

    # ---------- 查询 ----------
    @staticmethod
    def get_by_id(user_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            if user:
                user.pop("password_hash", None)
            return user
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def list_all(role=None):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            if role:
                cursor.execute("SELECT * FROM users WHERE role = %s ORDER BY id", (role,))
            else:
                cursor.execute("SELECT * FROM users ORDER BY id")
            users = cursor.fetchall()
            for u in users:
                u.pop("password_hash", None)
            return users
        finally:
            cursor.close()
            conn.close()

    # ---------- 管理员操作 ----------
    @staticmethod
    def update_profile(user_id, nickname=None, email=None, avatar_path=None):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            fields = []
            values = []
            if nickname is not None:
                fields.append("nickname = %s")
                values.append(nickname)
            if email is not None:
                fields.append("email = %s")
                values.append(email)
            if avatar_path is not None:
                fields.append("avatar_path = %s")
                values.append(avatar_path)
            if not fields:
                return
            values.append(user_id)
            cursor.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = %s", values)
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def set_active(user_id, is_active):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE users SET is_active = %s WHERE id = %s",
                (1 if is_active else 0, user_id),
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def admin_reset_password(user_id, new_password):
        """管理员重置密码：强制要求用户下次登录时改密"""
        password_hash = UserDAO._hash_password(new_password)
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE users SET password_hash = %s, must_change_password = 1 WHERE id = %s",
                (password_hash, user_id),
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def delete_user(user_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_role(user_id, role):
        """修改用户角色：'admin' 或 'user'"""
        if role not in ("admin", "user"):
            raise ValueError("角色只能是 'admin' 或 'user'")
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE users SET role = %s WHERE id = %s",
                (role, user_id),
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def count_admins():
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM users WHERE role='admin' AND is_active=1")
            return cursor.fetchone()[0]
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def search(keyword=None, role=None):
        """模糊搜索用户名/昵称/邮箱"""
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            sql = "SELECT * FROM users WHERE 1=1"
            params = []
            if keyword:
                sql += " AND (username LIKE %s OR nickname LIKE %s OR email LIKE %s)"
                pattern = f"%{keyword}%"
                params.extend([pattern, pattern, pattern])
            if role:
                sql += " AND role = %s"
                params.append(role)
            sql += " ORDER BY id"
            cursor.execute(sql, params)
            users = cursor.fetchall()
            for u in users:
                u.pop("password_hash", None)
            return users
        finally:
            cursor.close()
            conn.close()
