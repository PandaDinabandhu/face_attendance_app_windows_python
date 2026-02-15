"""
Statistics page: total students, present today, optional breakdown.
"""
import logging
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QFrame, QGridLayout,
)

import attendance_service

logger = logging.getLogger(__name__)


class StatsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("statsPage")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel("Statistics")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        subtitle = QLabel("Overview of registration and attendance.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(subtitle)

        cards = QGridLayout()
        self.card_total = QFrame()
        self.card_total.setObjectName("summaryCard")
        ly1 = QVBoxLayout(self.card_total)
        ly1.addWidget(QLabel("Total Students"))
        self.lbl_total = QLabel("0")
        self.lbl_total.setObjectName("cardValue")
        ly1.addWidget(self.lbl_total)
        self.card_total.setMinimumHeight(100)

        self.card_present = QFrame()
        self.card_present.setObjectName("summaryCard")
        ly2 = QVBoxLayout(self.card_present)
        ly2.addWidget(QLabel("Present Today"))
        self.lbl_present = QLabel("0")
        self.lbl_present.setObjectName("cardValue")
        ly2.addWidget(self.lbl_present)
        self.card_present.setMinimumHeight(100)

        self.card_pct = QFrame()
        self.card_pct.setObjectName("summaryCard")
        ly3 = QVBoxLayout(self.card_pct)
        ly3.addWidget(QLabel("Attendance % Today"))
        self.lbl_pct = QLabel("0%")
        self.lbl_pct.setObjectName("cardValue")
        ly3.addWidget(self.lbl_pct)
        self.card_pct.setMinimumHeight(100)

        cards.addWidget(self.card_total, 0, 0)
        cards.addWidget(self.card_present, 0, 1)
        cards.addWidget(self.card_pct, 0, 2)
        layout.addLayout(cards)
        layout.addStretch()

        self.refresh()

    def refresh(self):
        try:
            total = attendance_service.get_total_students()
            present = attendance_service.get_present_today()
            pct = (present / total * 100) if total else 0
            self.lbl_total.setText(str(total))
            self.lbl_present.setText(str(present))
            self.lbl_pct.setText(f"{pct:.1f}%")
        except Exception as e:
            logger.exception("Stats refresh failed: %s", e)
            self.lbl_total.setText("—")
            self.lbl_present.setText("—")
            self.lbl_pct.setText("—")
