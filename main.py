"""
main.py - Entry point for the Attendance Management System
Run with: python main.py
"""

import tkinter as tk
from tkinter import ttk

import database
import utils
from login import LoginWindow
from dashboard import DashboardFrame
from student import StudentFrame
from attendance import AttendanceFrame
from reports import ReportsFrame
from export import ExportFrame


class MainApp:
    """
    Main application window with sidebar navigation.
    Built after a successful login.
    """

    TAB_CONFIG = [
        ("🏠  Dashboard",        DashboardFrame),
        ("👥  Students",         StudentFrame),
        ("✅  Mark Attendance",  AttendanceFrame),
        ("📊  Reports",          ReportsFrame),
        ("📁  Export",           ExportFrame),
    ]

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Attendance Management System")
        self.root.geometry("1150x700")
        self.root.minsize(900, 600)
        self.root.configure(bg=utils.BG_DARK)
        self._center_window(1150, 700)

        self._frames = {}
        self._active_btn = None
        self._build()

    # ── Build main layout ─────────────────────────────────────────────────────

    def _build(self):
        # Left sidebar
        sidebar = tk.Frame(self.root, bg=utils.BG_DARK, width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo area
        logo_frame = tk.Frame(sidebar, bg=utils.PRIMARY, height=80)
        logo_frame.pack(fill="x")
        logo_frame.pack_propagate(False)

        tk.Label(logo_frame, text="🎓 JECRC",
                 font=("Segoe UI", 18, "bold"),
                 bg=utils.PRIMARY, fg="red").pack(
            expand=True)

        tk.Label(sidebar, text="NAVIGATION",
                 font=("Segoe UI", 8, "bold"),
                 bg=utils.BG_DARK, fg="#888").pack(
            anchor="w", padx=16, pady=(14, 4))

        # Navigation buttons
        self._nav_buttons = []
        for label, _ in self.TAB_CONFIG:
            btn = tk.Button(
                sidebar,
                text=label,
                font=utils.FONT_BTN,
                bg=utils.BG_DARK,
                fg=utils.TEXT_LIGHT,
                bd=0,
                pady=12,
                padx=16,
                anchor="w",
                cursor="hand2",
                activebackground=utils.PRIMARY,
                activeforeground=utils.WHITE,
                command=lambda l=label: self._show_tab(l)
            )
            btn.pack(fill="x")
            self._nav_buttons.append((label, btn))

        # Separator
        tk.Frame(sidebar, bg="#444", height=1).pack(
            fill="x", padx=16, pady=12)

        # Logout button
        tk.Button(
            sidebar, text="🚪  Logout",
            font=utils.FONT_BTN,
            bg=utils.BG_DARK, fg="#f28b82",
            bd=0, pady=10, padx=16,
            anchor="w", cursor="hand2",
            command=self._logout
        ).pack(fill="x")

        # Version / author label
        tk.Label(sidebar, text="v1.0  |  B.Tech CSE",
                 font=("Segoe UI", 8),
                 bg=utils.BG_DARK, fg="#555").pack(
            side="bottom", pady=8)

        # Main content area
        self.content = tk.Frame(self.root, bg=utils.BG_LIGHT)
        self.content.pack(side="left", fill="both", expand=True)

        # Lazy-build frames
        for label, FrameClass in self.TAB_CONFIG:
            frame = FrameClass(self.content)
            frame.place(relwidth=1, relheight=1)
            self._frames[label] = frame

        # Show dashboard first
        self._show_tab("🏠  Dashboard")

    # ── Tab switching ─────────────────────────────────────────────────────────

    def _show_tab(self, label):
        # Update button highlighting
        for lbl, btn in self._nav_buttons:
            if lbl == label:
                btn.config(bg=utils.PRIMARY, fg=utils.WHITE)
            else:
                btn.config(bg=utils.BG_DARK, fg=utils.TEXT_LIGHT)

        # Raise the correct frame
        frame = self._frames.get(label)
        if frame:
            frame.lift()
            # Refresh dashboard on every visit
            if label == "🏠  Dashboard" and hasattr(frame, "refresh"):
                frame.refresh()

    # ── Logout ────────────────────────────────────────────────────────────────

    def _logout(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.geometry("480x580")
        LoginWindow(self.root, on_success=lambda: MainApp(self.root))

    # ── Center window ─────────────────────────────────────────────────────────

    def _center_window(self, w, h):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")


# ── Application bootstrap ─────────────────────────────────────────────────────

def main():
    """Initialize database and start the application."""
    database.initialize_database()

    root = tk.Tk()
    root.withdraw()   # hide until login succeeds

    def on_login_success():
        root.deiconify()
        MainApp(root)

    # Show login
    root.deiconify()
    LoginWindow(root, on_success=on_login_success)
    root.mainloop()


if __name__ == "__main__":
    main()
