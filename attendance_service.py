"""
Attendance and student data operations. All SQL preserved from original.
"""
import datetime
import logging
import os
import pickle
from pathlib import Path

import pandas as pd
import mysql.connector

from config import EXPORTS_DIR
from database import get_cursor, commit

logger = logging.getLogger(__name__)


def get_students():
    """Returns list of (student_id, name, photo_path) for dashboard table."""
    cursor = get_cursor()
    cursor.execute("SELECT student_id, name, photo_path FROM students")
    return cursor.fetchall()


def get_students_for_attendance():
    """Returns list of (student_id, name, face_encoding) for face matching."""
    cursor = get_cursor()
    cursor.execute("SELECT student_id, name, face_encoding FROM students")
    return cursor.fetchall()


def get_attendance_records():
    """Returns all attendance rows (student_id, name, date, time)."""
    cursor = get_cursor()
    cursor.execute("SELECT student_id, name, date, time FROM attendance")
    return cursor.fetchall()


def get_attendance_records_filtered(date_from=None, date_to=None, search_text=None):
    """
    Returns attendance rows with optional date range and search.
    Same base query as original; filters applied in Python to preserve table usage.
    """
    cursor = get_cursor()
    cursor.execute("SELECT student_id, name, date, time FROM attendance")
    rows = cursor.fetchall()
    if date_from:
        rows = [r for r in rows if r[2] and r[2] >= date_from]
    if date_to:
        rows = [r for r in rows if r[2] and r[2] <= date_to]
    if search_text:
        t = search_text.strip().lower()
        if t:
            rows = [r for r in rows if (r[0] and t in str(r[0]).lower()) or (r[1] and t in str(r[1]).lower())]
    return rows


def mark_attendance(student_id, name, date, time):
    """
    Insert attendance record. Returns 'marked' or 'already_marked'.
    Prevents duplicate via UNIQUE(student_id, date); duplicate raises IntegrityError.
    """
    cursor = get_cursor()
    try:
        cursor.execute(
            "INSERT INTO attendance (student_id, name, date, time) VALUES (%s,%s,%s,%s)",
            (student_id, name, date, time),
        )
        commit()
        logger.info("Attendance marked: %s (%s)", name, student_id)
        return "marked"
    except mysql.connector.IntegrityError:
        # UNIQUE(student_id, date) violation
        logger.debug("Attendance already marked for %s on %s", student_id, date)
        return "already_marked"
    except Exception as e:
        logger.exception("Failed to mark attendance: %s", e)
        raise


def get_total_students():
    """Count of registered students."""
    cursor = get_cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    return cursor.fetchone()[0]


def get_present_today():
    """Count of distinct students present today."""
    today = datetime.date.today()
    cursor = get_cursor()
    cursor.execute(
        "SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=%s",
        (today,),
    )
    return cursor.fetchone()[0]


def get_today_attendance_rows():
    """Today's attendance records for dashboard table."""
    today = datetime.date.today()
    cursor = get_cursor()
    cursor.execute(
        "SELECT student_id, name, date, time FROM attendance WHERE date=%s ORDER BY time DESC",
        (today,),
    )
    return cursor.fetchall()


def register_student(student_id, name, face_encoding_bytes, photo_path):
    """Insert new student. Same SQL as original."""
    cursor = get_cursor()
    cursor.execute(
        "INSERT INTO students (student_id, name, face_encoding, photo_path) VALUES (%s,%s,%s,%s)",
        (student_id, name, face_encoding_bytes, photo_path),
    )
    commit()
    logger.info("Student registered: %s (%s)", name, student_id)


def export_attendance_excel():
    """Export full attendance to Excel. Same logic as original."""
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    cursor = get_cursor()
    cursor.execute("SELECT student_id, name, date, time FROM attendance")
    rows = cursor.fetchall()
    path = EXPORTS_DIR / "attendance.xlsx"
    pd.DataFrame(rows, columns=["ID", "Name", "Date", "Time"]).to_excel(
        str(path), index=False
    )
    logger.info("Excel exported to %s", path)
    return path
