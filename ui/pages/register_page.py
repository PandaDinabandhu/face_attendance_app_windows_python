"""
Student registration: capture face, validate, preview, encoding feedback.
"""
import logging
import pickle
from pathlib import Path

import cv2
import face_recognition
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QFrame, QSizePolicy, QScrollArea, QGridLayout,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QImage

import attendance_service
from config import PHOTOS_DIR

logger = logging.getLogger(__name__)


class RegisterPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("registerPage")
        self._captured_frame = None
        self._encoding = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(24)

        title = QLabel("Register Student")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        subtitle = QLabel("Enter details and capture your face. Ensure exactly one face is visible in good lighting.")
        subtitle.setObjectName("pageSubtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        # Two-column: form card (left) + preview card (right)
        content = QHBoxLayout()
        content.setSpacing(24)

        # Left: form card
        form_card = QFrame()
        form_card.setObjectName("registerCard")
        form_card.setStyleSheet("""
            QFrame#registerCard {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 24px;
            }
            QFrame#registerCard QLabel { color: #334155; }
        """)
        form_card.setMinimumWidth(320)
        form_card.setMaximumWidth(420)
        form_layout = QVBoxLayout(form_card)
        form_layout.setSpacing(16)

        form_layout.addWidget(QLabel("Student ID"))
        self.sid_edit = QLineEdit()
        self.sid_edit.setPlaceholderText("e.g. STU001")
        self.sid_edit.setMinimumWidth(260)
        self.sid_edit.setMinimumHeight(44)
        form_layout.addWidget(self.sid_edit)

        form_layout.addWidget(QLabel("Full name"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter full name")
        self.name_edit.setMinimumWidth(260)
        self.name_edit.setMinimumHeight(44)
        form_layout.addWidget(self.name_edit)

        btn_capture = QPushButton("  Capture Face")
        btn_capture.setObjectName("primaryButton")
        btn_capture.setMinimumHeight(44)
        btn_capture.clicked.connect(self._on_capture)
        form_layout.addWidget(btn_capture)

        form_layout.addStretch()
        content.addWidget(form_card)

        # Right: preview card
        preview_card = QFrame()
        preview_card.setObjectName("previewCard")
        preview_card.setStyleSheet("""
            QFrame#previewCard {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 24px;
            }
        """)
        preview_card.setMinimumWidth(320)
        preview_card.setMaximumWidth(380)
        preview_layout = QVBoxLayout(preview_card)
        preview_layout.setAlignment(Qt.AlignCenter)
        preview_layout.setSpacing(16)

        preview_title = QLabel("Face preview")
        preview_title.setStyleSheet("font-weight: 600; color: #475569; font-size: 13px;")
        preview_layout.addWidget(preview_title, 0, Qt.AlignCenter)

        self.preview_label = QLabel()
        self.preview_label.setMinimumSize(240, 240)
        self.preview_label.setMaximumSize(280, 280)
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setStyleSheet(
            "background-color: #e2e8f0; border-radius: 12px; color: #64748b; font-size: 14px;"
        )
        self.preview_label.setText("No preview\n\nCapture a face to see it here")
        self.preview_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        preview_layout.addWidget(self.preview_label, 0, Qt.AlignCenter)

        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("color: #64748b; font-size: 12px; padding: 4px;")
        preview_layout.addWidget(self.status_label, 0, Qt.AlignCenter)

        btn_save = QPushButton("  Save Student")
        btn_save.setObjectName("successButton")
        btn_save.setMinimumHeight(44)
        btn_save.clicked.connect(self._on_save)
        preview_layout.addWidget(btn_save)

        content.addWidget(preview_card)
        layout.addLayout(content)

    def _on_capture(self):
        sid = self.sid_edit.text().strip()
        name = self.name_edit.text().strip()
        if not sid or not name:
            QMessageBox.warning(self, "Validation", "Please enter Student ID and Full name.")
            return

        PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
        cap = cv2.VideoCapture(0)
        self.status_label.setText("Position face in frame. Press S to save.")

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    continue
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                encs = face_recognition.face_encodings(rgb)
                cv2.imshow("Press S to Save", frame)

                if len(encs) == 1 and cv2.waitKey(1) & 0xFF == ord("s"):
                    photo_path = PHOTOS_DIR / f"{sid}.jpg"
                    cv2.imwrite(str(photo_path), frame)
                    self._captured_frame = frame
                    self._encoding = encs[0]
                    self._show_preview(frame)
                    self.status_label.setText("Face captured. Click 'Save Student' to register.")
                    break
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()

    def _show_preview(self, frame):
        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qimg = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
        pix = QPixmap.fromImage(qimg).scaled(260, 260, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.preview_label.setPixmap(pix)
        self.preview_label.setText("")

    def _on_save(self):
        sid = self.sid_edit.text().strip()
        name = self.name_edit.text().strip()
        if not sid or not name:
            QMessageBox.warning(self, "Validation", "Please enter Student ID and Full name.")
            return
        if self._encoding is None:
            QMessageBox.warning(self, "Validation", "Please capture face first.")
            return

        try:
            photo_path = str(PHOTOS_DIR / f"{sid}.jpg")
            if not Path(photo_path).exists():
                QMessageBox.warning(self, "Error", "Photo file not found. Capture again.")
                return
            attendance_service.register_student(
                sid, name, pickle.dumps(self._encoding), photo_path
            )
            QMessageBox.information(self, "Success", "Student registered successfully.")
            self._encoding = None
            self._captured_frame = None
            self.preview_label.clear()
            self.preview_label.setText("No preview\n\nCapture a face to see it here")
            self.sid_edit.clear()
            self.name_edit.clear()
            self.status_label.setText("")
            if hasattr(self.window(), "on_student_registered"):
                self.window().on_student_registered()
        except Exception as e:
            logger.exception("Register failed: %s", e)
            QMessageBox.critical(self, "Error", f"Registration failed: {e}")
