"""
Take attendance: OpenCV window, real-time status (Scanning / Marked / Already Marked).
"""
import datetime
import logging
import pickle

import cv2
import face_recognition
import numpy as np
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox
from PyQt5.QtCore import QTimer

import attendance_service
from config import FACE_RECOGNITION_THRESHOLD

logger = logging.getLogger(__name__)


class AttendancePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("attendancePage")
        self._cap = None
        self._students = []
        self._encs = []
        self._ids = []
        self._names = []
        self._running = False
        self._status_callback = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel("Take Attendance")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        subtitle = QLabel("Click Start to open camera. Face the camera to mark attendance. Press Q in camera window to stop.")
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setProperty("status", "scanning")
        self.status_label.setStyleSheet("")  # let QSS handle when we set status
        self._update_status_style("idle")
        layout.addWidget(self.status_label)

        self.btn_start = QPushButton("Start Attendance")
        self.btn_start.setObjectName("primaryButton")
        self.btn_start.clicked.connect(self._toggle_attendance)
        layout.addWidget(self.btn_start)

        layout.addStretch()

    def _update_status_style(self, status):
        """status: idle, scanning, marked, already_marked"""
        self.status_label.setProperty("status", status)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        if status == "idle":
            self.status_label.setText("Ready. Click Start to begin.")
        elif status == "scanning":
            self.status_label.setText("Scanning...")
        elif status == "marked":
            self.status_label.setText("Attendance Marked")
        elif status == "already_marked":
            self.status_label.setText("Already Marked")

    def _set_status_text(self, text, status="scanning"):
        self.status_label.setText(text)
        self.status_label.setProperty("status", status)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)

    def _reset_status_to_scanning(self):
        if self._running:
            self._set_status_text("Scanning...", "scanning")

    def _toggle_attendance(self):
        if self._running:
            self._stop()
            return
        self._start()

    def _start(self):
        students = attendance_service.get_students_for_attendance()
        if not students:
            QMessageBox.warning(self, "No Students", "Register students first.")
            return

        self._students = students
        self._encs = [pickle.loads(s[2]) for s in students]
        self._ids = [s[0] for s in students]
        self._names = [s[1] for s in students]

        self._cap = cv2.VideoCapture(0)
        if not self._cap.isOpened():
            QMessageBox.critical(self, "Error", "Could not open camera.")
            return

        self._running = True
        self.btn_start.setText("Stop Attendance (Q in camera)")
        self._update_status_style("scanning")
        self._set_status_text("Scanning...", "scanning")
        QTimer.singleShot(0, self._process_frame)

    def _process_frame(self):
        if not self._running or self._cap is None or not self._cap.isOpened():
            return
        ret, frame = self._cap.read()
        if not ret:
            QTimer.singleShot(30, self._process_frame)
            return

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb)
        # Draw bright green bounding boxes around detected faces
        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        faces = face_recognition.face_encodings(rgb, face_locations)
        cv2.imshow("Attendance (Press Q)", frame)

        for face in faces:
            distances = face_recognition.face_distance(self._encs, face)
            idx = int(np.argmin(distances))
            if distances[idx] <= FACE_RECOGNITION_THRESHOLD:
                today = datetime.date.today()
                now = datetime.datetime.now().time()
                result = attendance_service.mark_attendance(
                    self._ids[idx], self._names[idx], today, now
                )
                if result == "marked":
                    self._set_status_text(f"Attendance Marked: {self._names[idx]}", "marked")
                else:
                    self._set_status_text(f"Already Marked: {self._names[idx]}", "already_marked")
                # Reset to scanning after a short delay
                QTimer.singleShot(1500, self._reset_status_to_scanning)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            self._stop()
            return
        QTimer.singleShot(30, self._process_frame)

    def _stop(self):
        self._running = False
        if self._cap is not None:
            try:
                self._cap.release()
            except Exception:
                pass
            self._cap = None
        cv2.destroyAllWindows()
        self.btn_start.setText("Start Attendance")
        self._update_status_style("idle")
        if hasattr(self.window(), "on_attendance_updated"):
            self.window().on_attendance_updated()
