"""
Main application window: sidebar navigation, header, stacked pages.
"""
import logging

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QPushButton, QLabel, QMessageBox, QShortcut, QApplication,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence, QIcon, QPixmap

from config import APP_NAME, BASE_DIR, DISPLAY_NAME

try:
    from PyQt5.QtGui import QIcon as _QIcon
except ImportError:
    _QIcon = None
from ui.pages.dashboard_page import DashboardPage
from ui.pages.register_page import RegisterPage
from ui.pages.attendance_page import AttendancePage
from ui.pages.attendance_view_page import AttendanceViewPage
from ui.pages.reports_page import ReportsPage
from ui.pages.stats_page import StatsPage

logger = logging.getLogger(__name__)

PAGE_DASHBOARD = 0
PAGE_REGISTER = 1
PAGE_ATTENDANCE = 2
PAGE_VIEW = 3
PAGE_REPORTS = 4
PAGE_STATS = 5


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(1000, 650)
        self.resize(1100, 700)
        icon_path = BASE_DIR / "assets" / "icon.png"
        logo_path = BASE_DIR / "assets" / "logo.png"
        if _QIcon and icon_path.exists():
            self.setWindowIcon(_QIcon(str(icon_path)))
        elif _QIcon and logo_path.exists():
            self.setWindowIcon(_QIcon(str(logo_path)))
        self._build_ui(logo_path)
        self._load_stylesheet()
        self._setup_shortcuts()

    def _build_ui(self, logo_path=None):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Unified dark header bar spanning full width (no white break)
        header_bar = QWidget()
        header_bar.setObjectName("headerBar")
        header_layout = QHBoxLayout(header_bar)
        header_layout.setContentsMargins(24, 0, 24, 0)
        header_layout.setSpacing(0)
        # Logo + FaceREC+ on left (matches sidebar logo area style)
        logo_container = QWidget()
        logo_container.setObjectName("headerLogoContainer")
        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setContentsMargins(12, 10, 12, 10)
        logo_layout.setSpacing(10)
        logo_layout.setAlignment(Qt.AlignVCenter)
        if logo_path and logo_path.exists():
            logo_pix = QPixmap(str(logo_path))
            if not logo_pix.isNull():
                logo_pix = logo_pix.scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                logo_lbl = QLabel()
                logo_lbl.setObjectName("headerLogoIcon")
                logo_lbl.setPixmap(logo_pix)
                logo_lbl.setAlignment(Qt.AlignCenter)
                logo_lbl.setFixedSize(44, 44)
                logo_layout.addWidget(logo_lbl)
        logo_title = QLabel(DISPLAY_NAME)
        logo_title.setObjectName("headerLogoTitle")
        logo_title.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        logo_layout.addWidget(logo_title, 1)
        header_layout.addStretch()
        header_layout.addWidget(logo_container)
        header_layout.addStretch()
        self.header_subtitle = QLabel("Admin")
        self.header_subtitle.setObjectName("headerSubtitle")
        header_layout.addWidget(self.header_subtitle)
        main_layout.addWidget(header_bar)

        # Body: sidebar + content
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        # Sidebar (without logo - now in header)
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 16, 0, 16)
        sidebar_layout.setSpacing(4)

        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_dashboard.setObjectName("sidebarButton")
        self.btn_dashboard.setCheckable(True)
        self.btn_dashboard.setChecked(True)
        self.btn_dashboard.clicked.connect(lambda: self._go(PAGE_DASHBOARD))
        sidebar_layout.addWidget(self.btn_dashboard)

        self.btn_register = QPushButton("Register")
        self.btn_register.setObjectName("sidebarButton")
        self.btn_register.setCheckable(True)
        self.btn_register.clicked.connect(lambda: self._go(PAGE_REGISTER))
        sidebar_layout.addWidget(self.btn_register)

        self.btn_attendance = QPushButton("Attendance")
        self.btn_attendance.setObjectName("sidebarButton")
        self.btn_attendance.setCheckable(True)
        self.btn_attendance.clicked.connect(lambda: self._go(PAGE_ATTENDANCE))
        sidebar_layout.addWidget(self.btn_attendance)

        self.btn_view = QPushButton("Attendance View")
        self.btn_view.setObjectName("sidebarButton")
        self.btn_view.setCheckable(True)
        self.btn_view.clicked.connect(lambda: self._go(PAGE_VIEW))
        sidebar_layout.addWidget(self.btn_view)

        self.btn_reports = QPushButton("Reports")
        self.btn_reports.setObjectName("sidebarButton")
        self.btn_reports.setCheckable(True)
        self.btn_reports.clicked.connect(lambda: self._go(PAGE_REPORTS))
        sidebar_layout.addWidget(self.btn_reports)

        self.btn_stats = QPushButton("Statistics")
        self.btn_stats.setObjectName("sidebarButton")
        self.btn_stats.setCheckable(True)
        self.btn_stats.clicked.connect(lambda: self._go(PAGE_STATS))
        sidebar_layout.addWidget(self.btn_stats)

        sidebar_layout.addStretch()

        self.btn_logout = QPushButton("Logout")
        self.btn_logout.setObjectName("sidebarButton")
        self.btn_logout.setProperty("id", "logoutButton")
        self.btn_logout.clicked.connect(self._logout)
        sidebar_layout.addWidget(self.btn_logout)

        body_layout.addWidget(sidebar)

        # Content area (no header, no brand title)
        content = QWidget()
        content.setObjectName("contentArea")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 24, 24, 24)

        self.stack = QStackedWidget()
        self.dashboard_page = DashboardPage(self)
        self.register_page = RegisterPage(self)
        self.attendance_page = AttendancePage(self)
        self.view_page = AttendanceViewPage(self)
        self.reports_page = ReportsPage(self)
        self.stats_page = StatsPage(self)

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.register_page)
        self.stack.addWidget(self.attendance_page)
        self.stack.addWidget(self.view_page)
        self.stack.addWidget(self.reports_page)
        self.stack.addWidget(self.stats_page)

        content_layout.addWidget(self.stack)
        body_layout.addWidget(content, 1)
        main_layout.addWidget(body)

        self._sidebar_buttons = [
            self.btn_dashboard, self.btn_register, self.btn_attendance,
            self.btn_view, self.btn_reports, self.btn_stats,
        ]

    def _load_stylesheet(self):
        qss_path = BASE_DIR / "ui" / "styles.qss"
        if qss_path.exists():
            try:
                with open(qss_path, "r", encoding="utf-8") as f:
                    sheet = f.read()
                app = QApplication.instance()
                if app:
                    app.setStyleSheet(sheet)
            except Exception as e:
                logger.warning("Could not load QSS: %s", e)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("F5"), self, self._refresh_current)
        QShortcut(QKeySequence.Refresh, self, self._refresh_current)

    def _refresh_current(self):
        idx = self.stack.currentIndex()
        if idx == PAGE_DASHBOARD and hasattr(self.dashboard_page, "refresh"):
            self.dashboard_page.refresh()
        elif idx == PAGE_VIEW and hasattr(self.view_page, "_load"):
            self.view_page._load()
        elif idx == PAGE_STATS and hasattr(self.stats_page, "refresh"):
            self.stats_page.refresh()

    def _go(self, index):
        for i, btn in enumerate(self._sidebar_buttons):
            btn.setChecked(i == index)
        self.stack.setCurrentIndex(index)
        if index == PAGE_DASHBOARD:
            self.dashboard_page.refresh()
        elif index == PAGE_STATS:
            self.stats_page.refresh()

    def _logout(self):
        reply = QMessageBox.question(
            self,
            "Logout",
            "Verify your face to exit. You must be recognized as admin to close the application.\n\nContinue?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return
        from face_auth import admin_face_login
        if not admin_face_login():
            QMessageBox.warning(
                self,
                "Not Recognized",
                "Admin face not recognized. Application will stay open.",
            )
            return
        logger.info("Admin verified; closing application")
        self.close()

    def on_student_registered(self):
        """Called when a student is registered; refresh dashboard and stats."""
        self.dashboard_page.refresh()
        if self.stack.currentIndex() == PAGE_STATS:
            self.stats_page.refresh()

    def on_attendance_updated(self):
        """Called when attendance is taken; refresh dashboard and stats."""
        self.dashboard_page.refresh()
        if self.stack.currentIndex() == PAGE_STATS:
            self.stats_page.refresh()

    def closeEvent(self, event):
        """Graceful shutdown: stop camera if attendance is running."""
        if hasattr(self.attendance_page, "_running") and self.attendance_page._running:
            self.attendance_page._stop()
        from database import close
        close()
        event.accept()
