"""
Dashboard page: summary cards and today's attendance table.
"""
import logging
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QFrame, QGridLayout, QScrollArea,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

import attendance_service
from config import APP_NAME

logger = logging.getLogger(__name__)


class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dashboardPage")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(24)

        # Title row
        title_row = QHBoxLayout()
        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")
        title_row.addWidget(title)
        title_row.addStretch()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("secondaryButton")
        refresh_btn.setToolTip("Refresh dashboard data (F5)")
        refresh_btn.clicked.connect(self.refresh)
        title_row.addWidget(refresh_btn)
        layout.addLayout(title_row)

        # Summary cards
        cards_layout = QGridLayout()
        self.card_total, self.val_total = self._make_card("Total Students", "0")
        self.card_present, self.val_present = self._make_card("Present Today", "0")
        self.card_percent, self.val_percent = self._make_card("Attendance %", "0%")
        cards_layout.addWidget(self.card_total, 0, 0)
        cards_layout.addWidget(self.card_present, 0, 1)
        cards_layout.addWidget(self.card_percent, 0, 2)
        layout.addLayout(cards_layout)

        # Today's attendance
        layout.addWidget(QLabel("Today's Attendance"))
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Student ID", "Name", "Date", "Time"])
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        layout.addWidget(self.table)

        self.refresh()

    def _make_card(self, label_text, value_text):
        frame = QFrame()
        frame.setObjectName("summaryCard")
        card_layout = QVBoxLayout(frame)
        card_layout.setSpacing(8)
        lbl = QLabel(label_text)
        val = QLabel(value_text)
        val.setObjectName("cardValue")
        card_layout.addWidget(lbl)
        card_layout.addWidget(val)
        frame.setMinimumHeight(100)
        return frame, val

    def refresh(self):
        try:
            total = attendance_service.get_total_students()
            present = attendance_service.get_present_today()
            pct = (present / total * 100) if total else 0

            self.val_total.setText(str(total))
            self.val_present.setText(str(present))
            self.val_percent.setText(f"{pct:.1f}%")

            rows = attendance_service.get_today_attendance_rows()
            self.table.setRowCount(len(rows))
            self.table.setSortingEnabled(False)
            for i, row in enumerate(rows):
                for j, val in enumerate(row):
                    self.table.setItem(i, j, QTableWidgetItem(str(val) if val is not None else ""))
            self.table.setSortingEnabled(True)
        except Exception as e:
            logger.exception("Dashboard refresh failed: %s", e)
            self.val_total.setText("—")
            self.val_present.setText("—")
            self.val_percent.setText("—")
