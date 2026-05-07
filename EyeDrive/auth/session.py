"""当前登录用户的全局会话上下文"""

_current_user = None


def set_current_user(user):
    """登录成功后调用"""
    global _current_user
    _current_user = user


def current_user():
    """获取当前登录用户。未登录返回 None"""
    return _current_user


def clear_current_user():
    """退出登录时调用"""
    global _current_user
    _current_user = None


def is_admin():
    return _current_user is not None and _current_user.get("role") == "admin"
