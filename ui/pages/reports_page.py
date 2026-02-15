"""
Reports page: export attendance to Excel.
"""
import logging
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox

import attendance_service

logger = logging.getLogger(__name__)


class ReportsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("reportsPage")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel("Reports")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        subtitle = QLabel("Export full attendance data to Excel.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(subtitle)

        btn_export = QPushButton("Export to Excel")
        btn_export.setObjectName("primaryButton")
        btn_export.clicked.connect(self._export)
        layout.addWidget(btn_export)
        layout.addStretch()

    def _export(self):
        try:
            path = attendance_service.export_attendance_excel()
            QMessageBox.information(
                self, "Export Done", f"Excel exported to:\n{path}"
            )
        except Exception as e:
            logger.exception("Export failed: %s", e)
            QMessageBox.critical(self, "Error", f"Export failed: {e}")
