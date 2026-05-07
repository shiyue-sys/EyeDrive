"""检测会话数据访问层（阶段 3 会用到，先准备好）"""
from datetime import datetime
from .db import get_connection


class SessionDAO:
    @staticmethod
    def create_session(user_id, video_source="camera", source_detail=None):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO detection_sessions
                  (user_id, start_time, video_source, source_detail)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, datetime.now(), video_source, source_detail),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def finish_session(session_id, totals: dict, avg_fps=None, fatigue_level=None,
                       duration_seconds=None):
        """totals: {blinks, yawns, nods, phone, drink, smoke}"""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                UPDATE detection_sessions SET
                  end_time = %s,
                  total_blinks = %s,
                  total_yawns = %s,
                  total_nods = %s,
                  total_phone = %s,
                  total_drink = %s,
                  total_smoke = %s,
                  avg_fps = %s,
                  fatigue_level = %s,
                  duration_seconds = %s
                WHERE id = %s
                """,
                (
                    datetime.now(),
                    totals.get("blinks", 0),
                    totals.get("yawns", 0),
                    totals.get("nods", 0),
                    totals.get("phone", 0),
                    totals.get("drink", 0),
                    totals.get("smoke", 0),
                    avg_fps,
                    fatigue_level,
                    duration_seconds,
                    session_id,
                ),
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def list_by_user(user_id, limit=200):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM detection_sessions WHERE user_id = %s "
                "ORDER BY start_time DESC LIMIT %s",
                (user_id, limit),
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def list_all(limit=500):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT s.*, u.username, u.nickname FROM detection_sessions s "
                "LEFT JOIN users u ON s.user_id = u.id "
                "ORDER BY s.start_time DESC LIMIT %s",
                (limit,),
            )
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def add_event(session_id, event_type, details=None):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO detection_events (session_id, event_time, event_type, details) "
                "VALUES (%s, %s, %s, %s)",
                (session_id, datetime.now(), event_type, details),
            )
            conn.commit()
        finally:
            cursor.close()
            conn.close()
