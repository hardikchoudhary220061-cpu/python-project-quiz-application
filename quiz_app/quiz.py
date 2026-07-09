"""
============================================================
  QUIZ APPLICATION — quiz.py
  Quiz Session Logic (Business Logic Layer)
============================================================
  HOW THIS FILE WORKS:
  ─────────────────────
  This file contains the QuizSession class which manages
  everything that happens DURING a quiz:

    • Loads questions from the database
    • Tracks which question the user is on
    • Records the user's answers
    • Manages the 30-second countdown timer
    • Calculates the final score
    • Returns a result dictionary for the Result Screen

  WHY SEPARATE FROM ui.py?
  ─────────────────────────
  Separating business logic from UI is a key OOP principle
  called "Separation of Concerns". If we later swap Tkinter
  for a web interface, the quiz logic stays the same.
  This is also much easier to explain at viva!
============================================================
"""

# ── Standard Library Imports ──────────────────────────────
import time          # For tracking total time taken

# ── Project Imports ───────────────────────────────────────
from constants import (
    QUESTIONS_PER_QUIZ,
    POINTS_PER_CORRECT,
    MAX_SCORE,
    TIMER_SECONDS,
)
from utils import calculate_percentage, get_performance, get_grade


# ══════════════════════════════════════════════════════════
#   QuizSession — Manages a Single Quiz Attempt
# ══════════════════════════════════════════════════════════

class QuizSession:
    """
    Represents one complete quiz attempt by a user.

    A new QuizSession is created every time the user starts a quiz.
    It holds all the state needed to run the quiz from Q1 to Q10
    and produce a final result.

    Attributes:
        username   (str)  : Who is playing.
        category   (str)  : Quiz category (Python / GK / Science).
        difficulty (str)  : Easy / Medium / Hard.
        questions  (list) : List of question dicts from the database.
        current_q  (int)  : Index of the current question (0-based).
        answers    (list) : List of booleans — True if correct, False if wrong.
        score      (int)  : Running score (each correct = POINTS_PER_CORRECT).
        start_time (float): Unix timestamp when the quiz began.
        time_taken (int)  : Total seconds taken (set when quiz ends).

    Timer Attributes (managed by the UI via callbacks):
        timer_seconds_left (int)   : Countdown for current question.
        timer_callback_id  (str)   : Tkinter 'after' ID for cancellation.
        on_time_up         (func)  : Callback fired when timer hits 0.
    """

    def __init__(self, username: str, category: str, difficulty: str, questions: list):
        """
        Initializes a new quiz session.

        Parameters:
            username   (str)  : The logged-in player's username.
            category   (str)  : Selected quiz category.
            difficulty (str)  : Selected difficulty level.
            questions  (list) : List of question dicts loaded from DB.
                                Each dict: {question, options, correct_index}
        """
        # ── Core session data ──────────────────────────────
        self.username   = username
        self.category   = category
        self.difficulty = difficulty
        self.questions  = questions

        # ── Progress tracking ──────────────────────────────
        self.current_q    = 0        # Index of current question (starts at 0)
        self.answers      = []       # True/False for each question answered
        self.score        = 0        # Accumulated score
        self.time_taken   = 0        # Total time (seconds) — set at the end
        self.question_times = []     # Seconds spent on each answered question
        self.ended_early  = False    # True if the user exited before finishing

        # ── Timer state (set by UI's tick function) ────────
        self.timer_seconds_left = TIMER_SECONDS  # Countdown for current question
        self.timer_callback_id  = None           # Tkinter 'after()' ID
        self.on_time_up         = None           # Callback when timer hits 0

        # ── Track start time for total time calculation ────
        self.start_time = time.time()

    # ══════════════════════════════════════════════════════
    #   PROPERTIES — Convenient read-only computed values
    # ══════════════════════════════════════════════════════

    @property
    def total_questions(self) -> int:
        """Total number of questions in this session."""
        return len(self.questions)

    @property
    def question_number(self) -> int:
        """Current question number (1-based, for display)."""
        return self.current_q + 1

    @property
    def is_last_question(self) -> bool:
        """True if the current question is the final one."""
        return self.current_q >= self.total_questions - 1

    @property
    def is_finished(self) -> bool:
        """True if all questions have been answered."""
        return len(self.answers) >= self.total_questions

    @property
    def current_question(self) -> dict:
        """
        Returns the current question dict:
            {
                'question'     : str,
                'options'      : list[str],  # 4 shuffled options
                'correct_index': int,        # index of correct option
            }
        Returns None if the session is finished.
        """
        if self.current_q < self.total_questions:
            return self.questions[self.current_q]
        return None

    @property
    def correct_count(self) -> int:
        """Number of correctly answered questions."""
        return sum(1 for a in self.answers if a)

    @property
    def wrong_count(self) -> int:
        """Number of incorrectly answered questions."""
        return sum(1 for a in self.answers if not a)

    @property
    def progress_fraction(self) -> float:
        """
        A value from 0.0 to 1.0 representing quiz completion.
        Used to update the progress bar widget.
        """
        if self.total_questions == 0:
            return 0.0
        return self.question_number / self.total_questions

    # ══════════════════════════════════════════════════════
    #   ANSWER SUBMISSION
    # ══════════════════════════════════════════════════════

    def submit_answer(self, selected_index: int, time_taken: int | None = None) -> bool:
        """
        Records the user's answer for the current question.

        Compares the selected option index against the correct_index
        stored in the question dict. Updates the score if correct.
        Advances to the next question.

        Parameters:
            selected_index (int): The index (0–3) of the option the user chose.
                                  Pass -1 if the timer expired (no answer).
            time_taken (int | None): Seconds spent on this question. If omitted,
                                     the current timer value is used.

        Returns:
            bool: True if the answer was correct, False otherwise.
        """
        q = self.current_question
        if q is None:
            return False

        # Check if the selected answer matches the correct one
        is_correct = (selected_index == q["correct_index"])

        # Record result and update score
        self.answers.append(is_correct)
        if is_correct:
            self.score += POINTS_PER_CORRECT

        if time_taken is None:
            time_taken = max(0, TIMER_SECONDS - self.timer_seconds_left)
        self.question_times.append(time_taken)

        # Move to the next question
        self.current_q += 1

        # Reset the per-question timer for the next question
        self.timer_seconds_left = TIMER_SECONDS

        return is_correct

    def skip_question(self) -> None:
        """
        Marks the current question as wrong without any selection.
        Called when the timer expires and the user hasn't answered.
        Equivalent to submit_answer(-1).
        """
        self.submit_answer(-1)   # -1 will never match correct_index (0-3)

    def mark_ended_early(self) -> None:
        """Marks the quiz as ended before all questions were completed."""
        self.ended_early = True

    def get_feedback_message(self) -> str:
        """Returns a short, personalized feedback message based on pacing."""
        if not self.question_times:
            return f"You are just getting started with {self.category}. Keep practicing and stay calm."

        slow_questions = [
            idx + 1 for idx, spent in enumerate(self.question_times)
            if spent >= max(20, int(TIMER_SECONDS * 0.7))
        ]
        if slow_questions:
            question_list = ", ".join(str(q) for q in slow_questions)
            return (
                f"You took extra time on question(s) {question_list}. "
                f"Focus more on {self.category} and keep practicing."
            )
        return f"Your pacing was steady. Keep practicing {self.category} to improve even more."

    # ══════════════════════════════════════════════════════
    #   TIMER MANAGEMENT
    #   The actual Tkinter 'after()' loop is managed by the UI.
    #   These methods provide the state; the UI calls tick().
    # ══════════════════════════════════════════════════════

    def tick_timer(self) -> int:
        """
        Decrements the per-question countdown by 1 second.
        Should be called once per second by the UI's Tkinter after() loop.

        Returns:
            int: Remaining seconds (0 means time is up).
        """
        if self.timer_seconds_left > 0:
            self.timer_seconds_left -= 1
        return self.timer_seconds_left

    def reset_timer(self) -> None:
        """
        Resets the per-question timer back to TIMER_SECONDS.
        Called after each question is submitted.
        """
        self.timer_seconds_left = TIMER_SECONDS

    def get_timer_color_key(self) -> str:
        """
        Returns a theme color key based on remaining time:
            > 10 seconds  → "timer_normal"   (white/dark text)
            6–10 seconds  → "timer_warning"  (yellow)
            ≤ 5 seconds   → "timer_danger"   (red)

        The UI uses this to color the countdown display.

        Returns:
            str: One of "timer_normal", "timer_warning", "timer_danger"
        """
        if self.timer_seconds_left > 10:
            return "timer_normal"
        elif self.timer_seconds_left > 5:
            return "timer_warning"
        else:
            return "timer_danger"

    # ══════════════════════════════════════════════════════
    #   RESULT CALCULATION
    # ══════════════════════════════════════════════════════

    def finish(self) -> dict:
        """
        Finalizes the quiz session and returns a complete result dictionary.

        Call this after the last question has been answered.
        It calculates total time taken, percentage, performance label,
        and packages everything needed by the Result Screen.

        Returns:
            dict with keys:
                username       (str)   : Player name
                category       (str)   : Category played
                difficulty     (str)   : Difficulty played
                score          (int)   : Points scored
                total          (int)   : Maximum possible points
                correct        (int)   : Number of correct answers
                wrong          (int)   : Number of wrong answers
                total_questions(int)   : Total questions in session
                percentage     (float) : Score percentage (0–100)
                grade          (str)   : Letter grade (A+, A, B, C, D, F)
                performance    (str)   : Label (Excellent / Good / Average / ...)
                performance_emoji(str) : Emoji for performance level
                time_taken     (int)   : Total seconds taken
                time_display   (str)   : Human readable time (e.g. "2m 15s")
        """
        # Calculate total time taken (rounded to nearest second)
        elapsed        = time.time() - self.start_time
        self.time_taken = int(elapsed)

        # Compute percentage safely
        percentage = calculate_percentage(self.score, MAX_SCORE)

        # Get performance label and emoji from utils
        performance, perf_emoji = get_performance(percentage)

        # Get letter grade
        grade = get_grade(percentage)

        # Format time for display (e.g. "2m 15s")
        mins  = self.time_taken // 60
        secs  = self.time_taken % 60
        if mins > 0:
            time_display = f"{mins}m {secs}s"
        else:
            time_display = f"{secs}s"

        # Return the full result package
        return {
            "username"         : self.username,
            "category"         : self.category,
            "difficulty"       : self.difficulty,
            "score"            : self.score,
            "total"            : MAX_SCORE,
            "correct"          : self.correct_count,
            "wrong"            : self.wrong_count,
            "total_questions"  : self.total_questions,
            "percentage"       : percentage,
            "grade"            : grade,
            "performance"      : performance,
            "performance_emoji": perf_emoji,
            "time_taken"       : self.time_taken,
            "time_display"     : time_display,
        }

    # ══════════════════════════════════════════════════════
    #   UTILITY
    # ══════════════════════════════════════════════════════

    def get_status_summary(self) -> str:
        """
        Returns a one-line status string for debugging.
        Example: "Q3/10 | Score: 20 | Correct: 2 | Wrong: 1"
        """
        return (
            f"Q{self.question_number}/{self.total_questions} | "
            f"Score: {self.score} | "
            f"Correct: {self.correct_count} | "
            f"Wrong: {self.wrong_count}"
        )

    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"QuizSession("
            f"user={self.username!r}, "
            f"cat={self.category!r}, "
            f"diff={self.difficulty!r}, "
            f"q={self.question_number}/{self.total_questions}, "
            f"score={self.score}"
            f")"
        )
