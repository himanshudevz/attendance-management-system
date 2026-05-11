"""
export.py - Export attendance data to CSV
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
import database
import utils


def _db_full_report():
    """Fetch complete attendance report for export."""
    conn = database.get_connection()
    rows = conn.execute(
        """SELECT s.student_id, s.name, s.roll_number, s.branch,
                  s.semester, s.section,
                  COUNT(a.id)                                         AS total,
                  SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS present,
                  SUM(CASE WHEN a.status='Absent'  THEN 1 ELSE 0 END) AS absent
           FROM students s
           LEFT JOIN attendance a ON s.student_id = a.student_id
           GROUP BY s.student_id
           ORDER BY s.name"""
    ).fetchall()
    conn.close()
    return rows


def _db_detail_report():
    """Fetch date-wise attendance for each student."""
    conn = database.get_connection()
    rows = conn.execute(
        """SELECT a.date, s.student_id, s.name, s.roll_number,
                  a.status
           FROM attendance a
           JOIN students s ON a.student_id = s.student_id
           ORDER BY a.date, s.name"""
    ).fetchall()
    conn.close()
    return rows


class ExportFrame(tk.Frame):
    """Tab content for exporting reports."""

    def __init__(self, parent):
        super().__init__(parent, bg=utils.BG_LIGHT)
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=utils.BG_LIGHT, pady=10, padx=16)
        top.pack(fill="x")

        tk.Label(top, text="Export Reports",
                 font=utils.FONT_TITLE,
                 bg=utils.BG_LIGHT, fg=utils.TEXT_DARK).pack(side="left")

        # ── Export cards ──────────────────────────────────────────────────────
        cards = tk.Frame(self, bg=utils.BG_LIGHT, padx=16, pady=20)
        cards.pack(fill="x")

        self._export_card(
            cards,
            title="📊 Summary Report",
            desc=("Export a one-row-per-student summary with total classes,\n"
                  "present count, absent count, and attendance percentage."),
            btn_text="Export Summary CSV",
            color=utils.PRIMARY,
            command=self._export_summary
        ).grid(row=0, column=0, padx=10, pady=8, sticky="ew")

        self._export_card(
            cards,
            title="📋 Detailed Report",
            desc=("Export date-wise attendance records for all students.\n"
                  "One row per student per attendance date."),
            btn_text="Export Detail CSV",
            color=utils.SECONDARY,
            command=self._export_detail
        ).grid(row=0, column=1, padx=10, pady=8, sticky="ew")

        self._export_card(
            cards,
            title="⚠️ Defaulters Report",
            desc=("Export only students whose attendance is\n"
                  "below 75% (defaulters list)."),
            btn_text="Export Defaulters CSV",
            color=utils.DANGER,
            command=self._export_defaulters
        ).grid(row=0, column=2, padx=10, pady=8, sticky="ew")

        for i in range(3):
            cards.grid_columnconfigure(i, weight=1)

        # ── Status log ────────────────────────────────────────────────────────
        log_frame = tk.Frame(self, bg=utils.BG_LIGHT, padx=16)
        log_frame.pack(fill="both", expand=True)

        tk.Label(log_frame, text="Export Log",
                 font=utils.FONT_H2,
                 bg=utils.BG_LIGHT, fg=utils.TEXT_DARK).pack(
            anchor="w", pady=(8, 4))

        self.log = tk.Text(log_frame, height=10,
                           font=utils.FONT_SMALL,
                           bg=utils.WHITE, fg=utils.TEXT_DARK,
                           bd=1, relief="solid",
                           state="disabled")
        self.log.pack(fill="both", expand=True)

    # ── Helper: build a card widget ───────────────────────────────────────────

    def _export_card(self, parent, title, desc, btn_text, color, command):
        card = tk.Frame(parent, bg=utils.WHITE,
                        highlightthickness=1,
                        highlightbackground="#e0e0e0",
                        padx=20, pady=20)

        stripe = tk.Frame(card, bg=color, height=4)
        stripe.pack(fill="x")

        tk.Label(card, text=title, font=utils.FONT_H2,
                 bg=utils.WHITE, fg=utils.TEXT_DARK).pack(
            anchor="w", pady=(10, 6))

        tk.Label(card, text=desc, font=utils.FONT_SMALL,
                 bg=utils.WHITE, fg="#666",
                 justify="left").pack(anchor="w", pady=(0, 14))

        tk.Button(card, text=btn_text,
                  font=utils.FONT_BTN,
                  bg=color, fg=utils.WHITE,
                  bd=0, padx=12, pady=7,
                  cursor="hand2",
                  command=command).pack(anchor="w")
        return card

    # ── Log helper ────────────────────────────────────────────────────────────

    def _log(self, msg):
        self.log.config(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    # ── Export actions ────────────────────────────────────────────────────────

    def _choose_path(self, default_name):
        """Open save-file dialog and return chosen path (or None)."""
        os.makedirs("exports", exist_ok=True)
        path = filedialog.asksaveasfilename(
            initialdir="exports",
            initialfile=default_name,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        return path or None

    def _export_summary(self):
        path = self._choose_path("summary_report.csv")
        if not path:
            return
        rows = _db_full_report()
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Student ID", "Name", "Roll No", "Branch",
                             "Semester", "Section", "Total Classes",
                             "Present", "Absent", "Percentage"])
            for r in rows:
                total   = r["total"] or 0
                present = r["present"] or 0
                absent  = r["absent"] or 0
                pct     = utils.attendance_percentage(present, total)
                writer.writerow([r["student_id"], r["name"],
                                 r["roll_number"], r["branch"],
                                 r["semester"], r["section"],
                                 total, present, absent, f"{pct}%"])
        self._log(f"✅ Summary exported → {path}  ({len(rows)} rows)")
        messagebox.showinfo("Exported",
                            f"Summary report saved to:\n{path}")

    def _export_detail(self):
        path = self._choose_path("detailed_report.csv")
        if not path:
            return
        rows = _db_detail_report()
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Student ID", "Name",
                             "Roll No", "Status"])
            for r in rows:
                writer.writerow([r["date"], r["student_id"],
                                 r["name"], r["roll_number"],
                                 r["status"]])
        self._log(f"✅ Detailed report exported → {path}  ({len(rows)} rows)")
        messagebox.showinfo("Exported",
                            f"Detailed report saved to:\n{path}")

    def _export_defaulters(self):
        path = self._choose_path("defaulters_report.csv")
        if not path:
            return
        rows = _db_full_report()
        defaulters = []
        for r in rows:
            total   = r["total"] or 0
            present = r["present"] or 0
            pct     = utils.attendance_percentage(present, total)
            if pct < 75:
                defaulters.append((r["student_id"], r["name"],
                                   r["roll_number"], r["branch"],
                                   r["semester"], r["section"],
                                   total, present, pct))
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Student ID", "Name", "Roll No", "Branch",
                             "Semester", "Section",
                             "Total Classes", "Present", "Percentage"])
            for row in defaulters:
                writer.writerow(list(row[:-1]) + [f"{row[-1]}%"])

        self._log(
            f"✅ Defaulters exported → {path}  ({len(defaulters)} students)")
        messagebox.showinfo("Exported",
                            f"Defaulters report saved to:\n{path}")
