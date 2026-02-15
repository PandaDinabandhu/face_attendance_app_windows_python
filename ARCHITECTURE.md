# Face Attendance System – Architecture & Refactor

## File Structure (Refactored)

```
face_attendance_system/
├── main.py                 # Entry point: splash, logging, login loop, DB error handling
├── config.py               # Config and .env (DB, paths, FACE_RECOGNITION_THRESHOLD=0.48)
├── database.py             # DB connection and cursor (get_connection, get_cursor, commit, close)
├── face_auth.py            # Admin face login (OpenCV window, threshold 0.48 preserved)
├── attendance_service.py  # All attendance/student SQL and export (same queries as original)
├── register_admin.py       # Unchanged: CLI admin registration
├── db.sql                  # Unchanged: schema reference
├── requirements.txt       # + python-dotenv
├── .env.example            # Optional DB credentials
├── assets/
│   └── icon.png            # Optional: app icon (place here)
├── ui/
│   ├── styles.qss         # Modern QSS (sidebar, header, cards, buttons, tables)
│   ├── main_window.py     # Main window: sidebar, header, QStackedWidget, pages
│   └── pages/
│       ├── dashboard_page.py   # Summary cards + today's attendance table + refresh
│       ├── register_page.py    # Student ID/name, capture face, preview, save
│       ├── attendance_page.py # Start/stop attendance, status (Scanning/Marked/Already Marked)
│       ├── attendance_view_page.py # Date filter, search, sortable table, export
│       ├── reports_page.py    # Export Excel
│       └── stats_page.py      # Total / present today / %
├── exports/                # Excel output (created at runtime)
├── photos/                 # Student photos (created at runtime)
└── logs/
    └── app.log             # Application log
```

## What Stayed the Same

- **Recognition threshold**: 0.48 (in `config.FACE_RECOGNITION_THRESHOLD`).
- **Table structure**: No schema changes; same tables and columns.
- **All SQL**: Same queries and logic, moved into `database.py` (connection) and `attendance_service.py` (queries).
- **Face flow**: Admin login and attendance still use OpenCV capture windows; `face_recognition` usage unchanged.
- **Modules**: PyQt5, OpenCV, face_recognition, mysql.connector, pandas, numpy, pickle as before.

## Database Note

The app expects a `photo_path` column on `students` (as in the original). If your schema only has `student_id`, `name`, `face_encoding`, add:

```sql
ALTER TABLE students ADD COLUMN photo_path VARCHAR(255);
```

## Architectural Changes

1. **Layered structure**
   - **config.py**: Central config and .env.
   - **database.py**: Single connection/cursor lifecycle; no SQL here.
   - **face_auth.py**: Admin face verification only.
   - **attendance_service.py**: All student/attendance queries and Excel export.
   - **ui/**: All PyQt5 UI; pages use the services above.

2. **Navigation**
   - One main window with a **sidebar** (Dashboard, Register, Attendance, Attendance View, Reports, Statistics, Logout) and a **header** (app title, admin info).
   - **QStackedWidget** switches between pages; no separate windows for register/view.

3. **Production features**
   - **Logging**: `logging` to `logs/app.log` and console.
   - **.env**: DB credentials via `python-dotenv` and `config.DB_CONFIG`.
   - **Splash**: Shown during startup and admin verification.
   - **Graceful shutdown**: Camera released and DB connection closed on exit/logout.
   - **Error handling**: DB connection and other failures surface via QMessageBox; no bare `except`.

4. **UX**
   - Logout confirmation dialog.
   - Keyboard shortcut: **F5** (or Refresh) refreshes dashboard/view/stats.
   - Styling via **ui/styles.qss** (typography, spacing, primary/danger/success buttons, table hover/alternating rows).
   - Optional **assets/icon.png** for window icon.

## Running

```bash
source venv/bin/activate   # if using venv
python main.py
```

First run: register admin with `python register_admin.py` if not already done.
