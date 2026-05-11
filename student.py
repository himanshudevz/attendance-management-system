"""
student.py - Student management (Add / Edit / Delete / Search / View)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import database
import utils


# ── Database helpers ─────────────────────────────────────────────────────────

def _db_add(data: dict) -> bool:
    """Insert a new student. Returns True on success."""
    conn = database.get_connection()
    try:
        conn.execute(
            """INSERT INTO students
               (student_id, name, roll_number, branch, semester, section, email, phone)
               VALUES (:student_id, :name, :roll_number, :branch, :semester,
                       :section, :email, :phone)""",
            data
        )
        conn.commit()
        return True
    except Exception as e:
        messagebox.showerror("DB Error", str(e))
        return False
    finally:
        conn.close()


def _db_update(data: dict) -> bool:
    """Update an existing student by student_id."""
    conn = database.get_connection()
    try:
        conn.execute(
            """UPDATE students SET
               name=:name, roll_number=:roll_number, branch=:branch,
               semester=:semester, section=:section,
               email=:email, phone=:phone
               WHERE student_id=:student_id""",
            data
        )
        conn.commit()
        return True
    except Exception as e:
        messagebox.showerror("DB Error", str(e))
        return False
    finally:
        conn.close()


def _db_delete(student_id: str) -> bool:
    """Delete student and their attendance records."""
    conn = database.get_connection()
    try:
        conn.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
        conn.execute("DELETE FROM students WHERE student_id=?", (student_id,))
        conn.commit()
        return True
    except Exception as e:
        messagebox.showerror("DB Error", str(e))
        return False
    finally:
        conn.close()


def _db_fetch_all(search=""):
    """Return all students, optionally filtered by name/roll/id."""
    conn = database.get_connection()
    q = f"%{search}%"
    rows = conn.execute(
        """SELECT student_id, name, roll_number, branch, semester, section, email, phone
           FROM students
           WHERE name LIKE ? OR roll_number LIKE ? OR student_id LIKE ?
           ORDER BY name""",
        (q, q, q)
    ).fetchall()
    conn.close()
    return rows


# ── Main Frame ───────────────────────────────────────────────────────────────

class StudentFrame(tk.Frame):
    """Tab content for Student Management."""

    COL_HEADERS = ("Student ID", "Name", "Roll No", "Branch",
                   "Semester", "Section", "Email", "Phone")

    def __init__(self, parent):
        super().__init__(parent, bg=utils.BG_LIGHT)
        self._selected_id = None   # student_id of row selected in tree
        self._build()
        self.refresh()

    # ── Build UI ──────────────────────────────────────────────────────────────

    def _build(self):
        # ── Top bar ───────────────────────────────────────────────────────────
        top = tk.Frame(self, bg=utils.BG_LIGHT, pady=10, padx=16)
        top.pack(fill="x")

        tk.Label(top, text="Student Management",
                 font=utils.FONT_TITLE, bg=utils.BG_LIGHT,
                 fg=utils.TEXT_DARK).pack(side="left")

        # Search
        search_frame = tk.Frame(top, bg=utils.BG_LIGHT)
        search_frame.pack(side="right")

        tk.Label(search_frame, text="🔍 Search:",
                 font=utils.FONT_NORMAL, bg=utils.BG_LIGHT).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self.refresh())
        tk.Entry(search_frame, textvariable=self.search_var,
                 font=utils.FONT_ENTRY, width=22,
                 bd=1, relief="solid").pack(side="left", padx=(4, 0), ipady=4)

        # ── Button bar ────────────────────────────────────────────────────────
        btn_bar = tk.Frame(self, bg=utils.BG_LIGHT, padx=16, pady=4)
        btn_bar.pack(fill="x")

        def btn(text, color, cmd):
            b = tk.Button(btn_bar, text=text, font=utils.FONT_BTN,
                          bg=color, fg=utils.WHITE, bd=0,
                          padx=14, pady=6, cursor="hand2",
                          activebackground=color,
                          command=cmd)
            b.pack(side="left", padx=4)
            return b

        btn("➕  Add Student",    utils.SECONDARY, self._open_add)
        btn("✏️  Edit Student",   utils.PRIMARY,   self._open_edit)
        btn("🗑️  Delete Student", utils.DANGER,    self._delete)
        btn("🔄  Refresh",        "#607d8b",       self.refresh)

        # ── Treeview ──────────────────────────────────────────────────────────
        tree_frame = tk.Frame(self, bg=utils.BG_LIGHT, padx=16, pady=8)
        tree_frame.pack(fill="both", expand=True)

        style = ttk.Style()
        style.configure("Student.Treeview",
                        font=utils.FONT_NORMAL, rowheight=28)
        style.configure("Student.Treeview.Heading",
                        font=utils.FONT_BOLD)

        self.tree = ttk.Treeview(tree_frame,
                                 columns=self.COL_HEADERS,
                                 show="headings",
                                 style="Student.Treeview",
                                 selectmode="browse")

        for col in self.COL_HEADERS:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=110, anchor="center")

        # Make name wider
        self.tree.column("Name", width=150)
        self.tree.column("Email", width=180)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical",
                             command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal",
                             command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set,
                             xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("odd", background="#f9f9f9")

        # Count label
        self.count_lbl = tk.Label(self, text="", font=utils.FONT_SMALL,
                                  bg=utils.BG_LIGHT, fg="#666")
        self.count_lbl.pack(anchor="w", padx=16, pady=(0, 8))

    # ── Refresh / Selection ───────────────────────────────────────────────────

    def refresh(self):
        """Reload the treeview from the database."""
        self.tree.delete(*self.tree.get_children())
        rows = _db_fetch_all(self.search_var.get().strip())
        for i, r in enumerate(rows):
            tag = "odd" if i % 2 else ""
            self.tree.insert("", "end",
                             values=tuple(r),
                             tags=(tag,))
        self.count_lbl.config(text=f"Total: {len(rows)} student(s)")

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if sel:
            self._selected_id = self.tree.item(sel[0])["values"][0]
        else:
            self._selected_id = None

    # ── CRUD actions ──────────────────────────────────────────────────────────

    def _open_add(self):
        StudentDialog(self, mode="add", on_save=self.refresh)

    def _open_edit(self):
        if not self._selected_id:
            messagebox.showwarning("Select", "Please select a student first.")
            return
        # Fetch current data
        conn = database.get_connection()
        row = conn.execute(
            "SELECT * FROM students WHERE student_id=?",
            (self._selected_id,)
        ).fetchone()
        conn.close()
        if row:
            StudentDialog(self, mode="edit",
                          data=dict(row), on_save=self.refresh)

    def _delete(self):
        if not self._selected_id:
            messagebox.showwarning("Select", "Please select a student first.")
            return
        if messagebox.askyesno(
            "Confirm Delete",
            f"Delete student '{self._selected_id}' and ALL their attendance records?"
        ):
            if _db_delete(self._selected_id):
                messagebox.showinfo("Deleted", "Student deleted successfully.")
                self._selected_id = None
                self.refresh()


# ── Add / Edit Dialog ────────────────────────────────────────────────────────

class StudentDialog(tk.Toplevel):
    """Modal dialog for adding or editing a student."""

    FIELDS = [
        ("Student ID",  "student_id"),
        ("Name",        "name"),
        ("Roll Number", "roll_number"),
        ("Branch",      "branch"),
        ("Semester",    "semester"),
        ("Section",     "section"),
        ("Email",       "email"),
        ("Phone",       "phone"),
    ]

    def __init__(self, parent, mode="add", data=None, on_save=None):
        super().__init__(parent)
        self.mode = mode
        self.data = data or {}
        self.on_save = on_save
        self.entries = {}

        self.title("Add Student" if mode == "add" else "Edit Student")
        self.geometry("460x540")
        self.resizable(True, True)
        self.configure(bg=utils.WHITE)
        self.grab_set()
        self._center()
        self._build()

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        dlg_h = min(600, sh - 80)
        x = (sw - 480) // 2
        y = max(10, (sh - dlg_h) // 2)
        self.geometry(f"480x{dlg_h}+{x}+{y}")
        self.minsize(400, 400)

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=utils.PRIMARY, height=55)
        hdr.pack(fill="x")
        title = "Add New Student" if self.mode == "add" else "Edit Student"
        tk.Label(hdr, text=title, font=utils.FONT_H2,
                 bg=utils.PRIMARY, fg=utils.WHITE).pack(
            side="left", padx=16, pady=14)

        # Buttons
        btn_row = tk.Frame(self, bg=utils.WHITE)
        btn_row.pack(fill="x", pady=(8, 0))

        tk.Button(btn_row, text="💾  Save",
                  font=utils.FONT_BTN,
                  bg=utils.SECONDARY, fg=utils.WHITE, bd=0,
                  padx=20, pady=8, cursor="hand2",
                  command=self._save).pack(side="left", padx=(0, 8))

        tk.Button(btn_row, text="✖ Cancel",
                  font=utils.FONT_BTN,
                  bg=utils.DANGER, fg=utils.WHITE, bd=0,
                  padx=20, pady=8, cursor="hand2",
                  command=self.destroy).pack(side="left")
        

        body = tk.Frame(self, bg=utils.WHITE, padx=24, pady=16)
        body.pack(fill="both", expand=True)

        for label, key in self.FIELDS:
            tk.Label(body, text=label, font=utils.FONT_BOLD,
                     bg=utils.WHITE, fg=utils.TEXT_DARK,
                     anchor="w").pack(fill="x")

            if key in ("branch", "semester", "section"):
                var = tk.StringVar(
                    value=self.data.get(key, ""))
                options = {
                    "branch":   utils.BRANCHES,
                    "semester": utils.SEMESTERS,
                    "section":  utils.SECTIONS,
                }[key]
                cb = ttk.Combobox(body, textvariable=var,
                                  values=options, state="readonly",
                                  font=utils.FONT_ENTRY)
                cb.pack(fill="x", ipady=4, pady=(2, 10))
                self.entries[key] = var
            else:
                var = tk.StringVar(value=self.data.get(key, ""))
                e = tk.Entry(body, textvariable=var,
                             font=utils.FONT_ENTRY,
                             bd=1, relief="solid",
                             state="disabled" if (
                                 self.mode == "edit"
                                 and key == "student_id") else "normal")
                e.pack(fill="x", ipady=6, pady=(2, 10))
                self.entries[key] = var


    def _save(self):
        data = {k: v.get().strip() for k, v in self.entries.items()}

        # Validation
        if not utils.validate_not_empty(
            data["student_id"], data["name"], data["roll_number"]
        ):
            messagebox.showwarning("Validation",
                                   "Student ID, Name and Roll Number are required.")
            return

        if data["email"] and not utils.validate_email(data["email"]):
            messagebox.showwarning("Validation", "Invalid email format.")
            return

        if data["phone"] and not utils.validate_phone(data["phone"]):
            messagebox.showwarning("Validation",
                                   "Phone must be exactly 10 digits.")
            return

        if self.mode == "add":
            success = _db_add(data)
            msg = "Student added successfully!"
        else:
            success = _db_update(data)
            msg = "Student updated successfully!"

        if success:
            messagebox.showinfo("Success", msg)
            if self.on_save:
                self.on_save()
            self.destroy()
