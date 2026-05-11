"""
dashboard.py - Main dashboard with summary statistics cards
"""

import tkinter as tk
from tkinter import ttk
import database
import utils


def _db_stats():
    """Fetch dashboard stats from the database."""
    conn = database.get_connection()
    today = utils.today_str()

    total_students = conn.execute(
        "SELECT COUNT(*) FROM students").fetchone()[0]

    today_present = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE date=? AND status='Present'",
        (today,)).fetchone()[0]

    today_absent = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE date=? AND status='Absent'",
        (today,)).fetchone()[0]

    # Overall average percentage
    row = conn.execute(
        """SELECT COUNT(*) AS total,
                  SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) AS present
           FROM attendance"""
    ).fetchone()
    avg_pct = utils.attendance_percentage(row["present"] or 0,
                                          row["total"] or 0)

    defaulters = conn.execute(
        """SELECT COUNT(*) FROM (
               SELECT student_id,
                      SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END)*100.0/COUNT(*) AS pct
               FROM attendance GROUP BY student_id
           ) WHERE pct < 75"""
    ).fetchone()[0]

    conn.close()
    return {
        "total_students": total_students,
        "today_present":  today_present,
        "today_absent":   today_absent,
        "avg_pct":        avg_pct,
        "defaulters":     defaulters,
        "date":           today,
    }


class DashboardFrame(tk.Frame):
    """Home dashboard tab."""

    def __init__(self, parent):
        super().__init__(parent, bg=utils.BG_LIGHT)
        self._build()
        self.refresh()

    def refresh(self):
        stats = _db_stats()

        self.stat_total.config(text=str(stats["total_students"]))
        self.stat_present.config(text=str(stats["today_present"]))
        self.stat_absent.config(text=str(stats["today_absent"]))
        self.stat_avg.config(text=f"{stats['avg_pct']}%")
        self.stat_def.config(text=str(stats["defaulters"]))
        self.date_lbl.config(text=f"📅 Today: {stats['date']}")

    def _build(self):
        # ── Header ────────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=utils.PRIMARY, height=90, padx=24)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        tk.Label(hdr, text="🎓  Attendance Management System",
                 font=("Segoe UI", 20, "bold"),
                 bg=utils.PRIMARY, fg=utils.WHITE).pack(
            side="left", pady=20)

        self.date_lbl = tk.Label(hdr, text="",
                                 font=utils.FONT_BOLD,
                                 bg=utils.PRIMARY, fg=utils.WHITE)
        self.date_lbl.pack(side="right", pady=20)

        # ── Cards row ─────────────────────────────────────────────────────────
        cards_frame = tk.Frame(self, bg=utils.BG_LIGHT,
                               padx=24, pady=20)
        cards_frame.pack(fill="x")

        card_data = [
            ("👥 Total Students", "stat_total",   "#1a73e8", "All registered"),
            ("✅ Present Today",  "stat_present", "#34a853", "Marked today"),
            ("❌ Absent Today",   "stat_absent",  "#ea4335", "Marked today"),
            ("📈 Avg Attendance", "stat_avg",     "#9c27b0", "Overall %"),
            ("⚠️  Defaulters",    "stat_def",     "#ff6f00", "Below 75%"),
        ]

        for i, (title, attr, color, sub) in enumerate(card_data):
            card = tk.Frame(cards_frame, bg=utils.WHITE,
                            bd=0, padx=16, pady=16,
                            highlightthickness=1,
                            highlightbackground="#e0e0e0")
            card.grid(row=0, column=i, padx=8, pady=4,
                      sticky="ew")
            cards_frame.grid_columnconfigure(i, weight=1)

            # Accent stripe
            stripe = tk.Frame(card, bg=color, height=4)
            stripe.pack(fill="x")

            # Value
            val_lbl = tk.Label(card, text="–",
                               font=("Segoe UI", 28, "bold"),
                               bg=utils.WHITE, fg=color)
            val_lbl.pack(pady=(8, 0))
            setattr(self, attr, val_lbl)

            tk.Label(card, text=title,
                     font=utils.FONT_BOLD,
                     bg=utils.WHITE, fg=utils.TEXT_DARK).pack()
            tk.Label(card, text=sub,
                     font=utils.FONT_SMALL,
                     bg=utils.WHITE, fg="#999").pack(pady=(0, 4))

        # ── Welcome / Info section ────────────────────────────────────────────
        info = tk.Frame(self, bg=utils.WHITE,
                        padx=24, pady=20,
                        highlightthickness=1,
                        highlightbackground="#e0e0e0")
        info.pack(fill="both", expand=True, padx=24, pady=12)

        tk.Label(info, text="Welcome to the Attendance Management System",
                 font=utils.FONT_H2,
                 bg=utils.WHITE, fg=utils.TEXT_DARK).pack(
            anchor="w", pady=(0, 10))

        tips = [
            "➡  Use the  Students  tab to add, edit, or delete students.",
            "➡  Use the  Mark Attendance  tab to record daily attendance.",
            "➡  Use the  Reports  tab to view statistics and charts.",
            "➡  Use the  Export  tab to download attendance data as CSV.",
            "➡  Students below 75% attendance are flagged as Defaulters.",
        ]
        for tip in tips:
            tk.Label(info, text=tip,
                     font=utils.FONT_NORMAL,
                     bg=utils.WHITE, fg="#444",
                     anchor="w").pack(fill="x", pady=2)

        tk.Button(info, text="🔄  Refresh Dashboard",
                  font=utils.FONT_BTN,
                  bg=utils.PRIMARY, fg=utils.WHITE,
                  bd=0, padx=16, pady=8,
                  cursor="hand2",
                  command=self.refresh).pack(
            anchor="w", pady=(16, 0))
