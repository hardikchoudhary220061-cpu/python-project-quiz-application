"""
============================================================
  QUIZ APPLICATION — constants.py
  App-Wide Constants, Theme Colors & Configuration
============================================================
  HOW THIS FILE WORKS:
  ─────────────────────
  This file stores ALL fixed values used across the project:
    • App metadata (name, version)
    • Window dimensions
    • Font settings
    • Color themes (Dark Mode & Light Mode)
    • Quiz configuration (timer, passing marks)
    • Categories and difficulties

  WHY A SEPARATE FILE?
  ─────────────────────
  Keeping constants in one place means:
    • You change a color ONCE here → it updates everywhere.
    • Other files just import what they need.
    • Easy to maintain and explain during viva.
============================================================
"""

# ══════════════════════════════════════════════════════════
#   APPLICATION METADATA
# ══════════════════════════════════════════════════════════

APP_NAME    = "QuizMaster Pro"    # Displayed in the window title bar
APP_VERSION = "1.0.0"             # Semantic version of the project
APP_AUTHOR  = "Your Name"         # Replace with your actual name
APP_YEAR    = "2026"


# ══════════════════════════════════════════════════════════
#   WINDOW SETTINGS
# ══════════════════════════════════════════════════════════

WINDOW_WIDTH  = 900               # Initial window width  (pixels)
WINDOW_HEIGHT = 650               # Initial window height (pixels)


# ══════════════════════════════════════════════════════════
#   TYPOGRAPHY (FONTS)
# ══════════════════════════════════════════════════════════

# Primary font used throughout the app.
# "Segoe UI" looks great on Windows; falls back to "Arial" on other OS.
FONT_FAMILY = "Segoe UI"

# Pre-defined font tuples for easy reuse across all screens.
# Format: (font_family, size, style)
FONT_TITLE    = ("Segoe UI", 32, "bold")     # Main title on welcome screen
FONT_HEADING  = ("Segoe UI", 20, "bold")     # Screen headings
FONT_SUBHEAD  = ("Segoe UI", 14, "bold")     # Sub-headings, labels
FONT_BODY     = ("Segoe UI", 12)             # Normal text
FONT_BODY_B   = ("Segoe UI", 12, "bold")     # Bold body text
FONT_SMALL    = ("Segoe UI", 10)             # Hints, footnotes
FONT_BUTTON   = ("Segoe UI", 11, "bold")     # All buttons
FONT_QUESTION = ("Segoe UI", 13, "bold")     # Quiz question text
FONT_OPTION   = ("Segoe UI", 11)             # Answer option text
FONT_TIMER    = ("Segoe UI", 22, "bold")     # Countdown timer display
FONT_SCORE    = ("Segoe UI", 36, "bold")     # Final score display
FONT_MONO     = ("Courier New", 11)          # Monospaced (for code in Python category)


# ══════════════════════════════════════════════════════════
#   DARK THEME — Default
# ══════════════════════════════════════════════════════════
# A deep navy / dark palette that looks professional and modern.

DARK_THEME = {
    # ── Backgrounds ──
    "bg"          : "#0f172a",    # Main window background (deep slate)
    "secondary"   : "#111c33",    # Card / panel background (slightly lighter)
    "tertiary"    : "#1d4ed8",    # Hover states, active elements
    "surface"     : "#17253f",    # Elevated surface for panels
    "shadow"      : "#020617",    # Soft shadow color

    # ── Text ──
    "text"        : "#eaeaea",    # Primary text (off-white)
    "text_muted"  : "#a0a0b0",    # Secondary text (greyed out)
    "text_inverse": "#1a1a2e",    # Text on bright accent backgrounds

    # ── Accent / Brand Color ──
    "accent"      : "#6366f1",    # Primary accent (indigo)
    "accent_hover": "#4f46e5",    # Darker shade for hover effects

    # ── Semantic Colors (universal — same in both themes) ──
    "correct"     : "#10b981",    # Green — correct answer highlight
    "wrong"       : "#ef4444",    # Red   — wrong answer highlight
    "warning"     : "#f59e0b",    # Yellow — warning messages
    "info"        : "#38bdf8",    # Blue  — info / progress bar

    # ── Quiz Option Buttons ──
    "option_bg"       : "#16213e",   # Default option background
    "option_border"   : "#0f3460",   # Option border color
    "option_hover"    : "#0f3460",   # Option background on hover
    "option_selected" : "#e94560",   # Selected option background

    # ── Input Fields ──
    "entry_bg"    : "#16213e",    # Text entry background
    "entry_border": "#0f3460",    # Text entry border

    # ── Buttons ──
    "btn_primary_bg"  : "#6366f1",   # Primary button fill
    "btn_primary_fg"  : "#ffffff",   # Primary button text
    "btn_secondary_bg": "#1d4ed8",   # Secondary button fill
    "btn_secondary_fg": "#eaeaea",   # Secondary button text
    "btn_danger_bg"   : "#d63031",   # Danger/Exit button fill
    "btn_danger_fg"   : "#ffffff",   # Danger button text

    # ── Leaderboard ──
    "row_even"    : "#16213e",    # Even row background
    "row_odd"     : "#1a1a2e",    # Odd row background
    "row_hover"   : "#0f3460",    # Row hover background

    # ── Dividers & Borders ──
    "border"      : "#0f3460",    # General border color
    "divider"     : "#2d3561",    # Divider lines

    # ── Timer Colors ──
    "timer_normal" : "#eaeaea",   # Timer text when time is plenty
    "timer_warning": "#fdcb6e",   # Timer text when ≤ 10 seconds
    "timer_danger" : "#d63031",   # Timer text when ≤ 5 seconds

    # ── Progress Bar ──
    "progress_bg"   : "#1e293b",  # Progress bar trough (empty part)
    "progress_fill" : "#38bdf8",  # Progress bar fill
}


# ══════════════════════════════════════════════════════════
#   LIGHT THEME
# ══════════════════════════════════════════════════════════
# A clean, bright palette for users who prefer light mode.

LIGHT_THEME = {
    # ── Backgrounds ──
    "bg"          : "#f8fafc",    # Main window background (soft cool white)
    "secondary"   : "#ffffff",    # Card / panel background (pure white)
    "tertiary"    : "#dbeafe",    # Hover states, active elements
    "surface"     : "#f1f5f9",    # Elevated surface for panels
    "shadow"      : "#cbd5e1",    # Soft shadow color

    # ── Text ──
    "text"        : "#2d3436",    # Primary text (dark charcoal)
    "text_muted"  : "#636e72",    # Secondary text (grey)
    "text_inverse": "#ffffff",    # Text on bright accent backgrounds

    # ── Accent / Brand Color ──
    "accent"      : "#4f46e5",    # Primary accent (indigo)
    "accent_hover": "#4338ca",    # Darker shade for hover effects

    # ── Semantic Colors (same as dark for consistency) ──
    "correct"     : "#10b981",
    "wrong"       : "#ef4444",
    "warning"     : "#f59e0b",
    "info"        : "#38bdf8",

    # ── Quiz Option Buttons ──
    "option_bg"       : "#ffffff",
    "option_border"   : "#dde8f5",
    "option_hover"    : "#dde8f5",
    "option_selected" : "#4361ee",

    # ── Input Fields ──
    "entry_bg"    : "#ffffff",
    "entry_border": "#b2bec3",

    # ── Buttons ──
    "btn_primary_bg"  : "#4f46e5",
    "btn_primary_fg"  : "#ffffff",
    "btn_secondary_bg": "#dbeafe",
    "btn_secondary_fg": "#2d3436",
    "btn_danger_bg"   : "#d63031",
    "btn_danger_fg"   : "#ffffff",

    # ── Leaderboard ──
    "row_even"    : "#f0f4f8",
    "row_odd"     : "#ffffff",
    "row_hover"   : "#dde8f5",

    # ── Dividers & Borders ──
    "border"      : "#b2bec3",
    "divider"     : "#dfe6e9",

    # ── Timer Colors ──
    "timer_normal" : "#2d3436",
    "timer_warning": "#e17055",
    "timer_danger" : "#d63031",

    # ── Progress Bar ──
    "progress_bg"   : "#e2e8f0",
    "progress_fill" : "#4f46e5",
}


# ══════════════════════════════════════════════════════════
#   QUIZ CONFIGURATION
# ══════════════════════════════════════════════════════════

# Time allowed per question (seconds)
TIMER_SECONDS = 30

# Number of questions per quiz session
QUESTIONS_PER_QUIZ = 10

# Points awarded per correct answer
POINTS_PER_CORRECT = 10

# Maximum possible score
MAX_SCORE = QUESTIONS_PER_QUIZ * POINTS_PER_CORRECT  # = 100

# Performance thresholds (percentage)
# If score% >= threshold → show that performance label
PERFORMANCE_THRESHOLDS = {
    "Excellent"         : 80,    # 80% and above
    "Good"              : 60,    # 60% to 79%
    "Average"           : 40,    # 40% to 59%
    "Needs Improvement" : 0,     # Below 40%
}

# Emojis for each performance level (displayed on Result Screen)
PERFORMANCE_EMOJIS = {
    "Excellent"         : "🏆",
    "Good"              : "👍",
    "Average"           : "📘",
    "Needs Improvement" : "💪",
}


# ══════════════════════════════════════════════════════════
#   QUIZ CATEGORIES
# ══════════════════════════════════════════════════════════

# Each entry: (display_name, emoji, description)
CATEGORIES = [
    ("Python",             "🐍", "Test your Python programming knowledge"),
    ("General Knowledge",  "🌍", "Facts about the world around us"),
    ("Maths",              "➗", "Numbers, algebra, geometry, and more"),
    ("Science",            "🔬", "Physics, Chemistry, Biology & more"),
]

# Just the category names (used for DB queries)
CATEGORY_NAMES = [c[0] for c in CATEGORIES]


# ══════════════════════════════════════════════════════════
#   DIFFICULTY LEVELS
# ══════════════════════════════════════════════════════════

# Each entry: (display_name, emoji, description, color_key)
DIFFICULTIES = [
    ("Easy",   "🟢", "Beginner friendly questions",    "correct"),
    ("Medium", "🟡", "Moderate level challenge",       "warning"),
    ("Hard",   "🔴", "For experts only!",              "wrong"),
]

# Just the difficulty names (used for DB queries)
DIFFICULTY_NAMES = [d[0] for d in DIFFICULTIES]


# ══════════════════════════════════════════════════════════
#   LEADERBOARD SETTINGS
# ══════════════════════════════════════════════════════════

# How many top entries to display in the leaderboard
LEADERBOARD_TOP_N = 20


# ══════════════════════════════════════════════════════════
#   WELCOME SCREEN SETTINGS
# ══════════════════════════════════════════════════════════

# Duration the welcome/splash screen is shown (milliseconds)
WELCOME_DURATION_MS = 2500        # 2.5 seconds


# ══════════════════════════════════════════════════════════
#   ANIMATION SETTINGS
# ══════════════════════════════════════════════════════════

# Delay between animation frames (milliseconds)
ANIMATION_DELAY_MS = 16           # ~60 FPS feel

# Fade steps for screen transitions
FADE_STEPS = 15
