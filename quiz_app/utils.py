"""
============================================================
  QUIZ APPLICATION — utils.py
  Utility Functions & Helper Data
============================================================
  HOW THIS FILE WORKS:
  ─────────────────────
  This file contains small but important helper utilities
  used by multiple screens across the app:

    • Motivational quotes — shown on the Result Screen
    • Fun facts          — shown after every quiz
    • Time formatter     — converts seconds → "1m 30s"
    • Performance rating — maps score% → label + emoji
    • Date/time helpers  — consistent timestamp formatting
    • Custom Button      — rounded, hover-effect button widget

  WHY SEPARATE?
  ─────────────────────
  Keeping these here avoids code repetition and keeps
  database.py, quiz.py and ui.py focused on their own jobs.
============================================================
"""

# ── Standard Library Imports ──────────────────────────────
import tkinter as tk                  # For the custom RoundedButton widget
import random                         # For picking random quotes/facts
import datetime                       # For date/time formatting

# ── Project Imports ───────────────────────────────────────
from constants import (
    PERFORMANCE_THRESHOLDS,
    PERFORMANCE_EMOJIS,
    FONT_BUTTON,
)


# ══════════════════════════════════════════════════════════
#   MOTIVATIONAL QUOTES
#   Displayed on the Result Screen after completing a quiz.
# ══════════════════════════════════════════════════════════

MOTIVATIONAL_QUOTES = [
    ("The only way to do great work is to love what you do.", "Steve Jobs"),
    ("Success is not final; failure is not fatal.", "Winston Churchill"),
    ("It always seems impossible until it's done.", "Nelson Mandela"),
    ("Don't watch the clock; do what it does. Keep going.", "Sam Levenson"),
    ("Believe you can and you're halfway there.", "Theodore Roosevelt"),
    ("The harder you work, the luckier you get.", "Gary Player"),
    ("Knowledge is power. Information is liberating.", "Kofi Annan"),
    ("Every expert was once a beginner.", "Helen Hayes"),
    ("Push yourself, because no one else is going to do it for you.", "Unknown"),
    ("Dream big and dare to fail.", "Norman Vaughan"),
    ("Little by little, one travels far.", "J.R.R. Tolkien"),
    ("Strive for progress, not perfection.", "Unknown"),
    ("An investment in knowledge pays the best interest.", "Benjamin Franklin"),
    ("The mind is not a vessel to be filled, but a fire to be kindled.", "Plutarch"),
    ("Learning never exhausts the mind.", "Leonardo da Vinci"),
    ("Education is the most powerful weapon to change the world.", "Nelson Mandela"),
    ("Success usually comes to those who are too busy to be looking for it.", "Henry David Thoreau"),
    ("Don't let what you cannot do interfere with what you can do.", "John Wooden"),
    ("The beautiful thing about learning is that no one can take it away from you.", "B.B. King"),
    ("Genius is 1% inspiration and 99% perspiration.", "Thomas Edison"),
]


# ══════════════════════════════════════════════════════════
#   FUN FACTS
#   A random fun fact shown after every quiz completion.
#   Keeps the experience engaging and educational.
# ══════════════════════════════════════════════════════════

FUN_FACTS = [
    "🐍 Python was named after Monty Python, not the snake!",
    "🌍 There are about 7,117 languages spoken in the world today.",
    "🔬 A group of flamingos is called a 'flamboyance'.",
    "🧠 The human brain has about 86 billion neurons.",
    "💡 The first computer bug was an actual bug — a moth found in a relay.",
    "🌙 The Moon is moving away from Earth at about 3.8 cm per year.",
    "🐘 Elephants are the only animals that can't jump.",
    "🎵 A day on Venus is longer than a year on Venus.",
    "🐬 Dolphins sleep with one eye open.",
    "🌊 About 71% of Earth's surface is covered by water.",
    "🦷 Tooth enamel is the hardest substance in the human body.",
    "🔭 There are more stars in the universe than grains of sand on Earth.",
    "🌱 Bamboo can grow up to 91 cm (3 feet) in a single day.",
    "🎯 Python code runs about 100x slower than C but is 10x faster to write.",
    "🧪 Hot water freezes faster than cold water — this is the Mpemba effect.",
    "🦋 Butterflies taste with their feet.",
    "📡 Wi-Fi stands for 'Wireless Fidelity'.",
    "🐙 Octopuses have three hearts and blue blood.",
    "🌈 A rainbow is actually a full circle; we see only half from the ground.",
    "🔐 The first computer password was created at MIT in 1961.",
    "🐝 Honeybees can recognize human faces.",
    "🧊 Antarctica is the largest desert in the world.",
    "📱 The first iPhone was released in June 2007.",
    "🎮 The word 'robot' comes from the Czech word 'robota' meaning 'forced labor'.",
    "🌺 There are more possible chess games than atoms in the observable universe.",
]


# ══════════════════════════════════════════════════════════
#   HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════

def get_random_quote() -> tuple:
    """
    Returns a random motivational quote as a (quote, author) tuple.

    Example:
        quote, author = get_random_quote()
        print(f'"{quote}" — {author}')
    """
    return random.choice(MOTIVATIONAL_QUOTES)


def get_random_fact() -> str:
    """
    Returns a random fun fact string (already includes an emoji).

    Example:
        fact = get_random_fact()
        print(fact)
    """
    return random.choice(FUN_FACTS)


def format_time(seconds: int) -> str:
    """
    Converts a duration in seconds to a human-readable string.

    Examples:
        format_time(90)  → "1m 30s"
        format_time(45)  → "45s"
        format_time(0)   → "0s"

    Parameters:
        seconds (int): Number of seconds to format.

    Returns:
        str: Formatted time string.
    """
    if seconds <= 0:
        return "0s"
    minutes = seconds // 60
    secs    = seconds % 60
    if minutes > 0:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


def get_performance(percentage: float) -> tuple:
    """
    Maps a score percentage to a performance label and emoji.

    The PERFORMANCE_THRESHOLDS dict in constants.py defines:
        Excellent ≥ 80%,  Good ≥ 60%,  Average ≥ 40%,  Needs Improvement < 40%

    Parameters:
        percentage (float): Score percentage (0–100).

    Returns:
        tuple: (label: str, emoji: str)
            e.g. ("Excellent", "🏆")
    """
    # Iterate from highest threshold down to find the right label
    for label, threshold in sorted(
        PERFORMANCE_THRESHOLDS.items(), key=lambda x: x[1], reverse=True
    ):
        if percentage >= threshold:
            emoji = PERFORMANCE_EMOJIS.get(label, "")
            return label, emoji

    # Fallback (should never reach here if thresholds include 0)
    return "Needs Improvement", PERFORMANCE_EMOJIS["Needs Improvement"]


def get_grade(percentage: float) -> str:
    """
    Maps a percentage to a letter grade (A+, A, B, C, D, F).

    Parameters:
        percentage (float): Score percentage (0–100).

    Returns:
        str: Letter grade.
    """
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 40:
        return "D"
    else:
        return "F"


def get_current_datetime() -> str:
    """
    Returns the current date and time as a formatted string.
    Used when saving leaderboard entries.

    Returns:
        str: e.g. "07 Jul 2026, 08:30 PM"
    """
    now = datetime.datetime.now()
    return now.strftime("%d %b %Y, %I:%M %p")


def get_current_timestamp() -> str:
    """
    Returns an ISO-format timestamp string for database storage.

    Returns:
        str: e.g. "2026-07-07 20:30:45"
    """
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate_percentage(score: int, total: int) -> float:
    """
    Safely calculates the percentage, avoiding division by zero.

    Parameters:
        score (int): Number of correct answers × points.
        total (int): Maximum possible score.

    Returns:
        float: Percentage rounded to 1 decimal place.
    """
    if total == 0:
        return 0.0
    return round((score / total) * 100, 1)


def validate_username(username: str) -> tuple:
    """
    Validates a username string before saving to the database.

    Rules:
        • Cannot be empty or whitespace-only.
        • Length between 3 and 20 characters.
        • Only letters, numbers, underscores allowed.

    Parameters:
        username (str): The username entered by the user.

    Returns:
        tuple: (is_valid: bool, error_message: str)
            If valid: (True, "")
            If invalid: (False, "reason why")
    """
    stripped = username.strip()

    if not stripped:
        return False, "Username cannot be empty."

    if len(stripped) < 3:
        return False, "Username must be at least 3 characters long."

    if len(stripped) > 20:
        return False, "Username cannot exceed 20 characters."

    # Check for allowed characters (letters, digits, underscore)
    allowed = set("abcdefghijklmnopqrstuvwxyz"
                  "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                  "0123456789_")
    if not all(ch in allowed for ch in stripped):
        return False, "Username can only contain letters, numbers, and underscores (_)."

    return True, ""


# ══════════════════════════════════════════════════════════
#   ROUNDED BUTTON WIDGET
#   A custom Tkinter Canvas-based button with rounded corners
#   and hover effects — since ttk.Button doesn't support
#   rounded corners natively.
# ══════════════════════════════════════════════════════════

class RoundedButton(tk.Canvas):
    """
    A custom canvas-based button with:
        • Rounded rectangle shape
        • Hover color change effect
        • Click callback support
        • Configurable colors, fonts, and size

    Usage:
        btn = RoundedButton(
            parent,
            text="Click Me",
            command=my_function,
            bg_color="#e94560",
            fg_color="#ffffff",
            hover_color="#c73652",
            width=200,
            height=45,
            radius=22,
        )
        btn.pack()
    """

    def __init__(
        self,
        parent,
        text: str       = "Button",
        command         = None,
        bg_color: str   = "#e94560",
        fg_color: str   = "#ffffff",
        hover_color:str = "#c73652",
        width: int      = 180,
        height: int     = 45,
        radius: int     = 22,
        font            = None,
        **kwargs,
    ):
        # Remove bg from kwargs to avoid conflict — Canvas controls its own bg
        canvas_bg = kwargs.pop("bg", parent.cget("bg"))

        super().__init__(
            parent,
            width=width,
            height=height,
            bg=canvas_bg,       # Match parent background (no visible border)
            bd=0,
            highlightthickness=0,
            **kwargs,
        )

        # Store configuration
        self._text       = text
        self._command    = command
        self._bg_color   = bg_color
        self._hover_color= hover_color
        self._fg_color   = fg_color
        self._font       = font or FONT_BUTTON
        self._width      = width
        self._height     = height
        self._radius     = radius
        self._is_hovered = False

        # Draw the button initially
        self._draw(bg_color)

        # Bind mouse events for hover and click effects
        self.bind("<Enter>",    self._on_enter)
        self.bind("<Leave>",    self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<ButtonRelease-1>", self._on_release)

    # ──────────────────────────────────────────────────────
    def _round_rect(self, x1, y1, x2, y2, radius, **kwargs):
        """
        Draws a rounded rectangle on the canvas using arcs and lines.
        Tkinter doesn't have a built-in rounded rectangle, so we
        combine 4 arcs (corners) + 4 lines (edges).
        """
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    # ──────────────────────────────────────────────────────
    def _draw(self, color: str):
        """
        Clears and redraws the button with the given fill color.
        Called on init and every time hover state changes.
        """
        self.delete("all")   # Clear previous drawing

        # Draw rounded rectangle (the button body)
        self._round_rect(
            2, 2,
            self._width - 2, self._height - 2,
            self._radius,
            fill=color,
            outline="",
        )

        # Draw the label text centered on the canvas
        self.create_text(
            self._width // 2,
            self._height // 2,
            text=self._text,
            fill=self._fg_color,
            font=self._font,
        )

    # ──────────────────────────────────────────────────────
    #   Event Handlers
    # ──────────────────────────────────────────────────────
    def _on_enter(self, event):
        """Mouse enters — switch to hover color."""
        self._is_hovered = True
        self._draw(self._hover_color)
        self.config(cursor="hand2")   # Show hand cursor on hover

    def _on_leave(self, event):
        """Mouse leaves — restore normal color."""
        self._is_hovered = False
        self._draw(self._bg_color)
        self.config(cursor="")

    def _on_click(self, event):
        """Mouse button pressed — slightly darken to simulate press."""
        # Quick visual feedback: go even darker
        self._draw(self._hover_color)

    def _on_release(self, event):
        """Mouse button released — fire the command callback."""
        if self._is_hovered and self._command:
            self._command()

    # ──────────────────────────────────────────────────────
    def update_colors(self, bg_color: str, hover_color: str, fg_color: str):
        """
        Allows the theme toggle to update the button colors dynamically.

        Parameters:
            bg_color    (str): New normal background color.
            hover_color (str): New hover background color.
            fg_color    (str): New text color.
        """
        self._bg_color    = bg_color
        self._hover_color = hover_color
        self._fg_color    = fg_color
        self._draw(bg_color)
