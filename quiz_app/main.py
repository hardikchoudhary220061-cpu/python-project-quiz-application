"""
============================================================
  QUIZ APPLICATION — main.py
  Entry Point of the Application
============================================================
  Project   : Quiz Application (B.Tech Microproject)
  Language  : Python 3
  GUI       : Tkinter + ttk
  Database  : SQLite3
  Author    : [Your Name]
  Date      : 2026
============================================================

  HOW THIS FILE WORKS:
  ─────────────────────
  1. Imports all necessary modules.
  2. Defines the QuizApp class that owns the Tkinter root window.
  3. On startup:
       • Initializes the SQLite database (creates tables + seeds questions).
       • Sets up the main window (title, size, icon).
       • Applies the default theme (dark mode).
       • Launches the Welcome Screen.
  4. Runs the Tkinter main event loop.

  This file should be RUN directly to start the application:
      python main.py
============================================================
"""

# ── Standard Library Imports ──────────────────────────────
import tkinter as tk                 # Core GUI framework
from tkinter import ttk              # Themed widgets (modern look)
from tkinter import messagebox       # Pop-up dialogs
import sys                           # System operations (exit, etc.)
import os                            # OS-level path operations
import ctypes                        # For Windows DPI fix

# ── Windows DPI Awareness Fix ─────────────────────────────
# On Windows with high-DPI / 4K screens, Tkinter windows can
# appear blurry or scaled incorrectly. This line tells Windows
# to treat the app as DPI-aware, giving a crisp, sharp window.
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # PROCESS_SYSTEM_DPI_AWARE
except Exception:
    pass  # Non-Windows systems will just skip this safely

# ── Project Module Imports ────────────────────────────────
# These modules are in the same folder; each has a clear role.
# They are generated one by one; guarded imports prevent crash
# if a module isn't created yet during development.

from constants import (               # App-wide settings & theme colors
    APP_NAME,
    APP_VERSION,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    DARK_THEME,
    LIGHT_THEME,
    FONT_FAMILY,
)

try:
    from database import DatabaseManager  # Handles all SQLite operations
except ImportError:
    raise SystemExit(
        "[ERROR] database.py not found.\n"
        "Please generate database.py before running the app."
    )

try:
    from ui import AppUI                  # Handles all screen/UI rendering
except ImportError:
    raise SystemExit(
        "[ERROR] ui.py not found.\n"
        "Please generate ui.py before running the app."
    )


# ══════════════════════════════════════════════════════════
#   QuizApp — Main Application Controller Class
# ══════════════════════════════════════════════════════════
class QuizApp:
    """
    Root controller for the Quiz Application.

    Responsibilities:
    ─────────────────
    • Owns the Tkinter root window.
    • Holds the current theme (dark/light) as shared app state.
    • Holds the current logged-in user.
    • Creates and wires up the DatabaseManager and AppUI.
    • Provides toggle_theme() so any screen can switch modes.
    • Provides clean_exit() for a graceful shutdown with confirmation.
    """

    def __init__(self, root: tk.Tk):
        """
        Constructor — called once when the app starts.

        Parameters:
            root (tk.Tk): The main Tkinter window object.
        """
        self.root = root                 # Store reference to the Tk window
        self.current_user = None         # Will store username after login
        self.is_dark_mode = True         # Default: start in dark mode

        # ── Step 1: Configure the main window ─────────────
        self._configure_window()

        # ── Step 2: Initialize the database ───────────────
        # Creates quiz_app.db in the same folder if it doesn't exist,
        # creates tables, and inserts sample questions on first run.
        self.db = DatabaseManager()
        self.db.initialize()

        # ── Step 3: Set up the UI controller ──────────────
        # AppUI manages which screen is shown; it gets a reference
        # to this QuizApp instance so it can read/write shared state.
        self.ui = AppUI(self)

        # ── Step 4: Apply ttk theme styles ────────────────
        self._apply_theme()

        # ── Step 5: Show the Welcome (splash) screen ──────
        self.ui.show_welcome_screen()

        # ── Step 6: Handle the window close button (X) ────
        self.root.protocol("WM_DELETE_WINDOW", self.clean_exit)

    # ──────────────────────────────────────────────────────
    #   Window Configuration
    # ──────────────────────────────────────────────────────
    def _configure_window(self):
        """
        Sets the title, size, position, and minimum dimensions
        of the main Tkinter window.
        """
        self.root.title(f"{APP_NAME} v{APP_VERSION}")

        # Center the window on the user's screen
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - WINDOW_WIDTH) // 2
        y = (screen_h - WINDOW_HEIGHT) // 2
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")

        # Prevent the window from being resized too small
        self.root.minsize(800, 600)

        # Remove default Tk icon (we'll set a custom one if available)
        icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except Exception:
                pass  # If icon fails, just continue without it

    # ──────────────────────────────────────────────────────
    #   Theme Management
    # ──────────────────────────────────────────────────────
    def _apply_theme(self):
        """
        Applies the current theme (dark or light) to the Tkinter
        ttk style engine. Called once on startup and again
        every time the user toggles the theme.
        """
        theme = DARK_THEME if self.is_dark_mode else LIGHT_THEME

        # Set the root window background
        self.root.configure(bg=theme["bg"])

        # Use ttk.Style to restyle built-in widgets
        style = ttk.Style(self.root)

        # 'clam' is a cross-platform ttk theme that allows more customization
        style.theme_use("clam")

        # ── General Frame & Label Styles ──
        style.configure(
            "TFrame",
            background=theme["bg"],
        )
        style.configure(
            "TLabel",
            background=theme["bg"],
            foreground=theme["text"],
            font=(FONT_FAMILY, 11),
        )

        # ── Progress Bar Style ──
        style.configure(
            "Horizontal.TProgressbar",
            troughcolor=theme["secondary"],
            background=theme["accent"],
            thickness=12,
        )

        # ── Notebook (tab) Style ──
        style.configure(
            "TNotebook",
            background=theme["bg"],
            borderwidth=0,
        )
        style.configure(
            "TNotebook.Tab",
            background=theme["secondary"],
            foreground=theme["text"],
            padding=[12, 6],
            font=(FONT_FAMILY, 10, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", theme["accent"])],
            foreground=[("selected", "#ffffff")],
        )

    def toggle_theme(self):
        """
        Flips between dark mode and light mode.
        Called from the UI when the user clicks the theme toggle button.
        After switching, it re-applies ttk styles and refreshes
        the currently visible screen.
        """
        self.is_dark_mode = not self.is_dark_mode  # Flip the flag
        self._apply_theme()                         # Re-apply ttk styles
        self.ui.refresh_current_screen()            # Redraw current screen

    # ──────────────────────────────────────────────────────
    #   Theme Property (convenient shortcut)
    # ──────────────────────────────────────────────────────
    @property
    def theme(self) -> dict:
        """
        Returns the currently active theme dictionary.
        Any screen can call:  self.app.theme["bg"]  etc.
        """
        return DARK_THEME if self.is_dark_mode else LIGHT_THEME

    # ──────────────────────────────────────────────────────
    #   Graceful Exit
    # ──────────────────────────────────────────────────────
    def clean_exit(self):
        """
        Shows an exit-confirmation dialog before closing.
        Closes the database connection before quitting.
        Called when the user clicks the window's [X] button
        or any 'Exit' button inside the app.
        """
        # Ask the user to confirm before exiting
        answer = messagebox.askyesno(
            title="Exit Confirmation",
            message="Are you sure you want to exit the Quiz App?",
        )
        if answer:
            # Close the database connection cleanly
            self.db.close()
            # Destroy the Tkinter window and end the program
            self.root.destroy()
            sys.exit(0)


# ══════════════════════════════════════════════════════════
#   Application Entry Point
# ══════════════════════════════════════════════════════════
def main():
    """
    Creates the Tkinter root window, instantiates QuizApp,
    and starts the event loop.

    The 'if __name__ == "__main__"' guard below ensures this
    only runs when the file is executed directly (not imported).
    """
    # Create the main Tkinter window
    root = tk.Tk()

    # Instantiate the application controller
    app = QuizApp(root)

    # ── Force window to appear on top ─────────────────────
    # Raises the window above all other open windows so it is
    # immediately visible when the app launches.
    root.lift()                          # Raise above other windows
    root.attributes("-topmost", True)    # Temporarily pin to front
    root.after(800, lambda: root.attributes("-topmost", False))  # Release after 0.8s
    root.focus_force()                   # Grab keyboard focus

    # Start the Tkinter event loop — the app runs until the window is closed
    root.mainloop()


# ── Script Guard ──────────────────────────────────────────
# Ensures main() is only called when this file is run directly.
# If another file imports main.py, main() will NOT auto-execute.
if __name__ == "__main__":
    main()
