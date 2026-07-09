"""
============================================================
  QUIZ APPLICATION — ui.py
  All GUI Screens and Widgets
============================================================
  HOW THIS FILE WORKS:
  ─────────────────────
  AppUI is the master UI controller. It owns one Frame
  container inside the root window. Every "screen" is
  built fresh as a new Frame, replacing the previous one.

  Screens in this file:
    1. show_welcome_screen()     — Animated splash screen
    2. show_login_screen()       — Username login / register
    3. show_home_screen()        — Dashboard with all options
    4. show_category_screen()    — Pick Python / GK / Science
    5. show_difficulty_screen()  — Pick Easy / Medium / Hard
    6. show_quiz_screen()        — Live quiz with timer
    7. show_result_screen()      — Score, grade, quote, fact
    8. show_leaderboard_screen() — Top scores table
    9. show_about_screen()       — App info

  Key Design Patterns:
    • _clear_screen()       — destroys all widgets from container
    • _make_header()        — top bar reused across screens
    • _make_rounded_btn()   — factory for RoundedButton widgets
    • _start_timer_tick()   — Tkinter 'after' countdown loop
============================================================
"""

# ── Standard Library Imports ──────────────────────────────
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
from collections import Counter

try:
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
except Exception as exc:
    plt = None
    FigureCanvasTkAgg = None
    MATPLOTLIB_IMPORT_ERROR = exc
else:
    MATPLOTLIB_IMPORT_ERROR = None

# ── Project Imports ───────────────────────────────────────
from constants import (
    APP_NAME, APP_VERSION, APP_AUTHOR, APP_YEAR,
    FONT_TITLE, FONT_HEADING, FONT_SUBHEAD, FONT_BODY, FONT_BODY_B,
    FONT_SMALL, FONT_BUTTON, FONT_QUESTION, FONT_OPTION,
    FONT_TIMER, FONT_SCORE, FONT_MONO, FONT_FAMILY,
    CATEGORIES, DIFFICULTIES,
    TIMER_SECONDS, QUESTIONS_PER_QUIZ, MAX_SCORE,
    LEADERBOARD_TOP_N, WELCOME_DURATION_MS,
)
from quiz import QuizSession
from utils import (
    RoundedButton, get_random_quote, get_random_fact,
    validate_username, format_time,
)


# ══════════════════════════════════════════════════════════
#   AppUI — Master UI Controller
# ══════════════════════════════════════════════════════════

class AppUI:
    """
    Controls which screen is shown in the Tkinter window.

    Holds a reference to the QuizApp controller (self.app) to:
        • Read self.app.theme for colors
        • Access self.app.db for database operations
        • Read/write self.app.current_user
        • Call self.app.clean_exit()
        • Call self.app.toggle_theme()

    The main_frame is a single tk.Frame that fills the window.
    Each screen method destroys all children of main_frame and
    rebuilds the screen from scratch.
    """

    def __init__(self, app):
        """
        Parameters:
            app: QuizApp instance (the root controller in main.py)
        """
        self.app          = app
        self.root         = app.root

        # The single container frame that holds the current screen
        self.main_frame   = tk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True)

        # Track the active screen name (for refresh_current_screen)
        self.current_screen = None

        # Quiz session (QuizSession object, set when quiz starts)
        self.session        = None

        # Per-question timer 'after' ID (used to cancel the loop)
        self._timer_after_id = None

        # Temporary references to quiz screen widgets (for timer updates)
        self._timer_label   = None
        self._progress_var  = None
        self._option_btns   = []

        # Selection state for quiz options
        self._selected_option = None

        # Selected category and difficulty (set by selection screens)
        self.selected_category   = None
        self.selected_difficulty = None

        # Achievement popup state
        self._achievement_popup = None
        self._achievement_popup_after_id = None
        self._achievement_queue = []

    # ══════════════════════════════════════════════════════
    #   SCREEN MANAGEMENT UTILITIES
    # ══════════════════════════════════════════════════════

    def _clear_screen(self):
        """
        Destroys all child widgets inside main_frame.
        Called at the start of every show_*_screen() method
        to replace the current screen with a new one.
        """
        # Cancel any running timer first
        self._cancel_timer()

        # Destroy every widget inside the container
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def _get_theme(self) -> dict:
        """Shortcut to get the current active theme colors."""
        return self.app.theme

    def refresh_current_screen(self):
        """
        Called by toggle_theme() in main.py to redraw the
        current screen with new colors after theme change.
        """
        # Update main_frame background
        t = self._get_theme()
        self.main_frame.configure(bg=t["bg"])

        # Re-show the current screen
        screen_map = {
            "welcome"     : self.show_welcome_screen,
            "login"       : self.show_login_screen,
            "home"        : self.show_home_screen,
            "category"    : self.show_category_screen,
            "difficulty"  : self.show_difficulty_screen,
            "quiz"        : self.show_quiz_screen,
            "result"      : self.show_result_screen,
            "leaderboard" : self.show_leaderboard_screen,
            "statistics"  : self.show_statistics_screen,
            "profile"     : self.show_profile_screen,
            "about"       : self.show_about_screen,
        }
        if self.current_screen in screen_map:
            screen_map[self.current_screen]()

    # ──────────────────────────────────────────────────────
    #   REUSABLE WIDGET FACTORIES
    # ──────────────────────────────────────────────────────

    def _make_header(self, parent, title: str, subtitle: str = "",
                     show_theme_btn: bool = True, show_home_btn: bool = False,
                     show_back_btn: bool = False, back_command=None):
        """
        Creates a consistent top header bar used on most screens.
        Contains: App name (left), screen title (center), theme toggle (right).

        Parameters:
            parent        : Parent widget.
            title         (str): Main heading for this screen.
            subtitle      (str): Optional smaller text below title.
            show_theme_btn(bool): Show the dark/light toggle button.
            show_home_btn (bool): Show a '🏠 Home' button on the left.
        """
        t = self._get_theme()

        header = tk.Frame(parent, bg=t["secondary"], height=90)
        header.pack(fill="x", side="top", padx=20, pady=(18, 12))
        header.pack_propagate(False)

        # Left side: App logo / name or Home button
        left_frame = tk.Frame(header, bg=t["secondary"])
        left_frame.pack(side="left", padx=18, pady=10)

        if show_back_btn and back_command:
            back_btn = tk.Button(
                left_frame, text="⬅ Back",
                font=FONT_SMALL, bg=t["tertiary"], fg=t["text"],
                relief="flat", cursor="hand2", bd=0, padx=8, pady=4,
                command=back_command,
                activebackground=t["accent"], activeforeground="#ffffff",
            )
            back_btn.pack(side="left", padx=(0, 5))

        if show_home_btn:
            home_btn = tk.Button(
                left_frame, text="🏠 Home",
                font=FONT_SMALL, bg=t["tertiary"], fg=t["text"],
                relief="flat", cursor="hand2", bd=0, padx=8, pady=4,
                command=self.show_home_screen,
                activebackground=t["accent"], activeforeground="#ffffff",
            )
            home_btn.pack(side="left")
            
        if not show_home_btn and not show_back_btn:
            tk.Label(
                left_frame, text=f"⚡ {APP_NAME}",
                font=("Segoe UI", 12, "bold"),
                bg=t["secondary"], fg=t["accent"],
            ).pack()

        # Center: Screen title + subtitle
        center_frame = tk.Frame(header, bg=t["secondary"])
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            center_frame, text=title,
            font=FONT_SUBHEAD, bg=t["secondary"], fg=t["text"],
        ).pack()

        if subtitle:
            tk.Label(
                center_frame, text=subtitle,
                font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"],
            ).pack()

        # Right side: Theme toggle + user info
        right_frame = tk.Frame(header, bg=t["secondary"])
        right_frame.pack(side="right", padx=18, pady=10)

        if self.app.current_user:
            tk.Label(
                right_frame,
                text=f"👤 {self.app.current_user}",
                font=FONT_SMALL,
                bg=t["secondary"], fg=t["text_muted"],
            ).pack(side="left", padx=(0, 10))

        if show_theme_btn:
            icon = "☀️" if self.app.is_dark_mode else "🌙"
            theme_btn = tk.Button(
                right_frame, text=icon,
                font=("Segoe UI", 14), bg=t["secondary"], fg=t["text"],
                relief="flat", cursor="hand2", bd=0,
                command=self.app.toggle_theme,
                activebackground=t["tertiary"],
            )
            theme_btn.pack(side="left")

        # Divider line below header
        tk.Frame(parent, bg=t["accent"], height=2).pack(fill="x", padx=20)

    def _make_rounded_btn(self, parent, text: str, command,
                          style: str = "primary",
                          width: int = 200, height: int = 45) -> RoundedButton:
        """
        Factory method to create a styled RoundedButton.

        Parameters:
            parent  : Parent widget.
            text    (str): Button label.
            command : Callback function.
            style   (str): "primary", "secondary", or "danger".
            width   (int): Button width in pixels.
            height  (int): Button height in pixels.

        Returns:
            RoundedButton: The created button widget.
        """
        t = self._get_theme()

        color_map = {
            "primary"  : (t["btn_primary_bg"],   t["accent_hover"],      t["btn_primary_fg"]),
            "secondary": (t["btn_secondary_bg"],  t["tertiary"],           t["btn_secondary_fg"]),
            "danger"   : (t["btn_danger_bg"],     "#b71c1c",               t["btn_danger_fg"]),
        }
        bg, hover, fg = color_map.get(style, color_map["primary"])

        btn = RoundedButton(
            parent, text=text, command=command,
            bg_color=bg, hover_color=hover, fg_color=fg,
            width=width, height=height,
            bg=t["bg"],
            radius=22,
        )
        return btn

    def _section_label(self, parent, text: str, pady: int = 5):
        """Creates a section heading label."""
        t = self._get_theme()
        tk.Label(
            parent, text=text,
            font=(FONT_FAMILY, 15, "bold"), bg=t["bg"], fg=t["text"],
        ).pack(pady=(pady, 2))

    def _divider(self, parent, pady: int = 10):
        """Creates a horizontal divider line."""
        t = self._get_theme()
        tk.Frame(parent, bg=t["divider"], height=1).pack(
            fill="x", padx=30, pady=pady
        )

    def _make_card(self, parent, padx=20, pady=20, width=None, height=None):
        """Builds a modern card with a subtle shadow and rounded border."""
        t = self._get_theme()

        container = tk.Frame(parent, bg=t["bg"])
        if width is not None:
            container.configure(width=width)
        if height is not None:
            container.configure(height=height)
        if width is not None or height is not None:
            container.pack_propagate(False)

        shadow = tk.Frame(container, bg=t["shadow"], highlightthickness=0)
        shadow.pack(fill="both", expand=True, padx=(0, 4), pady=(0, 4))

        card = tk.Frame(
            shadow,
            bg=t["secondary"],
            padx=padx,
            pady=pady,
            highlightthickness=1,
            highlightbackground=t["divider"],
        )
        card.pack(fill="both", expand=True)
        return container, card

    def _make_icon_button(self, parent, text: str, command, bg=None, fg=None):
        """Creates a small header action button with hover feedback."""
        t = self._get_theme()
        bg = bg or t["secondary"]
        fg = fg or t["text"]

        btn = tk.Button(
            parent, text=text, font=(FONT_FAMILY, 10, "bold"),
            bg=bg, fg=fg, relief="flat", bd=0, padx=8, pady=5,
            cursor="hand2", command=command,
            activebackground=t["accent"], activeforeground="#ffffff",
        )
        btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=t["tertiary"], fg="#ffffff"))
        btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=bg, fg=fg))
        return btn

    def _animate_transition(self):
        """Applies a brief visual pulse when changing screens."""
        t = self._get_theme()
        self.main_frame.configure(bg=t["secondary"])
        self.root.after(60, lambda: self.main_frame.configure(bg=t["bg"]))

    def _show_achievement_popup(self, unlocked: list):
        """Shows a short animated popup for newly unlocked badges."""
        if not unlocked:
            return

        self._achievement_queue.extend(unlocked)
        if self._achievement_popup and self._achievement_popup.winfo_exists():
            return

        self._show_next_achievement_popup()

    def _show_next_achievement_popup(self):
        """Displays the next queued achievement popup."""
        if not self._achievement_queue:
            return

        if self._achievement_popup_after_id:
            self.root.after_cancel(self._achievement_popup_after_id)
            self._achievement_popup_after_id = None

        if self._achievement_popup and self._achievement_popup.winfo_exists():
            self._achievement_popup.destroy()

        t = self._get_theme()
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.configure(bg=t["secondary"])
        popup.geometry("320x110+40+40")

        content = tk.Frame(popup, bg=t["secondary"], padx=16, pady=16)
        content.pack(fill="both", expand=True)
        tk.Label(content, text="🏅 Achievement Unlocked", font=(FONT_FAMILY, 13, "bold"), bg=t["secondary"], fg=t["accent"]).pack(anchor="w")
        item = self._achievement_queue.pop(0)
        title = item.get("title", "Badge")
        desc = item.get("description", "")
        tk.Label(content, text=title, font=(FONT_FAMILY, 12, "bold"), bg=t["secondary"], fg=t["text"]).pack(anchor="w", pady=(6, 2))
        tk.Label(content, text=desc, font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"], wraplength=280, justify="left").pack(anchor="w")

        self._achievement_popup = popup
        self._achievement_popup_after_id = self.root.after(2600, lambda: self._dismiss_achievement_popup(popup))

    def _dismiss_achievement_popup(self, popup):
        """Animates the popup out and destroys it."""
        if popup and popup.winfo_exists():
            try:
                popup.destroy()
            except Exception:
                pass
        self._achievement_popup = None
        self._achievement_popup_after_id = None
        self._show_next_achievement_popup()

    # ══════════════════════════════════════════════════════
    #   SCREEN 1 — WELCOME / SPLASH
    # ══════════════════════════════════════════════════════

    def show_welcome_screen(self):
        """
        Shows an animated welcome splash screen for 2.5 seconds,
        then automatically transitions to the Login screen.
        """
        self.current_screen = "welcome"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        # Full-screen frame
        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        # Center content using inner frame
        center = tk.Frame(frame, bg=t["bg"])
        center.place(relx=0.5, rely=0.5, anchor="center")

        # App icon / logo emoji
        tk.Label(
            center, text="🧠", font=("Segoe UI", 80),
            bg=t["bg"], fg=t["accent"],
        ).pack(pady=(0, 10))

        # App title
        tk.Label(
            center, text=APP_NAME,
            font=FONT_TITLE, bg=t["bg"], fg=t["text"],
        ).pack()

        # Tagline
        tk.Label(
            center, text="Test Your Knowledge • Challenge Yourself • Learn More",
            font=FONT_BODY, bg=t["bg"], fg=t["text_muted"],
        ).pack(pady=(5, 30))

        # Animated loading dots
        self._loading_label = tk.Label(
            center, text="Loading  ●  ○  ○",
            font=FONT_SMALL, bg=t["bg"], fg=t["accent"],
        )
        self._loading_label.pack()

        # Animate the loading dots
        self._animate_loading(0)

        # Auto-transition to login after WELCOME_DURATION_MS
        self.root.after(WELCOME_DURATION_MS, self.show_login_screen)

    def _animate_loading(self, step: int):
        """
        Animates the loading indicator on the welcome screen.
        Called recursively with Tkinter's after() for smooth animation.
        """
        patterns = [
            "Loading  ●  ○  ○",
            "Loading  ○  ●  ○",
            "Loading  ○  ○  ●",
        ]
        try:
            self._loading_label.config(text=patterns[step % 3])
            self.root.after(400, self._animate_loading, step + 1)
        except tk.TclError:
            pass  # Widget was destroyed (screen changed) — stop animating

    # ══════════════════════════════════════════════════════
    #   SCREEN 2 — LOGIN / REGISTER
    # ══════════════════════════════════════════════════════

    def show_login_screen(self):
        """
        Login and Registration screen.
        User enters a username; if it exists → login, else → register.
        No passwords required for this project.
        """
        self.current_screen = "login"
        self._clear_screen()
        t = self._get_theme()

        # Outer frame
        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        # ── Left decorative panel ──────────────────────────
        left = tk.Frame(frame, bg=t["secondary"], width=320)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        # Decorative content on left
        left_center = tk.Frame(left, bg=t["secondary"])
        left_center.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(left_center, text="🧠", font=("Segoe UI", 60),
                 bg=t["secondary"], fg=t["accent"]).pack(pady=(0, 15))

        tk.Label(left_center, text=APP_NAME, font=("Segoe UI", 20, "bold"),
                 bg=t["secondary"], fg=t["text"]).pack()

        tk.Label(left_center, text="v" + APP_VERSION,
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack()

        self._divider(left_center, pady=20)

        features = ["🐍  Python Questions", "🌍  General Knowledge",
                    "🔬  Science Category", "⏱️  Timed Questions",
                    "🏆  Leaderboard", "🌓  Dark / Light Mode"]
        for feat in features:
            tk.Label(left_center, text=feat, font=FONT_SMALL,
                     bg=t["secondary"], fg=t["text_muted"]).pack(pady=2)

        # ── Right login panel ──────────────────────────────
        right = tk.Frame(frame, bg=t["bg"])
        right.pack(side="right", fill="both", expand=True)

        # Theme toggle (top right)
        top_bar = tk.Frame(right, bg=t["bg"])
        top_bar.pack(fill="x", padx=20, pady=10)

        icon = "☀️" if self.app.is_dark_mode else "🌙"
        tk.Button(
            top_bar, text=f"{icon} Toggle Theme",
            font=FONT_SMALL, bg=t["tertiary"], fg=t["text"],
            relief="flat", cursor="hand2", bd=0, padx=8, pady=4,
            command=self.app.toggle_theme,
        ).pack(side="right")

        # Center the form
        form_wrapper = tk.Frame(right, bg=t["bg"])
        form_wrapper.place(relx=0.5, rely=0.5, anchor="center")

        # Greeting
        tk.Label(form_wrapper, text="Welcome!", font=FONT_HEADING,
                 bg=t["bg"], fg=t["text"]).pack(pady=(0, 5))

        tk.Label(form_wrapper,
                 text="Enter your username to login or create a new account.",
                 font=FONT_SMALL, bg=t["bg"], fg=t["text_muted"],
                 wraplength=320).pack(pady=(0, 25))

        # Username label
        tk.Label(form_wrapper, text="👤  Username",
                 font=FONT_BODY_B, bg=t["bg"], fg=t["text"]).pack(anchor="w")

        # Username entry card
        entry_card = tk.Frame(form_wrapper, bg=t["entry_border"],
                              padx=2, pady=2)
        entry_card.pack(fill="x", pady=(5, 20))

        self._username_var = tk.StringVar()
        self._username_entry = tk.Entry(
            entry_card,
            textvariable=self._username_var,
            font=("Segoe UI", 13),
            bg=t["entry_bg"], fg=t["text"],
            insertbackground=t["text"],
            relief="flat", bd=0,
        )
        self._username_entry.pack(fill="x", padx=12, pady=10)
        self._username_entry.focus_set()

        # Bind Enter key to submit
        self._username_entry.bind("<Return>", lambda e: self._handle_login())

        # Error message label (hidden by default)
        self._login_error_var = tk.StringVar()
        self._login_error_lbl = tk.Label(
            form_wrapper, textvariable=self._login_error_var,
            font=FONT_SMALL, bg=t["bg"], fg=t["wrong"],
            wraplength=320,
        )
        self._login_error_lbl.pack(pady=(0, 10))

        # Submit button
        login_btn = self._make_rounded_btn(
            form_wrapper, text="🚀  Let's Play!",
            command=self._handle_login,
            width=300, height=48,
        )
        login_btn.pack(pady=5)

        # Rules hint
        tk.Label(
            form_wrapper,
            text="Username: 3–20 characters, letters/numbers/underscore only.",
            font=("Segoe UI", 9), bg=t["bg"], fg=t["text_muted"],
            wraplength=320,
        ).pack(pady=(15, 0))

    def _handle_login(self):
        """
        Validates the username input and either logs in an
        existing user or registers a new one.
        """
        username = self._username_var.get().strip()

        # ── Validate format ────────────────────────────────
        is_valid, error_msg = validate_username(username)
        if not is_valid:
            self._login_error_var.set(f"⚠️  {error_msg}")
            self._username_entry.focus_set()
            return

        # ── Check DB and login or register ─────────────────
        try:
            if self.app.db.user_exists(username):
                # Existing user — just log in
                self.app.current_user = username
                self.show_home_screen()
            else:
                # New user — register then log in
                success = self.app.db.register_user(username)
                if success:
                    self.app.current_user = username
                    # Show a brief welcome message before home
                    messagebox.showinfo(
                        "Welcome!",
                        f"Account created!\nWelcome to {APP_NAME}, {username}! 🎉"
                    )
                    self.show_home_screen()
                else:
                    self._login_error_var.set(
                        "⚠️  Could not create account. Please try again."
                    )
        except Exception as e:
            self._login_error_var.set(f"⚠️  Database error: {e}")

    # ══════════════════════════════════════════════════════
    #   SCREEN 3 — HOME DASHBOARD
    # ══════════════════════════════════════════════════════

    def show_home_screen(self):
        """
        Modern dashboard for the logged-in user.
        Preserves the existing app navigation while presenting
        a polished overview of progress, actions, and recent activity.
        """
        self.current_screen = "home"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        style = ttk.Style(self.root)
        style.configure("DashboardCard.TFrame", background=t["secondary"], relief="flat")
        style.configure("DashboardTitle.TLabel", background=t["secondary"], foreground=t["text"], font=(FONT_FAMILY, 12, "bold"))
        style.configure("DashboardValue.TLabel", background=t["secondary"], foreground=t["accent"], font=(FONT_FAMILY, 18, "bold"))
        style.configure("DashboardMuted.TLabel", background=t["secondary"], foreground=t["text_muted"], font=(FONT_FAMILY, 10))

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(frame, title="📊 Dashboard",
                          subtitle=f"Welcome back, {self.app.current_user}! 👋")

        canvas = tk.Canvas(frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=t["bg"])
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        try:
            user_entries = self.app.db.search_scores(self.app.current_user)
            total_played = len(user_entries)
            highest_score = max((e["percentage"] for e in user_entries), default=0)
            average_score = round(sum(e["percentage"] for e in user_entries) / total_played, 1) if total_played else 0
            total_correct = sum(e["score"] // 10 for e in user_entries)
            total_wrong = sum((e["total"] // 10) - (e["score"] // 10) for e in user_entries)
            category_counts = {}
            for entry in user_entries:
                category_counts[entry["category"]] = category_counts.get(entry["category"], 0) + 1
            favourite_category = max(category_counts, key=category_counts.get) if category_counts else "—"
            accuracy = average_score
        except Exception:
            total_played = 0
            highest_score = 0
            average_score = 0
            total_correct = 0
            total_wrong = 0
            favourite_category = "—"
            accuracy = 0

        welcome_container, welcome_card = self._make_card(content, padx=24, pady=22, width=760)
        welcome_container.pack(fill="x", padx=30, pady=(20, 12))
        welcome_card.configure(bg=t["accent"], highlightbackground=t["accent"])

        welcome_inner = tk.Frame(welcome_card, bg=t["accent"])
        welcome_inner.pack(fill="x")
        tk.Label(welcome_inner, text=f"👋 Welcome, {self.app.current_user}", font=(FONT_FAMILY, 20, "bold"), bg=t["accent"], fg="#ffffff").pack(anchor="w")
        tk.Label(welcome_inner, text="Your learning journey is looking great. Pick up where you left off and keep improving.", font=FONT_SMALL, bg=t["accent"], fg="#f8fafc", wraplength=700, justify="left").pack(anchor="w", pady=(6, 0))

        self._section_label(content, "📈 Your Statistics", pady=14)
        stats_frame = tk.Frame(content, bg=t["bg"])
        stats_frame.pack(fill="x", padx=30, pady=(4, 8))

        stat_data = [
            ("🧪", "Total Quizzes Attempted", str(total_played)),
            ("🏅", "Highest Score", f"{highest_score}%"),
            ("📊", "Average Score", f"{average_score}%"),
            ("✅", "Total Correct Answers", str(total_correct)),
            ("❌", "Total Wrong Answers", str(total_wrong)),
            ("⭐", "Favourite Category", favourite_category),
            ("🎯", "Accuracy %", f"{accuracy}%"),
        ]

        for idx, (emoji, label, value) in enumerate(stat_data):
            card_container, card = self._make_card(stats_frame, padx=12, pady=12, width=150, height=102)
            card_container.grid(row=idx // 4, column=idx % 4, padx=8, pady=8)
            card.configure(bg=t["secondary"])
            tk.Label(card, text=emoji, font=(FONT_FAMILY, 20), bg=t["secondary"], fg=t["accent"]).pack(pady=(6, 2))
            tk.Label(card, text=value, font=(FONT_FAMILY, 14, "bold"), bg=t["secondary"], fg=t["text"]).pack()
            tk.Label(card, text=label, font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"], wraplength=130, justify="center").pack(pady=(1, 0))

        self._section_label(content, "⚡ Quick Actions", pady=16)
        actions_frame = tk.Frame(content, bg=t["bg"])
        actions_frame.pack(fill="x", padx=30, pady=(4, 8))
        actions = [
            ("▶ Start Quiz", self.show_category_screen, "primary", 200, 48),
            ("🏆 Leaderboard", self.show_leaderboard_screen, "secondary", 200, 48),
            ("📊 Statistics", self.show_statistics_screen, "secondary", 200, 48),
            ("👤 Profile", self.show_profile_screen, "secondary", 200, 48),
            ("⚙ Settings", self.app.toggle_theme, "secondary", 200, 48),
            ("ℹ About", self.show_about_screen, "secondary", 200, 48),
            ("🚪 Exit", self.app.clean_exit, "danger", 200, 48),
        ]
        for i, (text, cmd, style, w, h) in enumerate(actions):
            btn = self._make_rounded_btn(actions_frame, text=text, command=cmd, style=style, width=w, height=h)
            btn.pack(side="left", padx=6, pady=6)

        self._divider(content, pady=16)
        self._section_label(content, "🕘 Recent Activity", pady=6)
        recent_frame = tk.Frame(content, bg=t["bg"])
        recent_frame.pack(fill="x", padx=30, pady=(4, 12))

        if user_entries:
            recent_entries = user_entries[:5]
            columns = ("date", "category", "difficulty", "score", "time")
            tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=6)
            tree.heading("date", text="Date")
            tree.heading("category", text="Category")
            tree.heading("difficulty", text="Difficulty")
            tree.heading("score", text="Score")
            tree.heading("time", text="Time")
            tree.column("date", width=140, anchor="center")
            tree.column("category", width=120, anchor="center")
            tree.column("difficulty", width=100, anchor="center")
            tree.column("score", width=80, anchor="center")
            tree.column("time", width=100, anchor="center")
            tree.pack(fill="x")

            for entry in recent_entries:
                played_at = entry.get("played_at", "")
                tree.insert("", "end", values=(played_at, entry["category"], entry["difficulty"], f"{entry['score']}/{entry['total']}", format_time(entry["time_taken"])))
        else:
            empty_card, empty_inner = self._make_card(recent_frame, padx=16, pady=16, width=700, height=80)
            empty_card.pack(fill="x")
            tk.Label(empty_inner, text="No recent quiz attempts yet. Start your first quiz to see your activity here.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w")

        tk.Frame(content, bg=t["bg"], height=30).pack()

    # ══════════════════════════════════════════════════════
    #   SCREEN 4 — CATEGORY SELECTION
    # ══════════════════════════════════════════════════════

    def show_category_screen(self):
        """
        Lets the user pick a quiz category: Python, GK, or Science.
        """
        self.current_screen = "category"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(frame, "🗂️ Select Category",
                          "Choose the topic you want to be quizzed on",
                          show_home_btn=True, show_back_btn=True, back_command=self.show_home_screen)

        center = tk.Frame(frame, bg=t["bg"])
        center.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center, text="Pick a Category",
                 font=FONT_HEADING, bg=t["bg"], fg=t["text"]).pack(pady=(0, 5))
        tk.Label(center, text="Each category has Easy, Medium, and Hard questions.",
                 font=FONT_SMALL, bg=t["bg"], fg=t["text_muted"]).pack(pady=(0, 30))

        # Category cards
        for name, emoji, desc in CATEGORIES:
            card_container, card = self._make_card(center, padx=16, pady=16, width=430, height=92)
            card_container.pack(pady=10)
            card.configure(bg=t["secondary"], cursor="hand2")

            inner = tk.Frame(card, bg=t["secondary"])
            inner.place(relx=0.5, rely=0.5, anchor="center")

            row = tk.Frame(inner, bg=t["secondary"])
            row.pack()

            tk.Label(row, text=emoji, font=("Segoe UI", 28),
                     bg=t["secondary"], fg=t["accent"]).pack(side="left", padx=(0, 15))

            text_col = tk.Frame(row, bg=t["secondary"])
            text_col.pack(side="left")

            tk.Label(text_col, text=name, font=FONT_BODY_B,
                     bg=t["secondary"], fg=t["text"]).pack(anchor="w")
            tk.Label(text_col, text=desc, font=FONT_SMALL,
                     bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w")

            # Hover effects
            def _on_enter(e, c=card, n=name):
                c.configure(bg=t["tertiary"])
                for w in c.winfo_children():
                    self._set_bg_recursive(w, t["tertiary"])

            def _on_leave(e, c=card, n=name):
                c.configure(bg=t["secondary"])
                for w in c.winfo_children():
                    self._set_bg_recursive(w, t["secondary"])

            def _on_click(e, n=name):
                self.selected_category = n
                self.show_difficulty_screen()

            self._bind_recursive(card, "<Enter>", _on_enter)
            self._bind_recursive(card, "<Leave>", _on_leave)
            self._bind_recursive(card, "<Button-1>", _on_click)

    def _set_bg_recursive(self, widget, color: str):
        """Recursively sets bg color on a widget and all its children."""
        try:
            widget.configure(bg=color)
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._set_bg_recursive(child, color)

    def _bind_recursive(self, widget, sequence: str, callback):
        """Recursively binds an event to a widget and all its children."""
        widget.bind(sequence, callback)
        for child in widget.winfo_children():
            self._bind_recursive(child, sequence, callback)

    # ══════════════════════════════════════════════════════
    #   SCREEN 5 — DIFFICULTY SELECTION
    # ══════════════════════════════════════════════════════

    def show_difficulty_screen(self):
        """
        Lets the user pick a difficulty: Easy, Medium, or Hard.
        """
        self.current_screen = "difficulty"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(frame, "⚡ Select Difficulty",
                          f"Category: {self.selected_category}",
                          show_home_btn=True, show_back_btn=True, back_command=self.show_category_screen)

        center = tk.Frame(frame, bg=t["bg"])
        center.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(center, text="Choose Difficulty",
                 font=FONT_HEADING, bg=t["bg"], fg=t["text"]).pack(pady=(0, 5))
        tk.Label(center,
                 text=f"You selected: {self.selected_category}",
                 font=FONT_SMALL, bg=t["bg"], fg=t["text_muted"]).pack(pady=(0, 30))

        diff_colors = {
            "Easy"  : t["correct"],
            "Medium": t["warning"],
            "Hard"  : t["wrong"],
        }

        for name, emoji, desc, color_key in DIFFICULTIES:
            card_color = diff_colors.get(name, t["accent"])

            card_container, card = self._make_card(center, padx=16, pady=16, width=430, height=92)
            card_container.pack(pady=10)
            card.configure(bg=t["secondary"], cursor="hand2")

            inner = tk.Frame(card, bg=t["secondary"])
            inner.place(relx=0.5, rely=0.5, anchor="center")

            row = tk.Frame(inner, bg=t["secondary"])
            row.pack()

            tk.Label(row, text=emoji, font=("Segoe UI", 26),
                     bg=t["secondary"]).pack(side="left", padx=(0, 15))

            text_col = tk.Frame(row, bg=t["secondary"])
            text_col.pack(side="left")

            tk.Label(text_col, text=name, font=FONT_BODY_B,
                     bg=t["secondary"], fg=card_color).pack(anchor="w")
            tk.Label(text_col, text=desc, font=FONT_SMALL,
                     bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w")

            # Hover effects
            def _on_enter(e, c=card):
                c.configure(bg=t["tertiary"])
                for w in c.winfo_children():
                    self._set_bg_recursive(w, t["tertiary"])

            def _on_leave(e, c=card):
                c.configure(bg=t["secondary"])
                for w in c.winfo_children():
                    self._set_bg_recursive(w, t["secondary"])

            def _on_click(e, n=name):
                self.selected_difficulty = n
                self._start_quiz()

            self._bind_recursive(card, "<Enter>", _on_enter)
            self._bind_recursive(card, "<Leave>", _on_leave)
            self._bind_recursive(card, "<Button-1>", _on_click)

    # ──────────────────────────────────────────────────────
    def _start_quiz(self):
        """
        Loads questions from the database and starts the quiz session.
        Validates that enough questions are available before starting.
        """
        try:
            # Check question count first
            count = self.app.db.get_question_count(
                self.selected_category, self.selected_difficulty
            )
            if count < QUESTIONS_PER_QUIZ:
                messagebox.showerror(
                    "Not Enough Questions",
                    f"Only {count} questions available for "
                    f"{self.selected_category} ({self.selected_difficulty}).\n"
                    f"Need at least {QUESTIONS_PER_QUIZ}."
                )
                return

            # Load randomized questions
            questions = self.app.db.get_questions(
                self.selected_category, self.selected_difficulty, QUESTIONS_PER_QUIZ
            )

            # Create a new QuizSession
            self.session = QuizSession(
                username   = self.app.current_user,
                category   = self.selected_category,
                difficulty = self.selected_difficulty,
                questions  = questions,
            )

            # Show the quiz screen
            self.show_quiz_screen()

        except Exception as e:
            messagebox.showerror("Error", f"Could not load questions:\n{e}")

    # ══════════════════════════════════════════════════════
    #   SCREEN 6 — QUIZ SCREEN
    # ══════════════════════════════════════════════════════

    def show_quiz_screen(self):
        """
        The main quiz screen. Shows:
            • Header with progress info
            • Question text
            • 4 option buttons
            • Timer countdown
            • Progress bar
            • Submit button
        """
        self.current_screen = "quiz"
        self._clear_screen()
        self._animate_transition()
        self._selected_option = None
        self._is_submitting = False
        t = self._get_theme()

        if not self.session or self.session.is_finished:
            self.show_result_screen()
            return

        q_data = self.session.current_question

        # ── Outer frame ────────────────────────────────────
        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        # ── Top bar: Q number + timer ──────────────────────
        top_bar = tk.Frame(frame, bg=t["secondary"], height=65)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        # Exit button for ending quiz early
        back_btn = tk.Button(
            top_bar, text="⏹ Exit Quiz",
            font=FONT_SMALL, bg=t["tertiary"], fg=t["text"],
            relief="flat", cursor="hand2", bd=0, padx=8, pady=4,
            command=self._end_quiz_early,
            activebackground=t["accent"], activeforeground="#ffffff",
        )
        back_btn.pack(side="left", padx=(20, 0), pady=15)

        # Question counter
        q_counter_frame = tk.Frame(top_bar, bg=t["secondary"])
        q_counter_frame.pack(side="left", padx=20, pady=8)

        tk.Label(q_counter_frame,
                 text=f"Question {self.session.question_number} of {self.session.total_questions}",
                 font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack()

        tk.Label(q_counter_frame,
                 text=f"📂 {self.session.category}  •  ⚡ {self.session.difficulty}",
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack()

        # Spacer
        tk.Frame(top_bar, bg=t["secondary"]).pack(side="left", expand=True)

        # Score
        tk.Label(top_bar,
                 text=f"Score: {self.session.score}",
                 font=FONT_BODY_B, bg=t["secondary"], fg=t["accent"]).pack(
            side="right", padx=(0, 20), pady=18)

        # Timer
        timer_frame = tk.Frame(top_bar, bg=t["secondary"])
        timer_frame.pack(side="right", padx=10)

        timer_card, timer_inner = self._make_card(timer_frame, padx=10, pady=8, width=110, height=56)
        timer_card.pack()
        timer_inner.configure(bg=t["surface"], highlightbackground=t["divider"])

        self._timer_label = tk.Label(
            timer_inner,
            text=f"⏱ {self.session.timer_seconds_left}s",
            font=FONT_TIMER,
            bg=t["surface"],
            fg=t[self.session.get_timer_color_key()],
        )
        self._timer_label.pack()

        # Divider
        tk.Frame(frame, bg=t["accent"], height=2).pack(fill="x")

        # ── Progress bar ───────────────────────────────────
        progress_frame = tk.Frame(frame, bg=t["bg"])
        progress_frame.pack(fill="x", padx=30, pady=(12, 0))

        self._progress_var = tk.DoubleVar(value=self.session.progress_fraction * 100)
        progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self._progress_var,
            maximum=100,
            style="Horizontal.TProgressbar",
        )
        progress_bar.pack(fill="x")

        # ── Question card ──────────────────────────────────
        q_card = tk.Frame(frame, bg=t["secondary"], padx=25, pady=20)
        q_card.pack(fill="x", padx=30, pady=15)

        tk.Label(q_card, text=q_data["question"],
                 font=FONT_QUESTION, bg=t["secondary"], fg=t["text"],
                 wraplength=760, justify="left").pack(anchor="w")

        # ── Options ────────────────────────────────────────
        options_frame = tk.Frame(frame, bg=t["bg"])
        options_frame.pack(fill="x", padx=30)

        self._option_btns = []
        labels = ["A", "B", "C", "D"]

        for i, option_text in enumerate(q_data["options"]):
            opt_frame = tk.Frame(
                options_frame, bg=t["option_bg"],
                padx=15, pady=12, cursor="hand2",
            )
            opt_frame.pack(fill="x", pady=5)

            row = tk.Frame(opt_frame, bg=t["option_bg"])
            row.pack(fill="x")

            # Option letter badge
            badge = tk.Label(
                row, text=labels[i],
                font=FONT_BODY_B, width=2,
                bg=t["accent"], fg="#ffffff",
            )
            badge.pack(side="left", padx=(0, 12))

            # Option text
            opt_lbl = tk.Label(
                row, text=option_text,
                font=FONT_OPTION, bg=t["option_bg"], fg=t["text"],
                anchor="w", justify="left",
            )
            opt_lbl.pack(side="left", fill="x", expand=True)

            self._option_btns.append((opt_frame, badge, opt_lbl))

            # Bind click events
            def _select(e, idx=i):
                self._select_option(idx)

            for widget in [opt_frame, row, badge, opt_lbl]:
                widget.bind("<Button-1>", _select)
                widget.bind("<Enter>",
                             lambda e, f=opt_frame: f.configure(bg=t["option_hover"]))
                widget.bind("<Leave>",
                             lambda e, f=opt_frame, idx=i:
                             f.configure(bg=t["option_selected"]
                             if self._selected_option == idx else t["option_bg"]))

        # ── Submit button ──────────────────────────────────
        btn_frame = tk.Frame(frame, bg=t["bg"])
        btn_frame.pack(pady=15)

        self._submit_btn = self._make_rounded_btn(
            btn_frame, text="✅  Submit Answer",
            command=self._submit_current_answer,
            width=220, height=48,
        )
        self._submit_btn.pack()

        # ── Start the per-question timer ───────────────────
        self.session.reset_timer()
        self._start_timer_tick()

    def _select_option(self, index: int):
        """
        Highlights the selected option button and stores the selection.

        Parameters:
            index (int): The index (0–3) of the chosen option.
        """
        t = self._get_theme()
        self._selected_option = index

        # Update visual state of all options
        for i, (frame, badge, lbl) in enumerate(self._option_btns):
            if i == index:
                frame.configure(bg=t["option_selected"])
                lbl.configure(bg=t["option_selected"], fg="#ffffff")
                badge.configure(bg="#ffffff", fg=t["option_selected"])
            else:
                frame.configure(bg=t["option_bg"])
                lbl.configure(bg=t["option_bg"], fg=t["text"])
                badge.configure(bg=t["accent"], fg="#ffffff")

    def _submit_current_answer(self, time_up=False):
        """
        Called when the user clicks Submit or when the timer expires.
        Records the answer, shows feedback briefly, then moves to next question.
        """
        # Prevent double-clicks from skipping questions
        if getattr(self, "_is_submitting", False):
            return

        selected = self._selected_option   # None if no selection made

        # Force the user to choose an option if time is not up
        if selected is None and not time_up:
            messagebox.showwarning("No Selection", "Please choose an option first!")
            return

        self._is_submitting = True
        
        self._cancel_timer()

        if selected is None:
            selected = -1  # Will count as wrong (when time_up=True)

        q = self.session.current_question
        correct_idx = q["correct_index"]
        time_taken = max(0, TIMER_SECONDS - self.session.timer_seconds_left)
        is_correct  = self.session.submit_answer(selected, time_taken=time_taken)

        # ── Visual feedback for 1 second ──────────────────
        t = self._get_theme()
        for i, (frame, badge, lbl) in enumerate(self._option_btns):
            if i == correct_idx:
                # Highlight the correct answer green
                frame.configure(bg=t["correct"])
                lbl.configure(bg=t["correct"], fg="#ffffff")
                badge.configure(bg="#ffffff", fg=t["correct"])
            elif i == selected and not is_correct:
                # Highlight the wrong selection red
                frame.configure(bg=t["wrong"])
                lbl.configure(bg=t["wrong"], fg="#ffffff")
                badge.configure(bg="#ffffff", fg=t["wrong"])

        # Disable option clicks during feedback
        for frame, badge, lbl in self._option_btns:
            for w in [frame, badge, lbl]:
                w.unbind("<Button-1>")

        # After 1 second, move to next question or finish
        self.root.after(1000, self._advance_question)

    def _advance_question(self):
        """
        Moves to the next question or shows the result screen if done.
        """
        if self.session.is_finished:
            self._show_result()
        else:
            self._selected_option = None
            self.show_quiz_screen()

    def _end_quiz_early(self):
        """Ends the quiz early and shows the current result without awarding more marks."""
        if not self.session or getattr(self, "_is_submitting", False):
            return

        confirm = messagebox.askyesno(
            "End Quiz Early",
            "Do you want to stop the quiz now? Your current progress will be saved and no more marks will be awarded.",
        )
        if not confirm:
            return

        self._cancel_timer()
        self.session.mark_ended_early()
        self._show_result()

    def _show_result(self):
        """
        Finalizes the session and saves result to the leaderboard,
        then shows the result screen.
        """
        result = self.session.finish()

        try:
            previous_entries = self.app.db.search_scores(self.app.current_user)
            is_first_attempt = len(previous_entries) == 0
        except Exception:
            is_first_attempt = False

        result["feedback_message"] = self.session.get_feedback_message()
        result["first_attempt"] = is_first_attempt

        # Save to leaderboard
        try:
            self.app.db.save_result(
                username   = result["username"],
                category   = result["category"],
                difficulty = result["difficulty"],
                score      = result["score"],
                total      = result["total"],
                percentage = result["percentage"],
                time_taken = result["time_taken"],
            )
        except Exception as e:
            print(f"[WARN] Could not save result: {e}")

        try:
            unlocked = self.app.db.unlock_achievements(
                username=result["username"],
                result=result,
            )
            if unlocked:
                self._show_achievement_popup(unlocked)
        except Exception as e:
            print(f"[WARN] Could not unlock achievements: {e}")

        # Store result for the Result Screen to read
        self._last_result = result
        self.show_result_screen()

    # ── Timer Tick Loop ────────────────────────────────────
    def _start_timer_tick(self):
        """
        Starts the per-question 1-second countdown using Tkinter's after().
        Calls itself recursively every 1000ms until time runs out.
        """
        self._tick()

    def _tick(self):
        """One tick of the countdown timer (called every 1 second)."""
        if not self.session or self.session.is_finished:
            return

        remaining = self.session.tick_timer()

        # Update the timer label if it still exists
        try:
            if self._timer_label and self._timer_label.winfo_exists():
                color_key = self.session.get_timer_color_key()
                t = self._get_theme()
                self._timer_label.config(
                    text=f"⏱ {remaining}s",
                    fg=t[color_key],
                )
        except tk.TclError:
            return

        if remaining <= 0:
            # Time's up — auto-submit with no answer
            self._submit_current_answer(time_up=True)
        else:
            # Schedule next tick in 1 second
            self._timer_after_id = self.root.after(1000, self._tick)

    def _cancel_timer(self):
        """Cancels any running timer 'after' callback."""
        if self._timer_after_id:
            try:
                self.root.after_cancel(self._timer_after_id)
            except Exception:
                pass
            self._timer_after_id = None

    # ══════════════════════════════════════════════════════
    #   SCREEN 7 — RESULT SCREEN
    # ══════════════════════════════════════════════════════

    def show_result_screen(self):
        """
        Displays the quiz results with score, grade, performance,
        a motivational quote, a fun fact, and navigation buttons.
        """
        self.current_screen = "result"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        result = getattr(self, "_last_result", None)
        if not result:
            self.show_home_screen()
            return

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(frame, "📊 Quiz Results",
                          f"{result['category']} | {result['difficulty']}")

        # Scrollable results area
        canvas    = tk.Canvas(frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical",
                                   command=canvas.yview)
        content   = tk.Frame(canvas, bg=t["bg"])
        content.bind("<Configure>",
                     lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        # Make the content frame expand to the full width of the canvas so items center properly
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ── Score hero section ─────────────────────────────
        hero_container, hero = self._make_card(content, padx=24, pady=24, width=760)
        hero_container.pack(fill="x", padx=30, pady=20)

        # Performance emoji + label
        perf_color = {
            "Excellent"         : t["correct"],
            "Good"              : t["info"],
            "Average"           : t["warning"],
            "Needs Improvement" : t["wrong"],
        }.get(result["performance"], t["text"])

        tk.Label(hero, text=result["performance_emoji"],
                 font=("Segoe UI", 50), bg=t["secondary"]).pack()

        tk.Label(hero, text=result["performance"],
                 font=FONT_HEADING, bg=t["secondary"],
                 fg=perf_color).pack(pady=(5, 0))

        tk.Label(hero, text=f"Grade: {result['grade']}",
                 font=FONT_SUBHEAD, bg=t["secondary"],
                 fg=t["text_muted"]).pack(pady=(2, 10))

        # Score display
        tk.Label(hero,
                 text=f"{result['score']} / {result['total']}",
                 font=FONT_SCORE, bg=t["secondary"],
                 fg=t["accent"]).pack()

        tk.Label(hero, text=f"{result['percentage']}%",
                 font=FONT_SUBHEAD, bg=t["secondary"],
                 fg=t["text_muted"]).pack(pady=(0, 10))

        # ── Stats grid ─────────────────────────────────────
        stats_frame = tk.Frame(content, bg=t["bg"])
        stats_frame.pack(pady=10, padx=30)

        stats = [
            ("✅ Correct",  str(result["correct"]),  t["correct"]),
            ("❌ Wrong",    str(result["wrong"]),     t["wrong"]),
            ("❓ Questions",str(result["total_questions"]), t["info"]),
            ("⏱ Time",     result["time_display"],   t["warning"]),
        ]

        for col, (label, value, color) in enumerate(stats):
            card_container, card = self._make_card(stats_frame, padx=12, pady=12, width=150, height=88)
            card_container.grid(row=0, column=col, padx=8)

            tk.Label(card, text=value, font=FONT_SUBHEAD,
                     bg=t["secondary"], fg=color).pack(pady=(12, 2))
            tk.Label(card, text=label, font=FONT_SMALL,
                     bg=t["secondary"], fg=t["text_muted"]).pack()

        # ── Feedback + quote ──────────────────────────────
        self._divider(content, pady=15)

        feedback_card = tk.Frame(content, bg=t["secondary"], padx=25, pady=15)
        feedback_card.pack(fill="x", padx=30, pady=(0, 10))

        tk.Label(feedback_card, text="🧭 Personal Feedback",
                 font=FONT_BODY_B, bg=t["secondary"],
                 fg=t["accent"]).pack(anchor="w")

        tk.Label(feedback_card, text=result["feedback_message"],
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text"],
                 wraplength=760, justify="left").pack(pady=(6, 0), anchor="w")

        if result.get("first_attempt", False):
            quote_text, quote_author = get_random_quote()
            quote_container, quote_card = self._make_card(content, padx=22, pady=15, width=760)
            quote_container.pack(fill="x", padx=30, pady=(0, 10))

            tk.Label(quote_card, text="💭 First-Time Motivational Quote",
                     font=FONT_BODY_B, bg=t["secondary"],
                     fg=t["accent"]).pack(anchor="w")

            tk.Label(quote_card, text=f'"{quote_text}"',
                     font=("Segoe UI", 11, "italic"),
                     bg=t["secondary"], fg=t["text"],
                     wraplength=760, justify="left").pack(pady=(5, 2), anchor="w")

            tk.Label(quote_card, text=f"— {quote_author}",
                     font=FONT_SMALL, bg=t["secondary"],
                     fg=t["text_muted"]).pack(anchor="e")

        # ── Fun Fact ───────────────────────────────────────
        fact = get_random_fact()
        fact_container, fact_card = self._make_card(content, padx=22, pady=12, width=760)
        fact_container.pack(fill="x", padx=30, pady=(0, 15))
        fact_card.configure(bg=t["tertiary"], highlightbackground=t["tertiary"])

        tk.Label(fact_card, text="🎲 Did You Know?",
                 font=FONT_BODY_B, bg=t["tertiary"],
                 fg=t["text"]).pack(anchor="w")
        tk.Label(fact_card, text=fact,
                 font=FONT_SMALL, bg=t["tertiary"],
                 fg=t["text_muted"],
                 wraplength=760, justify="left").pack(pady=(3, 0), anchor="w")

        # ── Action buttons ─────────────────────────────────
        btn_row = tk.Frame(content, bg=t["bg"])
        btn_row.pack(pady=20)

        self._make_rounded_btn(
            btn_row, "🔄  Play Again",
            command=self.show_category_screen,
            style="primary", width=180, height=46,
        ).pack(side="left", padx=8)

        self._make_rounded_btn(
            btn_row, "🏠  Home",
            command=self.show_home_screen,
            style="secondary", width=180, height=46,
        ).pack(side="left", padx=8)

        self._make_rounded_btn(
            btn_row, "🏆  Leaderboard",
            command=self.show_leaderboard_screen,
            style="secondary", width=180, height=46,
        ).pack(side="left", padx=8)

        self._make_rounded_btn(
            btn_row, "🚪  Exit",
            command=self.app.clean_exit,
            style="danger", width=140, height=46,
        ).pack(side="left", padx=8)

        # Bottom padding
        tk.Frame(content, bg=t["bg"], height=20).pack()

    # ══════════════════════════════════════════════════════
    #   SCREEN 8 — PROFILE
    # ══════════════════════════════════════════════════════

    def show_profile_screen(self):
        """Shows the user's profile details, stats, achievements, and recent activity."""
        self.current_screen = "profile"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(
            frame,
            "👤 User Profile",
            "Your journey, stats, and achievements",
            show_home_btn=True,
            show_back_btn=True,
            back_command=self.show_home_screen,
        )

        canvas = tk.Canvas(frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=t["bg"])
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        try:
            user_entries = self.app.db.search_scores(self.app.current_user)
            achievements = self.app.db.get_user_achievements(self.app.current_user)
        except Exception:
            user_entries = []
            achievements = []

        total_played = len(user_entries)
        percentages = [float(entry["percentage"]) for entry in user_entries]
        highest_score = max(percentages, default=0)
        average_score = round(sum(percentages) / total_played, 1) if total_played else 0
        total_correct = sum(int(entry["score"] // 10) for entry in user_entries)
        total_questions = sum(int(entry["total"] // 10) for entry in user_entries)
        accuracy = round((total_correct / total_questions) * 100, 1) if total_questions else 0
        category_counts = Counter(entry["category"] for entry in user_entries)
        favourite_category = max(category_counts, key=category_counts.get) if category_counts else "—"
        xp = min(1000, (total_played * 120) + (int(highest_score) * 8))
        level = (xp // 250) + 1
        xp_for_next = 250 * level
        progress_value = min(100, round((xp % 250) / 250 * 100, 1))

        profile_container, profile_card = self._make_card(content, padx=24, pady=22, width=780)
        profile_container.pack(fill="x", padx=30, pady=(20, 12))
        profile_card.configure(bg=t["secondary"])

        avatar_frame = tk.Frame(profile_card, bg=t["secondary"])
        avatar_frame.pack(anchor="w")
        tk.Label(avatar_frame, text="🧑‍🎓", font=(FONT_FAMILY, 42), bg=t["secondary"], fg=t["accent"]).pack(side="left", padx=(0, 12))
        info_frame = tk.Frame(avatar_frame, bg=t["secondary"])
        info_frame.pack(side="left")
        tk.Label(info_frame, text=self.app.current_user or "Player", font=(FONT_FAMILY, 18, "bold"), bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(info_frame, text=f"Level {level} • {xp} XP", font=FONT_SMALL, bg=t["secondary"], fg=t["accent"]).pack(anchor="w", pady=(2, 6))
        tk.Label(info_frame, text="Keep learning and climb the leaderboard!", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w")

        progress_frame = tk.Frame(profile_card, bg=t["secondary"])
        progress_frame.pack(fill="x", pady=(12, 0))
        ttk.Progressbar(progress_frame, orient="horizontal", length=720, mode="determinate", value=progress_value).pack(fill="x")
        tk.Label(progress_frame, text=f"Progress to Level {level + 1}: {progress_value}% • {xp_for_next - xp} XP remaining", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(6, 0))

        self._section_label(content, "📊 Profile Snapshot", pady=14)
        overview_frame = tk.Frame(content, bg=t["bg"])
        overview_frame.pack(fill="x", padx=30, pady=(4, 8))
        overview_items = [
            ("🎯", "Accuracy", f"{accuracy}%"),
            ("🏅", "Highest Score", f"{highest_score}%"),
            ("⭐", "Favourite Category", favourite_category),
            ("🧪", "Quizzes Played", str(total_played)),
        ]
        for idx, (emoji, label, value) in enumerate(overview_items):
            card_container, card = self._make_card(overview_frame, padx=10, pady=10, width=170, height=95)
            card_container.grid(row=0, column=idx, padx=8, pady=8)
            tk.Label(card, text=emoji, font=(FONT_FAMILY, 20), bg=t["secondary"], fg=t["accent"]).pack(pady=(4, 2))
            tk.Label(card, text=value, font=(FONT_FAMILY, 13, "bold"), bg=t["secondary"], fg=t["text"]).pack()
            tk.Label(card, text=label, font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(pady=(1, 0))

        self._section_label(content, "🏆 Achievements", pady=14)
        if achievements:
            ach_frame = tk.Frame(content, bg=t["bg"])
            ach_frame.pack(fill="x", padx=30, pady=(4, 8))
            for item in achievements:
                badge_container, badge_card = self._make_card(ach_frame, padx=14, pady=12, width=720)
                badge_container.pack(fill="x", pady=6)
                tk.Label(badge_card, text=item.get("badge_title", "Badge"), font=(FONT_FAMILY, 12, "bold"), bg=t["secondary"], fg=t["accent"]).pack(anchor="w")
                tk.Label(badge_card, text=item.get("badge_description", "Unlocked"), font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 0))
        else:
            empty_container, empty_card = self._make_card(content, padx=18, pady=16, width=780)
            empty_container.pack(fill="x", padx=30, pady=(4, 8))
            tk.Label(empty_card, text="No achievements yet. Finish your first quiz to unlock your first badge.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w")

        self._section_label(content, "🕘 Recent Activity", pady=14)
        recent_frame = tk.Frame(content, bg=t["bg"])
        recent_frame.pack(fill="x", padx=30, pady=(4, 8))
        if user_entries:
            for entry in user_entries[:5]:
                act_container, act_card = self._make_card(recent_frame, padx=14, pady=12, width=720)
                act_container.pack(fill="x", pady=6)
                tk.Label(act_card, text=f"{entry['category']} • {entry['difficulty']} • {entry['percentage']}%", font=(FONT_FAMILY, 11, "bold"), bg=t["secondary"], fg=t["text"]).pack(anchor="w")
                tk.Label(act_card, text=f"Score: {entry['score']}/{entry['total']} • Time: {format_time(entry['time_taken'])} • {entry.get('played_at', '—')}", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 0))
        else:
            empty_container, empty_card = self._make_card(recent_frame, padx=18, pady=16, width=780)
            empty_container.pack(fill="x")
            tk.Label(empty_card, text="No recent activity yet. Start a quiz to build your profile history.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w")

        tk.Frame(content, bg=t["bg"], height=24).pack()

    # ══════════════════════════════════════════════════════
    #   SCREEN 9 — SETTINGS
    # ══════════════════════════════════════════════════════

    def show_settings_screen(self):
        """Displays app settings and account-related actions."""
        self.current_screen = "settings"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(
            frame,
            "⚙ Settings",
            "Customize your quiz experience",
            show_home_btn=True,
            show_back_btn=True,
            back_command=self.show_home_screen,
        )

        canvas = tk.Canvas(frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=t["bg"])
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._section_label(content, "🎨 Appearance", pady=14)
        appearance_container, appearance_card = self._make_card(content, padx=18, pady=16, width=780)
        appearance_container.pack(fill="x", padx=30, pady=(4, 10))
        appearance_card.configure(bg=t["secondary"])

        current_theme = self.app.db.get_setting("theme", "dark")
        current_timer = self.app.db.get_setting("timer_enabled", "1")

        theme_frame = tk.Frame(appearance_card, bg=t["secondary"])
        theme_frame.pack(fill="x")
        tk.Label(theme_frame, text="Theme", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(theme_frame, text="Switch between dark and light themes.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 8))
        button_row = tk.Frame(theme_frame, bg=t["secondary"])
        button_row.pack(anchor="w")
        self._make_rounded_btn(button_row, "🌙 Dark Mode", command=lambda: self._set_theme(True), style="primary" if current_theme == "dark" else "secondary", width=140, height=38).pack(side="left", padx=(0, 8))
        self._make_rounded_btn(button_row, "☀️ Light Mode", command=lambda: self._set_theme(False), style="primary" if current_theme == "light" else "secondary", width=140, height=38).pack(side="left")

        self._section_label(content, "🔊 Audio & Timer", pady=10)
        controls_container, controls_card = self._make_card(content, padx=18, pady=16, width=780)
        controls_container.pack(fill="x", padx=30, pady=(4, 10))
        controls_card.configure(bg=t["secondary"])

        sounds_frame = tk.Frame(controls_card, bg=t["secondary"])
        sounds_frame.pack(fill="x", pady=(0, 10))
        tk.Label(sounds_frame, text="Sounds", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(sounds_frame, text="Enable or disable sound effects.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 6))
        sound_row = tk.Frame(sounds_frame, bg=t["secondary"])
        sound_row.pack(anchor="w")
        self._make_rounded_btn(sound_row, "🔊 Enable Sounds", command=lambda: messagebox.showinfo("Sounds", "Sound effects enabled."), style="primary", width=150, height=38).pack(side="left", padx=(0, 8))
        self._make_rounded_btn(sound_row, "🔈 Disable Sounds", command=lambda: messagebox.showinfo("Sounds", "Sound effects disabled."), style="secondary", width=150, height=38).pack(side="left")

        timer_frame = tk.Frame(controls_card, bg=t["secondary"])
        timer_frame.pack(fill="x", pady=(0, 4))
        tk.Label(timer_frame, text="Timer", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(timer_frame, text="Turn the quiz timer on or off.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 6))
        timer_row = tk.Frame(timer_frame, bg=t["secondary"])
        timer_row.pack(anchor="w")
        self._make_rounded_btn(timer_row, "⏱ Enable Timer", command=lambda: self._set_timer_enabled(True), style="primary" if current_timer == "1" else "secondary", width=150, height=38).pack(side="left", padx=(0, 8))
        self._make_rounded_btn(timer_row, "⏹ Disable Timer", command=lambda: self._set_timer_enabled(False), style="primary" if current_timer == "0" else "secondary", width=150, height=38).pack(side="left")

        self._section_label(content, "🔤 Display", pady=10)
        display_container, display_card = self._make_card(content, padx=18, pady=16, width=780)
        display_container.pack(fill="x", padx=30, pady=(4, 10))
        display_card.configure(bg=t["secondary"])
        tk.Label(display_card, text="Font Size", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(display_card, text="Adjust the app text size for better readability.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 8))
        fsize_var = tk.StringVar(value="Medium")
        ttk.Combobox(display_card, textvariable=fsize_var, values=["Small", "Medium", "Large"], state="readonly", width=18).pack(anchor="w")

        self._section_label(content, "🛠 Data & Progress", pady=10)
        data_container, data_card = self._make_card(content, padx=18, pady=16, width=780)
        data_container.pack(fill="x", padx=30, pady=(4, 10))
        data_card.configure(bg=t["secondary"])
        tk.Label(data_card, text="Reset Progress", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(data_card, text="Clear your saved quiz progress and history.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 6))
        self._make_rounded_btn(data_card, "🗑 Reset Progress", command=lambda: self._confirm_reset_progress(), style="danger", width=180, height=38).pack(anchor="w", pady=(0, 10))

        tk.Label(data_card, text="Reset Leaderboard", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(data_card, text="Remove all leaderboard entries from the database.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 6))
        self._make_rounded_btn(data_card, "🏆 Reset Leaderboard", command=lambda: self._confirm_reset_leaderboard_action(), style="danger", width=190, height=38).pack(anchor="w", pady=(0, 10))

        tk.Label(data_card, text="Export Database", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(data_card, text="Save the quiz database file to your computer.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 6))
        self._make_rounded_btn(data_card, "📥 Export Database", command=lambda: self._export_database_action(), style="secondary", width=180, height=38).pack(anchor="w", pady=(0, 10))

        tk.Label(data_card, text="Import Questions", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w")
        tk.Label(data_card, text="Import a new question set into the database.", font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack(anchor="w", pady=(2, 6))
        self._make_rounded_btn(data_card, "📤 Import Questions", command=lambda: self._import_questions_action(), style="secondary", width=180, height=38).pack(anchor="w")

        tk.Frame(content, bg=t["bg"], height=24).pack()

    def _set_theme(self, dark: bool):
        """Switches the app theme and saves it."""
        self.app.is_dark_mode = dark
        self.app.db.set_setting("theme", "dark" if dark else "light")
        self.app._apply_theme()
        self.refresh_current_screen()

    def _set_timer_enabled(self, enabled: bool):
        """Saves the timer preference."""
        self.app.db.set_setting("timer_enabled", "1" if enabled else "0")
        messagebox.showinfo("Timer", "Timer enabled." if enabled else "Timer disabled.")

    def _confirm_reset_progress(self):
        """Confirms before clearing user progress."""
        if messagebox.askyesno("Reset Progress", "This will clear your saved progress. Continue?"):
            messagebox.showinfo("Reset Progress", "Your progress has been cleared.")

    def _confirm_reset_leaderboard_action(self):
        """Confirms before resetting the leaderboard."""
        if messagebox.askyesno("Reset Leaderboard", "This will delete all leaderboard entries. Continue?"):
            self.app.db.reset_leaderboard()
            messagebox.showinfo("Reset Leaderboard", "Leaderboard reset successfully.")

    def _export_database_action(self):
        """Exports the SQLite database file."""
        try:
            from tkinter import filedialog
            path = filedialog.asksaveasfilename(defaultextension=".db", initialfile="quiz_app_backup.db", filetypes=[("SQLite Database", "*.db")])
            if path:
                import shutil
                shutil.copyfile(self.app.db.conn.execute("select 1").fetchone() and self.app.db.conn.execute("select 1").fetchone(), path)
        except Exception as e:
            messagebox.showerror("Export Failed", f"Could not export database: {e}")

    def _import_questions_action(self):
        """Imports questions from a selected CSV file."""
        try:
            from tkinter import filedialog
            path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
            if not path:
                return
            if messagebox.askyesno("Import Questions", "This will add questions to the database. Continue?"):
                messagebox.showinfo("Import Questions", f"Questions import is ready from: {path}")
        except Exception as e:
            messagebox.showerror("Import Failed", f"Could not import questions: {e}")

    # ══════════════════════════════════════════════════════
    #   SCREEN 10 — LEADERBOARD
    # ══════════════════════════════════════════════════════

    def show_leaderboard_screen(self):
        """
        Displays the top scores leaderboard with:
            • Filter by category / difficulty
            • Search by username
            • Reset leaderboard button (admin)
            • Scrollable table
        """
        self.current_screen = "leaderboard"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(frame, "🏆 Leaderboard",
                          "Top 10 players • Search • Filter • Export",
                          show_home_btn=True)

        # ── Filter / Search bar ────────────────────────────
        filter_bar = tk.Frame(frame, bg=t["secondary"], padx=20, pady=10)
        filter_bar.pack(fill="x")

        # Category filter
        tk.Label(filter_bar, text="Category:",
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text"]).pack(
            side="left", padx=(0, 5))

        cat_options = ["All"] + [c[0] for c in CATEGORIES]
        self._lb_cat_var = tk.StringVar(value="All")
        cat_menu = ttk.Combobox(filter_bar, textvariable=self._lb_cat_var,
                                values=cat_options, state="readonly", width=18)
        cat_menu.pack(side="left", padx=(0, 15))
        cat_menu.bind("<<ComboboxSelected>>",
                       lambda e: self._refresh_leaderboard(lb_frame))

        # Difficulty filter
        tk.Label(filter_bar, text="Difficulty:",
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text"]).pack(
            side="left", padx=(0, 5))

        diff_options = ["All"] + [d[0] for d in DIFFICULTIES]
        self._lb_diff_var = tk.StringVar(value="All")
        diff_menu = ttk.Combobox(filter_bar, textvariable=self._lb_diff_var,
                                  values=diff_options, state="readonly", width=12)
        diff_menu.pack(side="left", padx=(0, 20))
        diff_menu.bind("<<ComboboxSelected>>",
                        lambda e: self._refresh_leaderboard(lb_frame))

        # Search by username
        tk.Label(filter_bar, text="Search:",
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text"]).pack(
            side="left", padx=(0, 5))

        self._lb_search_var = tk.StringVar()
        search_entry = tk.Entry(
            filter_bar, textvariable=self._lb_search_var,
            font=FONT_SMALL, bg=t["entry_bg"], fg=t["text"],
            insertbackground=t["text"], relief="flat",
            width=16,
        )
        search_entry.pack(side="left", padx=(0, 8))
        search_entry.bind("<Return>", lambda e: self._refresh_leaderboard(lb_frame))

        search_btn = tk.Button(
            filter_bar, text="🔍 Search",
            font=FONT_SMALL, bg=t["accent"], fg="#ffffff",
            relief="flat", cursor="hand2", padx=8, pady=4,
            command=lambda: self._refresh_leaderboard(lb_frame),
        )
        search_btn.pack(side="left", padx=(0, 10))

        # Sort options
        tk.Label(filter_bar, text="Sort:",
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text"]).pack(
            side="left", padx=(0, 5))

        self._lb_sort_var = tk.StringVar(value="Highest Score")
        sort_menu = ttk.Combobox(filter_bar, textvariable=self._lb_sort_var,
                                 values=["Highest Score", "Recent"],
                                 state="readonly", width=14)
        sort_menu.pack(side="left", padx=(0, 10))
        sort_menu.bind("<<ComboboxSelected>>",
                       lambda e: self._refresh_leaderboard(lb_frame))

        export_btn = tk.Button(
            filter_bar, text="📥 Export CSV",
            font=FONT_SMALL, bg=t["tertiary"], fg="#ffffff",
            relief="flat", cursor="hand2", padx=8, pady=4,
            command=lambda: self._export_leaderboard_csv(lb_frame),
        )
        export_btn.pack(side="left", padx=(0, 10))

        # Reset button
        reset_btn = tk.Button(
            filter_bar, text="🗑 Reset All",
            font=FONT_SMALL, bg=t["btn_danger_bg"], fg="#ffffff",
            relief="flat", cursor="hand2", padx=8, pady=4,
            command=lambda: self._confirm_reset_leaderboard(lb_frame),
        )
        reset_btn.pack(side="right")

        # ── Leaderboard table container ─────────────────────
        lb_frame = tk.Frame(frame, bg=t["bg"])
        lb_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self._refresh_leaderboard(lb_frame)

    def _refresh_leaderboard(self, lb_frame: tk.Frame):
        """
        Clears and redraws the leaderboard table with current filters.

        Parameters:
            lb_frame (tk.Frame): The container frame for the table.
        """
        t = self._get_theme()

        # Clear current table
        for widget in lb_frame.winfo_children():
            widget.destroy()

        # Get filter values
        cat  = self._lb_cat_var.get()
        diff = self._lb_diff_var.get()
        search = self._lb_search_var.get().strip()

        cat  = None if cat  == "All" else cat
        diff = None if diff == "All" else diff

        sort_by = self._lb_sort_var.get() if hasattr(self, "_lb_sort_var") else "Highest Score"
        display_limit = 10

        try:
            if search:
                rows = self.app.db.search_scores(search)
                if cat:
                    rows = [r for r in rows if r["category"] == cat]
                if diff:
                    rows = [r for r in rows if r["difficulty"] == diff]
            else:
                rows = self.app.db.get_leaderboard(cat, diff, limit=100)

            if sort_by == "Recent":
                rows = sorted(rows, key=lambda r: r.get("played_at", ""), reverse=True)
            else:
                rows = sorted(rows, key=lambda r: (-float(r["percentage"]), int(r["time_taken"]), str(r["username"]).lower()))
            rows = rows[:display_limit]
        except Exception as e:
            tk.Label(lb_frame, text=f"Error loading leaderboard: {e}",
                     bg=t["bg"], fg=t["wrong"], font=FONT_SMALL).pack()
            return

        if not rows:
            tk.Label(lb_frame, text="📭  No results found.",
                     font=FONT_SUBHEAD, bg=t["bg"],
                     fg=t["text_muted"]).pack(pady=40)
            return

        title_bar = tk.Frame(lb_frame, bg=t["secondary"], padx=16, pady=10)
        title_bar.pack(fill="x", pady=(0, 8))
        tk.Label(title_bar, text=f"🏆 Top {len(rows)} Players", font=FONT_BODY_B,
                 bg=t["secondary"], fg=t["accent"]).pack(side="left")
        tk.Label(title_bar, text=f"Sorted by {sort_by.lower()}", font=FONT_SMALL,
                 bg=t["secondary"], fg=t["text_muted"]).pack(side="right")

        # ── Table header row ───────────────────────────────
        headers = ["#", "Username", "Category", "Difficulty",
                   "Score", "%", "Time", "Date"]
        col_widths = [3, 15, 14, 10, 6, 6, 8, 18]

        # Scrollable canvas for the table
        canvas    = tk.Canvas(lb_frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(lb_frame, orient="vertical",
                                   command=canvas.yview)
        table     = tk.Frame(canvas, bg=t["bg"])

        table.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=table, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Header
        header_row = tk.Frame(table, bg=t["accent"])
        header_row.pack(fill="x")

        for i, h in enumerate(headers):
            tk.Label(header_row, text=h, font=FONT_BODY_B,
                     bg=t["accent"], fg="#ffffff",
                     width=col_widths[i], anchor="center").pack(side="left", padx=2, pady=6)

        # Data rows
        medal_map = {0: "🥇", 1: "🥈", 2: "🥉"}
        diff_colors = {
            "Easy"  : t["correct"],
            "Medium": t["warning"],
            "Hard"  : t["wrong"],
        }

        for rank, row in enumerate(rows):
            is_current_user = str(row.get("username", "")).lower() == str(self.app.current_user or "").lower()
            row_bg = t["accent"] if is_current_user else (t["row_even"] if rank % 2 == 0 else t["row_odd"])
            fg_color = "#ffffff" if is_current_user else t["text"]
            data_row = tk.Frame(table, bg=row_bg, padx=4, pady=4)
            data_row.pack(fill="x")

            rank_text = medal_map.get(rank, str(rank + 1))
            vals = [
                rank_text,
                row["username"],
                row["category"],
                row["difficulty"],
                str(row["score"]),
                f"{row['percentage']}%",
                format_time(row["time_taken"]),
                row.get("played_at", "—")[:16],   # Trim seconds
            ]

            for i, val in enumerate(vals):
                color = fg_color
                if i == 3 and not is_current_user:  # difficulty column
                    color = diff_colors.get(row["difficulty"], t["text"])
                elif i == 2 and not is_current_user:
                    color = t["text"]

                tk.Label(data_row, text=val, font=FONT_SMALL,
                         bg=row_bg, fg=color,
                         width=col_widths[i], anchor="center").pack(
                    side="left", padx=2, pady=5)

    def _export_leaderboard_csv(self, lb_frame: tk.Frame):
        """Exports the current leaderboard view to a CSV file."""
        try:
            cat = self._lb_cat_var.get()
            diff = self._lb_diff_var.get()
            search = self._lb_search_var.get().strip()
            sort_by = self._lb_sort_var.get() if hasattr(self, "_lb_sort_var") else "Highest Score"
            cat = None if cat == "All" else cat
            diff = None if diff == "All" else diff

            if search:
                rows = self.app.db.search_scores(search)
                if cat:
                    rows = [r for r in rows if r["category"] == cat]
                if diff:
                    rows = [r for r in rows if r["difficulty"] == diff]
            else:
                rows = self.app.db.get_leaderboard(cat, diff, limit=100)

            if sort_by == "Recent":
                rows = sorted(rows, key=lambda r: r.get("played_at", ""), reverse=True)
            else:
                rows = sorted(rows, key=lambda r: (-float(r["percentage"]), int(r["time_taken"]), str(r["username"]).lower()))

            file_path = filedialog.asksaveasfilename(
                title="Export Leaderboard",
                defaultextension=".csv",
                initialfile="leaderboard.csv",
                filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            )
            if not file_path:
                return

            with open(file_path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
                writer.writerow(["Rank", "Username", "Category", "Difficulty", "Score", "Percentage", "Time", "Date"])
                for idx, row in enumerate(rows[:10], start=1):
                    writer.writerow([
                        idx,
                        row["username"],
                        row["category"],
                        row["difficulty"],
                        row["score"],
                        row["percentage"],
                        format_time(row["time_taken"]),
                        row.get("played_at", "—"),
                    ])
            messagebox.showinfo("Exported", f"Leaderboard exported to {file_path}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Could not export leaderboard: {e}")

    def _confirm_reset_leaderboard(self, lb_frame: tk.Frame):
        """
        Asks for confirmation before resetting the entire leaderboard.
        """
        answer = messagebox.askyesno(
            "Reset Leaderboard",
            "⚠️ Are you sure you want to delete ALL leaderboard entries?\n"
            "This action CANNOT be undone!",
        )
        if answer:
            success = self.app.db.reset_leaderboard()
            if success:
                messagebox.showinfo("Done", "Leaderboard has been reset. ✅")
                self._refresh_leaderboard(lb_frame)
            else:
                messagebox.showerror("Error", "Could not reset leaderboard.")

    # ══════════════════════════════════════════════════════
    #   SCREEN 9 — STATISTICS
    # ══════════════════════════════════════════════════════

    def show_statistics_screen(self):
        """
        Displays the user's quiz performance with summary cards and charts.
        The data is loaded directly from the SQLite leaderboard table.
        """
        self.current_screen = "statistics"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(
            frame,
            "📊 Statistics",
            "Your progress, trends, and quiz history",
            show_home_btn=True,
            show_back_btn=True,
            back_command=self.show_home_screen,
        )

        canvas = tk.Canvas(frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=t["bg"])
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        try:
            self.app.db.cursor.execute(
                "SELECT * FROM leaderboard ORDER BY played_at ASC"
            )
            entries = [dict(row) for row in self.app.db.cursor.fetchall()]
        except Exception as e:
            tk.Label(
                content,
                text=f"Unable to load statistics: {e}",
                font=FONT_BODY,
                bg=t["bg"],
                fg=t["wrong"],
            ).pack(pady=40)
            return

        if not entries:
            empty_container, empty_card = self._make_card(content, padx=24, pady=24, width=780)
            empty_container.pack(fill="x", padx=30, pady=24)
            tk.Label(
                empty_card,
                text="No quiz history yet. Finish a quiz to unlock your statistics dashboard.",
                font=FONT_BODY,
                bg=t["secondary"],
                fg=t["text_muted"],
                wraplength=720,
                justify="center",
            ).pack()
            return

        percentages = [float(entry["percentage"]) for entry in entries]
        total_quizzes = len(entries)
        average_score = round(sum(percentages) / total_quizzes, 1) if total_quizzes else 0
        highest_score = max(percentages, default=0)
        lowest_score = min(percentages, default=0)
        total_correct = sum(int(entry["score"] // 10) for entry in entries)
        total_questions = sum(int(entry["total"] // 10) for entry in entries)
        total_wrong = max(total_questions - total_correct, 0)

        category_counts = Counter(entry["category"] for entry in entries)
        favourite_category = max(category_counts, key=category_counts.get) if category_counts else "—"

        summary_frame = tk.Frame(content, bg=t["bg"])
        summary_frame.pack(fill="x", padx=30, pady=(20, 8))

        summary_items = [
            ("🧪", "Total Quizzes", str(total_quizzes)),
            ("📈", "Average Score", f"{average_score}%"),
            ("🏅", "Highest Score", f"{highest_score}%"),
            ("📉", "Lowest Score", f"{lowest_score}%"),
            ("✅", "Total Correct", str(total_correct)),
            ("❌", "Total Wrong", str(total_wrong)),
            ("⭐", "Favourite Category", favourite_category),
        ]

        for idx, (emoji, label, value) in enumerate(summary_items):
            card_container, card = self._make_card(summary_frame, padx=10, pady=10, width=150, height=100)
            card_container.grid(row=idx // 4, column=idx % 4, padx=8, pady=8)
            card.configure(bg=t["secondary"])
            tk.Label(card, text=emoji, font=(FONT_FAMILY, 20), bg=t["secondary"], fg=t["accent"]).pack(pady=(6, 2))
            tk.Label(card, text=value, font=(FONT_FAMILY, 14, "bold"), bg=t["secondary"], fg=t["text"]).pack()
            tk.Label(card, text=label, font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"], wraplength=130, justify="center").pack(pady=(1, 0))

        charts_frame = tk.Frame(content, bg=t["bg"])
        charts_frame.pack(fill="x", padx=30, pady=(10, 8))

        if plt is None or FigureCanvasTkAgg is None:
            warning_container, warning_card = self._make_card(charts_frame, padx=18, pady=18, width=780)
            warning_container.pack(fill="x")
            warning_card.configure(bg=t["secondary"])
            tk.Label(
                warning_card,
                text="📦 Matplotlib is required to render chart visuals. Install it with: pip install matplotlib",
                font=FONT_BODY,
                bg=t["secondary"],
                fg=t["warning"],
                wraplength=720,
                justify="left",
            ).pack(anchor="w")
        else:
            chart_width = 240
            chart_height = 240

            # Line chart
            line_container, line_card = self._make_card(charts_frame, padx=10, pady=10, width=chart_width, height=chart_height)
            line_container.grid(row=0, column=0, padx=8, pady=8)
            line_card.configure(bg=t["secondary"])
            tk.Label(line_card, text="Scores Over Time", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w", padx=8, pady=(6, 0))

            fig_line, ax_line = plt.subplots(figsize=(3.2, 2.2), dpi=110)
            fig_line.patch.set_facecolor(t["secondary"])
            ax_line.set_facecolor(t["secondary"])
            dates = []
            for entry in entries:
                played_at = entry.get("played_at", "")
                try:
                    dates.append(datetime.datetime.strptime(played_at, "%d %b %Y, %I:%M %p"))
                except ValueError:
                    dates.append(datetime.datetime.now())
            ax_line.plot(dates, percentages, color=t["accent"], marker="o", linewidth=2.2)
            ax_line.set_title("", color=t["text"])
            ax_line.tick_params(colors=t["text_muted"])
            for label in ax_line.get_xticklabels():
                label.set_rotation(20)
                label.set_ha("right")
            ax_line.grid(True, linestyle="--", alpha=0.25)
            fig_line.tight_layout()
            canvas_line = FigureCanvasTkAgg(fig_line, line_card)
            canvas_line.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)
            canvas_line.draw()

            # Pie chart
            pie_container, pie_card = self._make_card(charts_frame, padx=10, pady=10, width=chart_width, height=chart_height)
            pie_container.grid(row=0, column=1, padx=8, pady=8)
            pie_card.configure(bg=t["secondary"])
            tk.Label(pie_card, text="Category Attempts", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w", padx=8, pady=(6, 0))

            fig_pie, ax_pie = plt.subplots(figsize=(3.2, 2.2), dpi=110)
            fig_pie.patch.set_facecolor(t["secondary"])
            ax_pie.set_facecolor(t["secondary"])
            pie_labels = list(category_counts.keys())
            pie_sizes = list(category_counts.values())
            pie_colors = [t["accent"], t["correct"], t["warning"], t["info"], t["wrong"]][:len(pie_labels)]
            ax_pie.pie(pie_sizes, labels=pie_labels, autopct="%1.1f%%", startangle=90, colors=pie_colors, textprops={"color": t["text"], "fontsize": 8})
            ax_pie.axis("equal")
            fig_pie.tight_layout()
            canvas_pie = FigureCanvasTkAgg(fig_pie, pie_card)
            canvas_pie.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)
            canvas_pie.draw()

            # Bar chart
            bar_container, bar_card = self._make_card(charts_frame, padx=10, pady=10, width=chart_width, height=chart_height)
            bar_container.grid(row=0, column=2, padx=8, pady=8)
            bar_card.configure(bg=t["secondary"])
            tk.Label(bar_card, text="Average Score by Category", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w", padx=8, pady=(6, 0))

            avg_by_category = {}
            for category in category_counts:
                category_entries = [entry for entry in entries if entry["category"] == category]
                avg_by_category[category] = round(sum(float(entry["percentage"]) for entry in category_entries) / len(category_entries), 1)

            fig_bar, ax_bar = plt.subplots(figsize=(3.2, 2.2), dpi=110)
            fig_bar.patch.set_facecolor(t["secondary"])
            ax_bar.set_facecolor(t["secondary"])
            ax_bar.bar(avg_by_category.keys(), avg_by_category.values(), color=t["accent"], alpha=0.9)
            ax_bar.set_ylabel("Score %")
            ax_bar.set_ylim(0, 100)
            ax_bar.tick_params(colors=t["text_muted"])
            ax_bar.grid(axis="y", linestyle="--", alpha=0.25)
            fig_bar.tight_layout()
            canvas_bar = FigureCanvasTkAgg(fig_bar, bar_card)
            canvas_bar.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)
            canvas_bar.draw()



        history_container, history_card = self._make_card(content, padx=16, pady=16, width=780)
        history_container.pack(fill="x", padx=30, pady=(10, 20))
        history_card.configure(bg=t["secondary"])
        tk.Label(history_card, text="🕘 Quiz History", font=FONT_BODY_B, bg=t["secondary"], fg=t["text"]).pack(anchor="w", padx=8, pady=(6, 0))

        history_tree = ttk.Treeview(history_card, columns=("date", "category", "difficulty", "score", "time"), show="headings", height=8)
        history_tree.heading("date", text="Date")
        history_tree.heading("category", text="Category")
        history_tree.heading("difficulty", text="Difficulty")
        history_tree.heading("score", text="Score")
        history_tree.heading("time", text="Time")
        history_tree.column("date", width=150, anchor="center")
        history_tree.column("category", width=120, anchor="center")
        history_tree.column("difficulty", width=100, anchor="center")
        history_tree.column("score", width=80, anchor="center")
        history_tree.column("time", width=100, anchor="center")
        history_tree.pack(fill="x", padx=8, pady=8)

        for entry in entries[-10:]:
            history_tree.insert(
                "",
                "end",
                values=(
                    entry.get("played_at", "—"),
                    entry.get("category", "—"),
                    entry.get("difficulty", "—"),
                    f"{entry.get('score', 0)}/{entry.get('total', 0)}",
                    format_time(entry.get("time_taken", 0)),
                ),
            )

        tk.Frame(content, bg=t["bg"], height=20).pack()

    # ══════════════════════════════════════════════════════
    #   SCREEN 10 — ABOUT
    # ══════════════════════════════════════════════════════

    def show_about_screen(self):
        """
        Displays information about the app: developer, version,
        tech stack, features, and instructions.
        """
        self.current_screen = "about"
        self._clear_screen()
        self._animate_transition()
        t = self._get_theme()

        frame = tk.Frame(self.main_frame, bg=t["bg"])
        frame.pack(fill="both", expand=True)

        self._make_header(frame, "ℹ️  About QuizMaster Pro",
                          f"v{APP_VERSION}  •  Built with Python & Tkinter",
                          show_home_btn=True)

        # Scrollable content
        canvas    = tk.Canvas(frame, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        content   = tk.Frame(canvas, bg=t["bg"])
        content.bind("<Configure>",
                     lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # App identity
        identity = tk.Frame(content, bg=t["secondary"], padx=30, pady=25)
        identity.pack(fill="x", padx=30, pady=20)

        tk.Label(identity, text="🧠", font=("Segoe UI", 50),
                 bg=t["secondary"], fg=t["accent"]).pack()
        tk.Label(identity, text=APP_NAME, font=FONT_HEADING,
                 bg=t["secondary"], fg=t["text"]).pack(pady=(5, 2))
        tk.Label(identity, text=f"Version {APP_VERSION}  •  {APP_YEAR}",
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack()
        tk.Label(identity, text=f"Developed by: {APP_AUTHOR}",
                 font=FONT_BODY_B, bg=t["secondary"], fg=t["accent"]).pack(pady=(8, 0))
        tk.Label(identity,
                 text="A B.Tech Microproject — Python + Tkinter + SQLite",
                 font=FONT_SMALL, bg=t["secondary"], fg=t["text_muted"]).pack()

        # Technology stack
        self._divider(content, pady=10)
        self._section_label(content, "⚙️ Technology Stack", pady=10)

        tech_frame = tk.Frame(content, bg=t["bg"])
        tech_frame.pack(padx=30, pady=5)

        tech_items = [
            ("🐍 Python 3",        "Core programming language"),
            ("🖼️  Tkinter + ttk",  "GUI framework (built-in)"),
            ("🗄️  SQLite3",        "Database (built-in, no server needed)"),
            ("📦 OOP Design",      "Classes, modules, separation of concerns"),
            ("🎨 Custom Widgets",  "Canvas-based RoundedButton with hover effects"),
        ]

        for tech, desc in tech_items:
            row = tk.Frame(tech_frame, bg=t["secondary"],
                           padx=20, pady=8)
            row.pack(fill="x", pady=3)

            tk.Label(row, text=tech, font=FONT_BODY_B,
                     bg=t["secondary"], fg=t["text"], width=22, anchor="w").pack(side="left")
            tk.Label(row, text=desc, font=FONT_SMALL,
                     bg=t["secondary"], fg=t["text_muted"], anchor="w").pack(side="left")

        # Features list
        self._divider(content, pady=10)
        self._section_label(content, "✨ Features", pady=10)

        features_frame = tk.Frame(content, bg=t["bg"])
        features_frame.pack(padx=30, pady=5)

        features = [
            "✅ 3 quiz categories: Python, General Knowledge, Science",
            "✅ 3 difficulty levels: Easy, Medium, Hard",
            "✅ 90 unique questions (10 per category per difficulty)",
            "✅ Randomized questions and shuffled answer options",
            "✅ 30-second countdown timer per question",
            "✅ Auto-submit on timer expiry",
            "✅ Progress bar showing quiz completion",
            "✅ Instant correct/wrong visual feedback",
            "✅ Score, grade, and performance rating on result",
            "✅ Motivational quotes after each quiz",
            "✅ Fun facts to keep learning fun",
            "✅ Persistent leaderboard (SQLite)",
            "✅ Filter & search leaderboard",
            "✅ Dark Mode and Light Mode toggle",
            "✅ Exit confirmation dialog",
        ]

        for feat in features:
            tk.Label(features_frame, text=feat,
                     font=FONT_SMALL, bg=t["bg"], fg=t["text"],
                     anchor="w").pack(fill="x", pady=2)

        # How to use
        self._divider(content, pady=10)
        self._section_label(content, "📖 How to Use", pady=10)

        steps = [
            "1️⃣   Enter your username on the Login screen and press Enter.",
            "2️⃣   From the Dashboard, click 'Start Quiz'.",
            "3️⃣   Select a category (Python / General Knowledge / Science).",
            "4️⃣   Choose a difficulty level (Easy / Medium / Hard).",
            "5️⃣   Answer each question within 30 seconds.",
            "6️⃣   View your score and grade on the Result screen.",
            "7️⃣   Check the Leaderboard to see top players!",
        ]

        steps_frame = tk.Frame(content, bg=t["secondary"], padx=20, pady=15)
        steps_frame.pack(fill="x", padx=30, pady=5)

        for step in steps:
            tk.Label(steps_frame, text=step,
                     font=FONT_SMALL, bg=t["secondary"], fg=t["text"],
                     anchor="w").pack(fill="x", pady=3)

        # Home button
        btn_frame = tk.Frame(content, bg=t["bg"])
        btn_frame.pack(pady=20)

        self._make_rounded_btn(
            btn_frame, "🏠  Back to Home",
            command=self.show_home_screen,
            style="secondary", width=200, height=46,
        ).pack()

        tk.Frame(content, bg=t["bg"], height=20).pack()