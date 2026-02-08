#!/bin/bash

echo "=========================================="
echo " Face Recognition Attendance System Setup"
echo "=========================================="

# ---------------- Python version check ----------------
PYTHON=/opt/homebrew/bin/python3.9

if [ ! -x "$PYTHON" ]; then
  echo "❌ Python 3.9 not found at $PYTHON"
  exit 1
fi

echo "✅ Using Python:"
$PYTHON --version

# ---------------- Create venv ----------------
if [ ! -d "venv" ]; then
  echo "📦 Creating virtual environment..."
  $PYTHON -m venv venv
fi

source venv/bin/activate

echo "📦 Upgrading pip..."
pip install --upgrade pip setuptools wheel

# ---------------- Install requirements ----------------
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# ---------------- Install dlib (binary) ----------------
echo "📦 Installing dlib (precompiled)..."
pip install dlib-bin

# ---------------- MySQL Setup ----------------
echo "🗄️ Setting up MySQL database..."

mysql -u root -p <<EOF
CREATE DATABASE IF NOT EXISTS face_attendance;
USE face_attendance;

CREATE TABLE IF NOT EXISTS admins (
  id INT AUTO_INCREMENT PRIMARY KEY,
  face_encoding LONGBLOB NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id VARCHAR(50),
  name VARCHAR(100),
  face_encoding LONGBLOB NOT NULL
);

CREATE TABLE IF NOT EXISTS attendance (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT,
  date DATE,
  time TIME,
  status VARCHAR(20),
  FOREIGN KEY (user_id) REFERENCES users(id)
);
EOF

echo "=========================================="
echo " SETUP COMPLETE ✅"
echo "=========================================="
echo
echo "NEXT STEPS:"
echo "1️⃣ source venv/bin/activate"
echo "2️⃣ python register_admin.py"
echo "3️⃣ python main.py"

