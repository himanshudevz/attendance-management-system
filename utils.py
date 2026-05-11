"""
utils.py - Shared utility functions and constants
Attendance Management System
"""

import re
from datetime import date

# ── Colour palette ──────────────────────────────────────────────────────────
PRIMARY    = "#1a73e8"   # Blue
SECONDARY  = "#34a853"   # Green
DANGER     = "#ea4335"   # Red
WARNING    = "#fbbc04"   # Yellow
BG_DARK    = "#1e1e2e"   # Dark sidebar
BG_LIGHT   = "#f5f5f5"   # Main background
WHITE      = "#ffffff"
TEXT_DARK  = "#202124"
TEXT_LIGHT = "#ffffff"
HOVER      = "#1557b0"
CARD_BG    = "#ffffff"

# ── Font definitions ─────────────────────────────────────────────────────────
FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_H2     = ("Segoe UI", 14, "bold")
FONT_NORMAL = ("Segoe UI", 11)
FONT_SMALL  = ("Segoe UI", 9)
FONT_BOLD   = ("Segoe UI", 11, "bold")
FONT_BTN    = ("Segoe UI", 10, "bold")
FONT_ENTRY  = ("Segoe UI", 11)

# ── Branch / Semester options ────────────────────────────────────────────────
BRANCHES   = ["CSE", "ECE", "ME", "CE", "EE", "IT", "Other"]
SEMESTERS  = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"]
SECTIONS   = ["A", "B", "C", "D"]
STATUSES   = ["Present", "Absent"]


def today_str():
    """Return today's date as YYYY-MM-DD."""
    return date.today().isoformat()


def validate_email(email):
    """Return True if email looks valid."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """Return True if phone is 10 digits."""
    return re.fullmatch(r"\d{10}", phone) is not None


def validate_not_empty(*fields):
    """Return True if all fields are non-empty strings."""
    return all(str(f).strip() for f in fields)


def attendance_percentage(present, total):
    """Return attendance percentage rounded to 2 dp, or 0 if total is 0."""
    if total == 0:
        return 0.0
    return round((present / total) * 100, 2)
