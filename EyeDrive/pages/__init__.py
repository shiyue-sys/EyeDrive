"""页面模块"""
from .base_page import BasePage
from .detection_page import DetectionPage
from .history_page import HistoryPage
from .profile_page import ProfilePage
from .admin_user_page import AdminUserPage
from .admin_dashboard_page import AdminDashboardPage
from .about_page import AboutPage

__all__ = [
    "BasePage", "DetectionPage", "HistoryPage", "ProfilePage",
    "AdminUserPage", "AdminDashboardPage", "AboutPage",
]
