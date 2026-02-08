import sys, cv2, pickle, datetime, os
import face_recognition
import mysql.connector
import pandas as pd
import numpy as np

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QLineEdit,
    QMessageBox, QTableWidget, QTableWidgetItem
)

# ================= DATABASE =================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="face_attendance"
)
cursor = db.cursor()

# ================= ADMIN LOGIN =================
def admin_face_login():
    cursor.execute("SELECT face_encoding FROM admins LIMIT 1")
    row = cursor.fetchone()
    if not row:
        QMessageBox.critical(None, "Error", "Admin not registered")
        return False

    admin_encoding = pickle.loads(row[0])
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        encs = face_recognition.face_encodings(rgb)

        cv2.imshow("Admin Face Login (Press Q)", frame)

        if len(encs) == 1:
            dist = face_recognition.face_distance([admin_encoding], encs[0])[0]
            if dist <= 0.48:
                cap.release()
                cv2.destroyAllWindows()
                return True

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return False

# ================= DASHBOARD =================
class Dashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Dashboard")
        self.resize(800, 500)

        # Buttons
        btn_register = QPushButton("Register Student")
        btn_attendance = QPushButton("Take Attendance")
        btn_view = QPushButton("View Attendance")
        btn_export = QPushButton("Export Excel")
        btn_stats = QPushButton("Statistics")
        btn_logout = QPushButton("Logout")

        btn_register.clicked.connect(self.open_register)
        btn_attendance.clicked.connect(self.take_attendance)
        btn_view.clicked.connect(self.view_attendance)
        btn_export.clicked.connect(self.export_excel)
        btn_stats.clicked.connect(self.show_stats)
        btn_logout.clicked.connect(self.logout)

        btn_layout = QHBoxLayout()
        for b in [btn_register, btn_attendance, btn_view,
                  btn_export, btn_stats, btn_logout]:
            btn_layout.addWidget(b)

        # Student table
        self.student_table = QTableWidget()
        self.student_table.setColumnCount(3)
        self.student_table.setHorizontalHeaderLabels(
            ["Student ID", "Name", "Photo Path"]
        )

        self.load_students()

        main_layout = QVBoxLayout()
        main_layout.addLayout(btn_layout)
        main_layout.addWidget(QLabel("Registered Students"))
        main_layout.addWidget(self.student_table)
        self.setLayout(main_layout)

    def load_students(self):
        cursor.execute("SELECT student_id, name, photo_path FROM students")
        students = cursor.fetchall()

        self.student_table.setRowCount(len(students))
        for i, row in enumerate(students):
            for j, val in enumerate(row):
                self.student_table.setItem(i, j, QTableWidgetItem(str(val)))

    def open_register(self):
        self.reg = StudentRegister(self)
        self.reg.show()

    def take_attendance(self):
        cursor.execute("SELECT student_id, name, face_encoding FROM students")
        students = cursor.fetchall()
        if not students:
            QMessageBox.warning(self, "No Students", "Register students first")
            return

        encs = [pickle.loads(s[2]) for s in students]
        ids = [s[0] for s in students]
        names = [s[1] for s in students]

        cap = cv2.VideoCapture(0)
        today = datetime.date.today()
        now = datetime.datetime.now().time()

        while True:
            ret, frame = cap.read()
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            faces = face_recognition.face_encodings(rgb)

            cv2.imshow("Attendance (Press Q)", frame)

            for face in faces:
                distances = face_recognition.face_distance(encs, face)
                idx = np.argmin(distances)

                if distances[idx] <= 0.48:
                    try:
                        cursor.execute(
                            "INSERT INTO attendance (student_id, name, date, time) VALUES (%s,%s,%s,%s)",
                            (ids[idx], names[idx], today, now)
                        )
                        db.commit()
                        print("Marked:", names[idx])
                    except:
                        pass

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

    def view_attendance(self):
        self.view = AttendanceView()
        self.view.show()

    def export_excel(self):
        os.makedirs("exports", exist_ok=True)
        cursor.execute("SELECT student_id, name, date, time FROM attendance")
        rows = cursor.fetchall()
        pd.DataFrame(rows, columns=["ID", "Name", "Date", "Time"]) \
          .to_excel("exports/attendance.xlsx", index=False)
        QMessageBox.information(self, "Done", "Excel exported")

    def show_stats(self):
        today = datetime.date.today()
        cursor.execute("SELECT COUNT(*) FROM students")
        total = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=%s",
            (today,)
        )
        present = cursor.fetchone()[0]

        QMessageBox.information(
            self, "Statistics",
            f"Total Students: {total}\nPresent Today: {present}"
        )

    def logout(self):
        self.close()
        main()

# ================= STUDENT REGISTER =================
class StudentRegister(QWidget):
    def __init__(self, dashboard):
        super().__init__()
        self.dashboard = dashboard
        self.setWindowTitle("Register Student")

        self.sid = QLineEdit()
        self.name = QLineEdit()
        btn = QPushButton("Capture Face")

        btn.clicked.connect(self.capture)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Student ID"))
        layout.addWidget(self.sid)
        layout.addWidget(QLabel("Name"))
        layout.addWidget(self.name)
        layout.addWidget(btn)
        self.setLayout(layout)

    def capture(self):
        cap = cv2.VideoCapture(0)
        os.makedirs("photos", exist_ok=True)

        while True:
            ret, frame = cap.read()
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            encs = face_recognition.face_encodings(rgb)

            cv2.imshow("Press S to Save", frame)

            if len(encs) == 1 and cv2.waitKey(1) & 0xFF == ord('s'):
                photo = f"photos/{self.sid.text()}.jpg"
                cv2.imwrite(photo, frame)

                cursor.execute(
                    "INSERT INTO students (student_id, name, face_encoding, photo_path) VALUES (%s,%s,%s,%s)",
                    (self.sid.text(), self.name.text(),
                     pickle.dumps(encs[0]), photo)
                )
                db.commit()

                QMessageBox.information(self, "Saved", "Student Registered")
                self.dashboard.load_students()
                break

        cap.release()
        cv2.destroyAllWindows()
        self.close()

# ================= ATTENDANCE VIEW =================
class AttendanceView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Attendance Records")

        table = QTableWidget()
        cursor.execute("SELECT student_id, name, date, time FROM attendance")
        rows = cursor.fetchall()

        table.setRowCount(len(rows))
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["ID", "Name", "Date", "Time"])

        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                table.setItem(i, j, QTableWidgetItem(str(val)))

        layout = QVBoxLayout()
        layout.addWidget(table)
        self.setLayout(layout)

# ================= MAIN =================
def main():
    if admin_face_login():
        d = Dashboard()
        d.show()
        sys.exit(app.exec_())
    else:
        QMessageBox.warning(None, "Denied", "Admin not recognized")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main()

