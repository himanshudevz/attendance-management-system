"""
database.py - Database initialization and connection management
Attendance Management System
"""

import sqlite3
import hashlib
import os


DB_NAME = "attendance.db"


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # allows column access by name
    return conn


def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def initialize_database():
    """
    Create all required tables and insert default admin.
    Called once at application startup.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # --- Create students table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id    TEXT UNIQUE NOT NULL,
            name          TEXT NOT NULL,
            roll_number   TEXT UNIQUE NOT NULL,
            branch        TEXT,
            semester      TEXT,
            section       TEXT,
            email         TEXT,
            phone         TEXT
        )
    """)

    # --- Create attendance table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            date       TEXT NOT NULL,
            status     TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
            UNIQUE(student_id, date),
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        )
    """)

    # --- Create admin table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    """)

    # --- Insert default admin if not exists ---
    cursor.execute("SELECT COUNT(*) FROM admin WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            ("admin", hash_password("admin123"))
        )

    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully.")


def verify_admin(username, password):
    """Return True if username/password match an admin record."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT password FROM admin WHERE username = ?", (username,)
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return row["password"] == hash_password(password)
    return False
