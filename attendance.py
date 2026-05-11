"""
attendance.py - Mark and update student attendance
"""

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import database
import utils


# ── Database helpers ─────────────────────────────────────────────────────────

def _db_mark(student_id: str, date: str, status: str) -> bool:
    """Insert or replace attendance record."""
    conn = database.get_connection()
    try:
        conn.execute(
            """INSERT OR REPLACE INTO attendance (student_id, date, status)
               VALUES (?, ?, ?)""",
            (student_id, date, status)
        )
        conn.commit()
        return True
    except Exception as e:
        messagebox.showerror("DB Error", str(e))
        return False
    finally:
        conn.close()


def _db_load_attendance(date: str):
    """
    Return list of (student_id, name, roll_number, status) for the given date.
    Students without an attendance record get status='Absent' by default.
    """
    conn = database.get_connection()
    rows = conn.execute(
        """SELECT s.student_id, s.name, s.roll_number,
                  COALESCE(a.status, 'Absent') AS status
           FROM students s
           LEFT JOIN attendance a
             ON s.student_id = a.student_id AND a.date = ?
           ORDER BY s.name""",
        (date,)
    ).fetchall()
    conn.close()
    return rows


def _db_save_all(records: list, date: str):
    """Bulk-save attendance for all students for a date."""
    conn = database.get_connection()
    try:
        for (sid, _, _, status) in records:
            conn.execute(
                """INSERT OR REPLACE INTO attendance (student_id, date, status)
                   VALUES (?, ?, ?)""",
                (sid, date, status)
            )
        conn.commit()
        return True
    except Exception as e:
        messagebox.showerror("DB Error", str(e))
        return False
    finally:
        conn.close()


# ── Frame ────────────────────────────────────────────────────────────────────

class AttendanceFrame(tk.Frame):
    """Tab content for marking attendance."""

    def __init__(self, parent):
        super().__init__(parent, bg=utils.BG_LIGHT)
        self._records = []   # [(student_id, name, roll_no, status_var)]
        self._build()
        self._load()

    # ── Build UI ──────────────────────────────────────────────────────────────

    def _build(self):
        # ── Title bar ─────────────────────────────────────────────────────────
        top = tk.Frame(self, bg=utils.BG_LIGHT, pady=10, padx=16)
        top.pack(fill="x")

        tk.Label(top, text="Mark Attendance",
                 font=utils.FONT_TITLE,
                 bg=utils.BG_LIGHT, fg=utils.TEXT_DARK).pack(side="left")

        # Date picker
        date_frame = tk.Frame(top, bg=utils.BG_LIGHT)
        date_frame.pack(side="right", padx=8)

        tk.Label(date_frame, text="📅 Date:",
                 font=utils.FONT_BOLD,
                 bg=utils.BG_LIGHT).pack(side="left")

        # Try tkcalendar; fall back to plain Entry
        try:
            self.date_var = tk.StringVar(value=utils.today_str())
            self.date_picker = DateEntry(
                date_frame,
                textvariable=self.date_var,
                date_pattern="yyyy-mm-dd",
                font=utils.FONT_ENTRY,
                width=12
            )
            self.date_picker.pack(side="left", padx=(6, 0), ipady=4)
        except Exception:
            self.date_var = tk.StringVar(value=utils.today_str())
            tk.Entry(date_frame, textvariable=self.date_var,
                     font=utils.FONT_ENTRY, width=14,
                     bd=1, relief="solid").pack(side="left", padx=(6, 0), ipady=4)

        tk.Button(date_frame, text="Load",
                  font=utils.FONT_BTN,
                  bg=utils.PRIMARY, fg=utils.WHITE,
                  bd=0, padx=10, pady=4,
                  cursor="hand2",
                  command=self._load).pack(side="left", padx=(8, 0))

        # ── Bulk action bar ───────────────────────────────────────────────────
        action_bar = tk.Frame(self, bg=utils.BG_LIGHT, padx=16, pady=4)
        action_bar.pack(fill="x")

        def btn(text, color, cmd):
            tk.Button(action_bar, text=text,
                      font=utils.FONT_BTN,
                      bg=color, fg=utils.WHITE,
                      bd=0, padx=12, pady=6,
                      cursor="hand2", command=cmd).pack(
                side="left", padx=4)

        btn("✅ Mark All Present", utils.SECONDARY, self._mark_all_present)
        btn("❌ Mark All Absent",  utils.DANGER,    self._mark_all_absent)
        btn("💾 Save Attendance",  utils.PRIMARY,   self._save_all)

        # Count labels
        self.summary_lbl = tk.Label(action_bar, text="",
                                    font=utils.FONT_BOLD,
                                    bg=utils.BG_LIGHT, fg=utils.TEXT_DARK)
        self.summary_lbl.pack(side="right", padx=12)

        # ── Scrollable student list ───────────────────────────────────────────
        list_outer = tk.Frame(self, bg=utils.BG_LIGHT, padx=16, pady=8)
        list_outer.pack(fill="both", expand=True)

        # Canvas + scrollbar for scrollable list
        self.canvas = tk.Canvas(list_outer, bg=utils.WHITE,
                                highlightthickness=1,
                                highlightbackground="#ddd")
        vsb = ttk.Scrollbar(list_outer, orient="vertical",
                             command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vsb.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.inner = tk.Frame(self.canvas, bg=utils.WHITE)
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.inner, anchor="nw")

        self.inner.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Column headers
        hdr = tk.Frame(self.inner, bg=utils.PRIMARY)
        hdr.pack(fill="x")
        for text, w in [("Student ID", 120), ("Name", 200),
                        ("Roll No", 100), ("Status", 200)]:
            tk.Label(hdr, text=text, font=utils.FONT_BOLD,
                     bg=utils.PRIMARY, fg=utils.WHITE,
                     width=w // 8, anchor="w").pack(
                side="left", padx=8, pady=6)

        self.rows_frame = tk.Frame(self.inner, bg=utils.WHITE)
        self.rows_frame.pack(fill="both", expand=True)

    # ── Canvas helpers ────────────────────────────────────────────────────────

    def _on_frame_configure(self, _e=None):
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, e):
        self.canvas.itemconfig(self.canvas_window, width=e.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Data load ─────────────────────────────────────────────────────────────

    def _load(self):
        """Load students and existing attendance for the chosen date."""
        date = self.date_var.get().strip()
        if not date:
            messagebox.showwarning("Date", "Please enter a date.")
            return

        # Clear old rows
        for w in self.rows_frame.winfo_children():
            w.destroy()
        self._records = []

        rows = _db_load_attendance(date)
        if not rows:
            tk.Label(self.rows_frame,
                     text="No students found. Add students first.",
                     font=utils.FONT_NORMAL,
                     bg=utils.WHITE, fg="#999").pack(pady=30)
            self._update_summary()
            return

        for i, (sid, name, roll, status) in enumerate(rows):
            bg = "#f9f9f9" if i % 2 else utils.WHITE
            row = tk.Frame(self.rows_frame, bg=bg, pady=4)
            row.pack(fill="x")

            tk.Label(row, text=sid, font=utils.FONT_NORMAL,
                     bg=bg, width=15, anchor="w").pack(side="left", padx=8)
            tk.Label(row, text=name, font=utils.FONT_BOLD,
                     bg=bg, width=25, anchor="w").pack(side="left", padx=4)
            tk.Label(row, text=roll, font=utils.FONT_NORMAL,
                     bg=bg, width=12, anchor="w").pack(side="left", padx=4)

            # Radio buttons
            status_var = tk.StringVar(value=status)
            status_var.trace("w", lambda *_: self._update_summary())

            for val, color in [("Present", utils.SECONDARY),
                                ("Absent", utils.DANGER)]:
                tk.Radiobutton(row, text=val,
                               variable=status_var,
                               value=val,
                               font=utils.FONT_NORMAL,
                               bg=bg,
                               selectcolor=bg,
                               activebackground=bg,
                               fg=color).pack(side="left", padx=8)

            self._records.append((sid, name, roll, status_var))

        self._update_summary()

    # ── Actions ───────────────────────────────────────────────────────────────

    def _mark_all_present(self):
        for (_, _, _, sv) in self._records:
            sv.set("Present")
        self._update_summary()

    def _mark_all_absent(self):
        for (_, _, _, sv) in self._records:
            sv.set("Absent")
        self._update_summary()

    def _update_summary(self):
        total = len(self._records)
        present = sum(1 for (_, _, _, sv) in self._records
                      if sv.get() == "Present")
        self.summary_lbl.config(
            text=f"Present: {present} | Absent: {total - present} | Total: {total}")

    def _save_all(self):
        if not self._records:
            messagebox.showwarning("No Data", "No students to save.")
            return
        date = self.date_var.get().strip()
        flat = [(sid, name, roll, sv.get())
                for (sid, name, roll, sv) in self._records]
        if _db_save_all(flat, date):
            messagebox.showinfo("Saved",
                                f"Attendance saved for {date}.")
