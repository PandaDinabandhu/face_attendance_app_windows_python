"""
Face Attendance System - Production entry point.
Splash screen, logging, graceful shutdown, .env support.
"""
import sys
import logging
from pathlib import Path

from PyQt5.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont

from config import APP_NAME, APP_VERSION, LOGS_DIR, BASE_DIR

# ---- Logging ----
LOGS_DIR.mkdir(parents=True, exist_ok=True)
log_file = LOGS_DIR / "app.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def _create_splash():
    """Create a simple text-based splash (no image required)."""
    from PyQt5.QtWidgets import QLabel
    from PyQt5.QtGui import QPainter, QColor, QLinearGradient

    class SplashLabel(QLabel):
        def paintEvent(self, event):
            p = QPainter(self)
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            grad = QLinearGradient(0, 0, self.width(), self.height())
            grad.setColorAt(0, QColor("#1e293b"))
            grad.setColorAt(1, QColor("#334155"))
            p.fillRect(self.rect(), grad)
            p.end()
            super().paintEvent(event)

    splash = QSplashScreen(QPixmap(400, 200))
    splash.resize(400, 200)
    # Draw background
    splash.setStyleSheet("background: #1e293b; color: #f8fafc; font-size: 18px; font-weight: 600;")
    splash.showMessage(
        f"{APP_NAME}\n v{APP_VERSION}\n\nLoading...",
        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom,
        Qt.GlobalColor.white,
    )
    return splash


def main():


    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    
    from face_auth import admin_face_login
    from ui.main_window import MainWindow
    from database import get_connection, close


    # Load global stylesheet so QMessageBox etc. are styled
    qss_path = BASE_DIR / "ui" / "styles.qss"
    if qss_path.exists():
        try:
            with open(qss_path, "r", encoding="utf-8") as f:
                app.setStyleSheet(f.read())
        except Exception:
            pass

    # Splash
    splash = _create_splash()
    splash.show()
    app.processEvents()

    splash.showMessage(
        f"{APP_NAME}\n v{APP_VERSION}\n\nVerifying admin...",
        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom,
        Qt.GlobalColor.white,
    )
    app.processEvents()

    try:
        get_connection()
    except Exception as e:
        splash.close()
        logger.exception("Database connection failed: %s", e)
        QMessageBox.critical(
            None,
            "Database Error",
            "Could not connect to database. Check your .env or config and that MySQL is running.",
        )
        return 1

    if not admin_face_login():
        splash.close()
        QMessageBox.warning(None, "Access Denied", "Admin not recognized.")
        return 1

    splash.showMessage(
        f"{APP_NAME}\n v{APP_VERSION}\n\nOpening dashboard...",
        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom,
        Qt.GlobalColor.white,
    )
    app.processEvents()

    win = MainWindow()
    splash.close()
    win.show()

    exit_code = app.exec_()
    return exit_code if exit_code is not None else 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code if isinstance(exit_code, int) else 0)
    except Exception as e:
        logger.exception("Fatal error: %s", e)
        QMessageBox.critical(None, "Fatal Error", str(e))
        sys.exit(1)
