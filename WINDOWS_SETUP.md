# Windows Setup Guide

This guide covers running the Face Attendance System on Windows. The app is developed and tested on macOS but is cross-platform compatible.

---

## Prerequisites

- **Python 3.8+** (3.9 recommended)
- **MySQL Server** (local or remote)
- **Webcam** for face recognition features

---

## Step 1: Clone or Copy the Project

Ensure the project folder is on your Windows machine.

---

## Step 2: Create a Virtual Environment

Open **Command Prompt** or **PowerShell** in the project directory:

```cmd
python -m venv .venv
```

Activate the virtual environment:

- **Command Prompt:**
  ```cmd
  .venv\Scripts\activate.bat
  ```

- **PowerShell:**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```

- **Git Bash:**
  ```bash
  source .venv/Scripts/activate
  ```

> **Note:** If PowerShell execution is restricted, run:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

---

## Step 3: Install Dependencies

### face-recognition / dlib (Windows-specific)

The `face-recognition` library depends on **dlib**, which can be tricky on Windows.

**Option A – Pre-built wheels (recommended)**

```cmd
pip install cmake
pip install dlib
pip install face-recognition
```

Modern dlib versions often provide pre-built wheels; if installation succeeds, you're done.

**Option B – Build tools (if Option A fails)**

1. Install **Visual Studio Build Tools**  
   https://visualstudio.microsoft.com/visual-cpp-build-tools/  
   - Select **"Desktop development with C++"**

2. Install **CMake**  
   https://cmake.org/download/  
   - Add CMake to your system PATH

3. Restart the terminal, then run:

   ```cmd
   pip install cmake
   pip install dlib
   pip install face-recognition
   ```

### Remaining dependencies

```cmd
pip install -r requirements.txt
```

---

## Step 4: Database Configuration

1. Install MySQL Server (or use an existing remote server).

2. Create the database:
   ```sql
   CREATE DATABASE face_attendance;
   ```

3. Copy `.env.example` to `.env`:
   ```cmd
   copy .env.example .env
   ```

4. Edit `.env` with your database settings:
   ```
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=face_attendance
   ```

5. Create the database tables by running the schema:
   ```cmd
   mysql -u root -p < db.sql
   ```
   Or execute `db.sql` in MySQL Workbench / phpMyAdmin. The app also expects a `photo_path` column on `students`; if missing, add it:
   ```sql
   ALTER TABLE students ADD COLUMN photo_path VARCHAR(255);
   ```

---

## Step 5: Register Admin (First-Time Only)

The app requires admin face authentication at startup. Register an admin first:

```cmd
python register_admin.py
```

Follow the prompts to capture your face (press **S** to capture). This stores your face encoding in the database.

---

## Step 6: Run the Application

```cmd
python main.py
```

The app will:
1. Connect to the database
2. Request admin face authentication
3. Open the main dashboard

---

## Troubleshooting

### Camera not detected

- `cv2.VideoCapture(0)` uses the default webcam.
- If it fails, try indices 1 or 2:
  ```python
  self._cap = cv2.VideoCapture(1)  # or 2
  ```
- Ensure no other app is using the webcam.

### dlib / face-recognition installation fails

- Install Visual Studio Build Tools and CMake (see Option B above).
- Use a Python version with pre-built wheels (e.g., 3.9, 3.10).
- Search PyPI for `dlib` wheels for your exact Python version.

### MySQL connection refused

- Confirm MySQL is running (`services.msc` → MySQL).
- Check host, port (default 3306), user, and password in `.env`.
- For remote MySQL, use the server IP in `DB_HOST`.

### OpenCV window (Attendance) not responding

- On some systems, `cv2.waitKey(1)` may need a slightly higher delay.
- Press **Q** in the camera window to stop attendance scanning.

---

## File Paths

The app uses `pathlib.Path` for paths, so Windows backslashes and drive letters are handled correctly. No path changes are required.

---

## Packaging (Optional)

To create a standalone `.exe` for distribution:

```cmd
pip install pyinstaller
pyinstaller --onefile --windowed --name "FaceAttendance" main.py
```

Include any required assets (e.g. `assets/`, `ui/styles.qss`) in the PyInstaller spec or command, and ensure MySQL is accessible from the target machine.
