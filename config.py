"""
Application configuration.
Loads from environment variables with fallbacks for local development.
"""
import os
from pathlib import Path

# Load .env if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Paths
BASE_DIR = Path(__file__).resolve().parent
EXPORTS_DIR = BASE_DIR / "exports"
PHOTOS_DIR = BASE_DIR / "photos"
LOGS_DIR = BASE_DIR / "logs"

# Database (from .env or defaults)
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "face_attendance"),
}

# Face recognition threshold - DO NOT CHANGE (preserved from original)
FACE_RECOGNITION_THRESHOLD = 0.48

# App
APP_NAME = "Face Attendance System"
APP_VERSION = "2.0.0"
# Brand name for sidebar logo area (colourful branding)
BRAND_NAME = "AttendPro"
# Display name for content area header
DISPLAY_NAME = "FaceREC+"
