"""
Attendance view: date filter, search, sortable table, export button.
"""
import datetime
import logging
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QDateEdit, QMessageBox,
)
from PyQt5.QtCore import QDate

import attendance_service

logger = logging.getLogger(__name__)


class AttendanceViewPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("attendanceViewPage")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel("Attendance Records")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        subtitle = QLabel("Filter by date range and search by name or ID. Click column headers to sort.")
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        # Filters row
        filters = QHBoxLayout()
        filters.addWidget(QLabel("From"))
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate.currentDate().addMonths(-1))
        self.date_from.setCalendarPopup(True)
        filters.addWidget(self.date_from)
        filters.addWidget(QLabel("To"))
        self.date_to = QDateEdit()
        self.date_to.setDate(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        filters.addWidget(self.date_to)
        filters.addWidget(QLabel("Search"))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Name or ID...")
        self.search_edit.textChanged.connect(self._apply_filter)
        filters.addWidget(self.search_edit)
        btn_apply = QPushButton("Apply")
        btn_apply.setObjectName("secondaryButton")
        btn_apply.clicked.connect(self._load)
        filters.addWidget(btn_apply)
        filters.addStretch()
        layout.addLayout(filters)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Student ID", "Name", "Date", "Time"])
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)

        # Export
        export_btn = QPushButton("Export to Excel")
        export_btn.setObjectName("primaryButton")
        export_btn.clicked.connect(self._export)
        layout.addWidget(export_btn)

        self._load()

    def _apply_filter(self):
        self._load()

    def _load(self):
        try:
            date_from = self.date_from.date().toPyDate()
            date_to = self.date_to.date().toPyDate()
            search = self.search_edit.text().strip() or None
            rows = attendance_service.get_attendance_records_filtered(
                date_from=date_from, date_to=date_to, search_text=search
            )
            self.table.setSortingEnabled(False)
            self.table.setRowCount(len(rows))
            for i, row in enumerate(rows):
                for j, val in enumerate(row):
                    self.table.setItem(
                        i, j, QTableWidgetItem(str(val) if val is not None else "")
                    )
            self.table.setSortingEnabled(True)
        except Exception as e:
            logger.exception("Load attendance failed: %s", e)
            QMessageBox.critical(self, "Error", f"Failed to load records: {e}")

    def _export(self):
        try:
            path = attendance_service.export_attendance_excel()
            QMessageBox.information(
                self, "Export Done", f"Excel exported to:\n{path}"
            )
        except Exception as e:
            logger.exception("Export failed: %s", e)
            QMessageBox.critical(self, "Error", f"Export failed: {e}")
