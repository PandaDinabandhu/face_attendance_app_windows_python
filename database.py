"""
Database layer. All SQL and connection logic preserved from original.
"""
import logging
import mysql.connector
from mysql.connector import Error as MySQLError

from config import DB_CONFIG  # DB_CONFIG = {"host": "...", "user": "...", "password": "...", "database": "..."}

logger = logging.getLogger(__name__)

_connection = None
_cursor = None


def get_connection():
    """Get or create database connection."""
    global _connection, _cursor
    if _connection is None or not _connection.is_connected():
        try:
            _connection = mysql.connector.connect(**DB_CONFIG)
            _cursor = _connection.cursor()
            logger.info("Database connected successfully")
        except MySQLError as e:
            logger.exception("Database connection failed: %s", e)
            raise
    return _connection


def get_cursor():
    """Get database cursor. Ensures connection is alive."""
    global _connection, _cursor
    if _connection is None or not _connection.is_connected():
        get_connection()
    if _cursor is None:
        _cursor = _connection.cursor()
    return _cursor


def commit():
    """Commit current transaction."""
    global _connection
    if _connection and _connection.is_connected():
        _connection.commit()


def close():
    """Close database connection gracefully."""
    global _connection, _cursor
    try:
        if _cursor:
            _cursor.close()
            _cursor = None
        if _connection and _connection.is_connected():
            _connection.close()
        _connection = None
        logger.info("Database connection closed")
    except Exception as e:
        logger.warning("Error closing database: %s", e)
