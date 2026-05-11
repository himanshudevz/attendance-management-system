"""
reports.py - Attendance reports, statistics, and charts
"""

import tkinter as tk
from tkinter import ttk, messagebox
import database
import utils


# ── Database helpers ─────────────────────────────────────────────────────────

def _db_report_data():
    """
    Return per-student attendance summary.
    Result: list of (student_id, name, roll, total, present, percentage)
    """
    conn = database.get_connection()
    rows = conn.execute(
        """SELECT s.student_id, s.name, s.roll_number,
                  COUNT(a.id)                               AS total,
                  SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS present
           FROM students s
           LEFT JOIN attendance a ON s.student_id = a.student_id
           GROUP BY s.student_id
           ORDER BY s.name"""
    ).fetchall()
    conn.close()
    result = []
    for r in rows:
        pct = utils.attendance_percentage(r["present"] or 0, r["total"] or 0)
        result.append((r["student_id"], r["name"], r["roll_number"],
                       r["total"] or 0, r["present"] or 0, pct))
    return result


def _db_history(student_id: str):
    """Return attendance history rows for a student."""
    conn = database.get_connection()
    rows = conn.execute(
        """SELECT date, status FROM attendance
           WHERE student_id = ?
           ORDER BY date DESC""",
        (student_id,)
    ).fetchall()
    conn.close()
    return rows


# ── Frame ────────────────────────────────────────────────────────────────────

class ReportsFrame(tk.Frame):
    """Tab content for Reports."""

    COLS = ("Student ID", "Name", "Roll No",
            "Total Classes", "Present", "Percentage", "Status")

    def __init__(self, parent):
        super().__init__(parent, bg=utils.BG_LIGHT)
        self._build()
        self.refresh()

    # ── Build UI ──────────────────────────────────────────────────────────────

    def _build(self):
        top = tk.Frame(self, bg=utils.BG_LIGHT, pady=10, padx=16)
        top.pack(fill="x")

        tk.Label(top, text="Attendance Reports",
                 font=utils.FONT_TITLE,
                 bg=utils.BG_LIGHT, fg=utils.TEXT_DARK).pack(side="left")

        tk.Button(top, text="🔄 Refresh",
                  font=utils.FONT_BTN,
                  bg=utils.PRIMARY, fg=utils.WHITE,
                  bd=0, padx=14, pady=6,
                  cursor="hand2",
                  command=self.refresh).pack(side="right")

        # ── Filter bar ────────────────────────────────────────────────────────
        fbar = tk.Frame(self, bg=utils.BG_LIGHT, padx=16, pady=4)
        fbar.pack(fill="x")

        self.filter_var = tk.StringVar(value="All Students")
        ttk.Combobox(fbar,
                     textvariable=self.filter_var,
                     values=["All Students",
                             "Below 75% (Defaulters)",
                             "75% – 90%",
                             "Above 90%"],
                     state="readonly",
                     font=utils.FONT_ENTRY,
                     width=24).pack(side="left")
        tk.Button(fbar, text="Apply Filter",
                  font=utils.FONT_BTN,
                  bg="#607d8b", fg=utils.WHITE,
                  bd=0, padx=12, pady=4,
                  cursor="hand2",
                  command=self.refresh).pack(side="left", padx=8)

        # Button: view history
        tk.Button(fbar, text="📋 View History",
                  font=utils.FONT_BTN,
                  bg=utils.SECONDARY, fg=utils.WHITE,
                  bd=0, padx=12, pady=4,
                  cursor="hand2",
                  command=self._view_history).pack(side="left", padx=4)

        tk.Button(fbar, text="📊 Show Chart",
                  font=utils.FONT_BTN,
                  bg="#9c27b0", fg=utils.WHITE,
                  bd=0, padx=12, pady=4,
                  cursor="hand2",
                  command=self._show_chart).pack(side="left", padx=4)

        # ── Treeview ──────────────────────────────────────────────────────────
        tree_f = tk.Frame(self, bg=utils.BG_LIGHT, padx=16, pady=8)
        tree_f.pack(fill="both", expand=True)

        style = ttk.Style()
        style.configure("Report.Treeview",
                        font=utils.FONT_NORMAL, rowheight=28)
        style.configure("Report.Treeview.Heading",
                        font=utils.FONT_BOLD)
        style.map("Report.Treeview",
                  background=[("selected", utils.PRIMARY)])

        self.tree = ttk.Treeview(tree_f,
                                 columns=self.COLS,
                                 show="headings",
                                 style="Report.Treeview",
                                 selectmode="browse")

        widths = [100, 160, 100, 110, 80, 100, 110]
        for col, w in zip(self.COLS, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        vsb = ttk.Scrollbar(tree_f, orient="vertical",
                             command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        tree_f.grid_rowconfigure(0, weight=1)
        tree_f.grid_columnconfigure(0, weight=1)

        # Tags for color coding
        self.tree.tag_configure("danger",  background="#ffebee",
                                foreground="#c62828")
        self.tree.tag_configure("warning", background="#fff8e1",
                                foreground="#f57f17")
        self.tree.tag_configure("good",    background="#e8f5e9",
                                foreground="#2e7d32")
        self.tree.tag_configure("odd",     background="#f9f9f9")

        self.summary_lbl = tk.Label(self, text="",
                                    font=utils.FONT_BOLD,
                                    bg=utils.BG_LIGHT, fg=utils.TEXT_DARK)
        self.summary_lbl.pack(anchor="w", padx=16, pady=(0, 8))

    # ── Refresh ───────────────────────────────────────────────────────────────

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        all_data = _db_report_data()
        filt = self.filter_var.get()

        def keep(pct):
            if filt == "Below 75% (Defaulters)":
                return pct < 75
            if filt == "75% – 90%":
                return 75 <= pct <= 90
            if filt == "Above 90%":
                return pct > 90
            return True

        shown = [r for r in all_data if keep(r[5])]

        for i, (sid, name, roll, total, present, pct) in enumerate(shown):
            status = ("⚠️ Defaulter" if pct < 75
                      else "✅ Good" if pct >= 90
                      else "🔵 Average")
            tag = ("danger" if pct < 75
                   else "good" if pct >= 90
                   else "warning")
            self.tree.insert("", "end",
                             values=(sid, name, roll,
                                     total, present,
                                     f"{pct}%", status),
                             tags=(tag,))

        defaulters = sum(1 for r in all_data if r[5] < 75)
        self.summary_lbl.config(
            text=(f"Showing {len(shown)} student(s)  |  "
                  f"Defaulters (<75%): {defaulters}  |  "
                  f"Filter: {filt}"))

    # ── History dialog ────────────────────────────────────────────────────────

    def _view_history(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select",
                                   "Please select a student first.")
            return
        values = self.tree.item(sel[0])["values"]
        sid, name = values[0], values[1]

        win = tk.Toplevel(self)
        win.title(f"Attendance History – {name}")
        win.geometry("360x480")
        win.configure(bg=utils.WHITE)
        win.grab_set()

        tk.Label(win, text=f"History: {name}",
                 font=utils.FONT_H2,
                 bg=utils.PRIMARY, fg=utils.WHITE,
                 padx=12, pady=10).pack(fill="x")

        cols = ("Date", "Status")
        tree2 = ttk.Treeview(win, columns=cols,
                              show="headings", height=18)
        tree2.heading("Date", text="Date")
        tree2.heading("Status", text="Status")
        tree2.column("Date", width=170, anchor="center")
        tree2.column("Status", width=140, anchor="center")
        tree2.tag_configure("P", foreground=utils.SECONDARY)
        tree2.tag_configure("A", foreground=utils.DANGER)

        for date, status in _db_history(sid):
            tag = "P" if status == "Present" else "A"
            tree2.insert("", "end", values=(date, status), tags=(tag,))

        vsb = ttk.Scrollbar(win, command=tree2.yview)
        tree2.configure(yscrollcommand=vsb.set)
        tree2.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        vsb.pack(side="right", fill="y", pady=8)

    # ── Chart ─────────────────────────────────────────────────────────────────

    def _show_chart(self):
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        except ImportError:
            messagebox.showinfo(
                "Matplotlib Missing",
                "Install matplotlib to view charts:\n  pip install matplotlib"
            )
            return

        data = _db_report_data()
        if not data:
            messagebox.showinfo("No Data", "No student data available.")
            return

        win = tk.Toplevel(self)
        win.title("Attendance Charts")
        win.geometry("900x500")
        win.configure(bg=utils.WHITE)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5),
                                       facecolor=utils.WHITE)
        fig.suptitle("Attendance Analytics", fontsize=14, fontweight="bold")

        # Pie chart – overall present vs absent
        total_present = sum(r[4] for r in data)
        total_classes = sum(r[3] for r in data)
        total_absent  = total_classes - total_present

        ax1.pie(
            [total_present, total_absent],
            labels=["Present", "Absent"],
            colors=["#34a853", "#ea4335"],
            autopct="%1.1f%%",
            startangle=140
        )
        ax1.set_title("Overall Present vs Absent")

        # Bar chart – % per student (first 15)
        subset = data[:15]
        names  = [r[1].split()[0] for r in subset]  # first name only
        pcts   = [r[5] for r in subset]
        colors = ["#34a853" if p >= 75 else "#ea4335" for p in pcts]

        bars = ax2.bar(names, pcts, color=colors)
        ax2.axhline(75, color="orange", linestyle="--",
                    linewidth=1.2, label="75% threshold")
        ax2.set_ylim(0, 110)
        ax2.set_ylabel("Attendance %")
        ax2.set_title("Attendance % by Student")
        ax2.legend()
        plt.xticks(rotation=45, ha="right", fontsize=8)

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)

        plt.tight_layout()
