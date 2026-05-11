"""
login.py - Login window for the Attendance Management System
"""

import tkinter as tk
from tkinter import messagebox
import database
import utils


class LoginWindow:
    """Displays the admin login screen."""

    def __init__(self, root, on_success):
        """
        Parameters
        ----------
        root       : tk.Tk  – the main Tk root window
        on_success : callable – called with no args when login succeeds
        """
        self.root = root
        self.on_success = on_success
        self._build_ui()

    # ── UI Construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        self.root.title("Login – Attendance Management System")
        self.root.geometry("480x580")
        self.root.resizable(False, False)
        self.root.configure(bg=utils.BG_DARK)
        self._center_window(480, 580)

        # ── Card frame ───────────────────────────────────────────────────────
        card = tk.Frame(self.root, bg=utils.WHITE, bd=0,
                        highlightthickness=0)
        card.place(relx=0.5, rely=0.5, anchor="center",
                   width=380, height=460)

        # Header strip
        header = tk.Frame(card, bg=utils.PRIMARY, height=90)
        header.pack(fill="x")

        tk.Label(header, text="🎓", font=("Segoe UI", 30),
                 bg=utils.PRIMARY, fg=utils.WHITE).pack(pady=(18, 0))
        tk.Label(header, text="Attendance Management System",
                 font=("Segoe UI", 12, "bold"),
                 bg=utils.PRIMARY, fg=utils.WHITE).pack()

        # Body
        body = tk.Frame(card, bg=utils.WHITE, padx=40, pady=30)
        body.pack(fill="both", expand=True)

        tk.Label(body, text="Admin Login",
                 font=utils.FONT_H2, bg=utils.WHITE,
                 fg=utils.TEXT_DARK).pack(anchor="w", pady=(0, 20))

        # Username
        tk.Label(body, text="Username", font=utils.FONT_BOLD,
                 bg=utils.WHITE, fg=utils.TEXT_DARK).pack(anchor="w")
        self.username_var = tk.StringVar()
        tk.Entry(body, textvariable=self.username_var,
                 font=utils.FONT_ENTRY, bd=1, relief="solid",
                 highlightthickness=1,
                 highlightcolor=utils.PRIMARY).pack(
            fill="x", ipady=8, pady=(4, 14))

        # Password
        tk.Label(body, text="Password", font=utils.FONT_BOLD,
                 bg=utils.WHITE, fg=utils.TEXT_DARK).pack(anchor="w")
        self.password_var = tk.StringVar()
        self.pwd_entry = tk.Entry(body, textvariable=self.password_var,
                                  show="*", font=utils.FONT_ENTRY,
                                  bd=1, relief="solid")
        self.pwd_entry.pack(fill="x", ipady=8, pady=(4, 6))

        # Show/hide password
        self.show_pwd = tk.BooleanVar(value=False)
        tk.Checkbutton(body, text="Show password",
                       variable=self.show_pwd,
                       command=self._toggle_password,
                       bg=utils.WHITE, font=utils.FONT_SMALL,
                       fg="#666").pack(anchor="w", pady=(0, 20))

        # Login button
        btn = tk.Button(body, text="LOGIN", font=utils.FONT_BTN,
                        bg=utils.PRIMARY, fg=utils.WHITE, bd=0,
                        activebackground=utils.HOVER,
                        activeforeground=utils.WHITE,
                        cursor="hand2",
                        command=self._login)
        btn.pack(fill="x", ipady=10)

        # Hint
        tk.Label(body, text="Default: admin / admin123",
                 font=utils.FONT_SMALL, bg=utils.WHITE,
                 fg="#999").pack(pady=(12, 0))

        # Bind Enter key
        self.root.bind("<Return>", lambda e: self._login())
        self.username_var.set("admin")
        self.password_var.set("")

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _center_window(self, w, h):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _toggle_password(self):
        self.pwd_entry.config(
            show="" if self.show_pwd.get() else "*"
        )

    def _login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        if not username or not password:
            messagebox.showwarning("Warning", "Please enter username and password.")
            return

        if database.verify_admin(username, password):
            self.root.unbind("<Return>")
            # Destroy all widgets – main app will rebuild the window
            for widget in self.root.winfo_children():
                widget.destroy()
            self.on_success()
        else:
            messagebox.showerror("Login Failed",
                                 "Invalid username or password.")
            self.password_var.set("")
