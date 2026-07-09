"""
============================================================
  QUIZ APPLICATION — database.py
  All SQLite Database Operations
============================================================
  HOW THIS FILE WORKS:
  ─────────────────────
  1. DatabaseManager class wraps ALL database interactions.
  2. On initialize():
       • Creates quiz_app.db file if it doesn't exist.
       • Creates 3 tables: users, questions, leaderboard.
       • Seeds 30+ sample questions on first run only.
  3. Provides clean methods for:
       • User login / register
       • Fetching quiz questions (filtered by category + difficulty)
       • Saving quiz results to leaderboard
       • Fetching leaderboard data
       • Resetting the leaderboard

  HOW SQLITE WORKS (for viva):
  ─────────────────────────────
  SQLite stores the entire database in a single .db file.
  We use Python's built-in sqlite3 module — no installation needed.
  We use parameterized queries (?) to prevent SQL injection attacks.
============================================================
"""

# ── Standard Library Imports ──────────────────────────────
import sqlite3          # Built-in Python module for SQLite
import os               # For file path operations
import random           # For shuffling answer options


# ══════════════════════════════════════════════════════════
#   DATABASE FILE PATH
#   The .db file lives in the same folder as this script.
# ══════════════════════════════════════════════════════════

# os.path.dirname(__file__) → folder containing database.py
# os.path.join(...)         → cross-platform path building
DB_PATH = os.path.join(os.path.dirname(__file__), "quiz_app.db")

BADGE_DEFINITIONS = [
    {
        "key": "first_quiz",
        "title": "🥇 First Quiz",
        "description": "Complete your very first quiz.",
    },
    {
        "key": "score_above_80",
        "title": "🥈 Score Above 80%",
        "description": "Score at least 80% in a quiz.",
    },
    {
        "key": "score_above_90",
        "title": "🥉 Score Above 90%",
        "description": "Score at least 90% in a quiz.",
    },
    {
        "key": "five_quiz_streak",
        "title": "🔥 5 Quiz Streak",
        "description": "Complete five quiz attempts.",
    },
    {
        "key": "under_two_minutes",
        "title": "⚡ Finish Under 2 Minutes",
        "description": "Finish a quiz in under two minutes.",
    },
    {
        "key": "perfect_accuracy",
        "title": "🎯 100% Accuracy",
        "description": "Achieve a perfect score in one quiz.",
    },
]


# ══════════════════════════════════════════════════════════
#   DatabaseManager — Main Database Controller Class
# ══════════════════════════════════════════════════════════

class DatabaseManager:
    """
    Manages all SQLite database operations for the Quiz App.

    Attributes:
        conn   (sqlite3.Connection): Active database connection.
        cursor (sqlite3.Cursor):     Cursor for executing SQL statements.

    Methods:
        initialize()          — Create tables + seed questions
        register_user()       — Add a new user
        user_exists()         — Check if username is taken
        get_questions()       — Fetch randomized questions
        save_result()         — Save a quiz score to leaderboard
        get_leaderboard()     — Fetch top scores
        search_scores()       — Search leaderboard by username
        reset_leaderboard()   — Delete all leaderboard entries
        close()               — Close the database connection
    """

    def __init__(self):
        """
        Opens a connection to the SQLite database file.
        The file is created automatically if it doesn't exist.
        check_same_thread=False allows Tkinter + SQLite to work
        together safely within a single process.
        """
        self.conn   = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.cursor = self.conn.cursor()

        # Enable foreign key enforcement (good practice)
        self.cursor.execute("PRAGMA foreign_keys = ON")

        # Use Row factory so results can be accessed like dicts:
        #   row["username"]  instead of  row[0]
        self.conn.row_factory = sqlite3.Row

        # Re-create cursor after setting row_factory
        self.cursor = self.conn.cursor()

    # ──────────────────────────────────────────────────────
    #   INITIALIZE — Called once at app startup
    # ──────────────────────────────────────────────────────
    def initialize(self):
        """
        Creates all required tables and seeds sample data.
        Safe to call every time — uses IF NOT EXISTS so it
        won't overwrite data if the database already exists.
        """
        self._create_tables()
        self._seed_questions_if_needed()

    # ──────────────────────────────────────────────────────
    def _create_tables(self):
        """
        Creates the 3 database tables if they don't already exist.

        Tables:
            users        — Registered usernames
            questions    — Quiz questions with 4 options + answer
            leaderboard  — Quiz results (score, percentage, time)
        """

        # ── Table 1: users ─────────────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                username   TEXT    NOT NULL UNIQUE COLLATE NOCASE,
                created_at TEXT    DEFAULT (datetime('now', 'localtime'))
            )
        """)

        # ── Table 2: questions ─────────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                category   TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                question   TEXT NOT NULL,
                option_a   TEXT NOT NULL,
                option_b   TEXT NOT NULL,
                option_c   TEXT NOT NULL,
                option_d   TEXT NOT NULL,
                answer     TEXT NOT NULL
            )
        """)
        # answer stores the correct letter: 'A', 'B', 'C', or 'D'

        # ── Table 3: leaderboard ───────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS leaderboard (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                username   TEXT    NOT NULL,
                category   TEXT    NOT NULL,
                difficulty TEXT    NOT NULL,
                score      INTEGER NOT NULL,
                total      INTEGER NOT NULL,
                percentage REAL    NOT NULL,
                time_taken INTEGER NOT NULL,
                played_at  TEXT    DEFAULT (datetime('now', 'localtime'))
            )
        """)

        # ── Table 4: achievements ─────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS achievements (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                username            TEXT    NOT NULL,
                badge_key           TEXT    NOT NULL,
                badge_title         TEXT    NOT NULL,
                badge_description   TEXT    NOT NULL,
                unlocked_at         TEXT    DEFAULT (datetime('now', 'localtime')),
                UNIQUE(username, badge_key)
            )
        """)

        # ── Table 5: settings ─────────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        # Save all table creations to disk
        self.conn.commit()

    # ──────────────────────────────────────────────────────
    def _seed_questions_if_needed(self):
        """
        Inserts sample quiz questions only on the first run.
        Checks if questions table is empty before inserting.
        This prevents duplicate questions on subsequent runs.
        """
        self.cursor.execute("SELECT COUNT(*) FROM questions")
        count = self.cursor.fetchone()[0]

        if count == 0:
            # Table is empty → first run → insert all questions
            self._insert_sample_questions()
        else:
            self.cursor.execute("SELECT DISTINCT category FROM questions")
            existing_categories = {row[0] for row in self.cursor.fetchall()}
            if "Maths" not in existing_categories:
                self._insert_math_questions()

    # ──────────────────────────────────────────────────────
    def _insert_sample_questions(self):
        """
        Inserts 10+ questions per category per difficulty level.
        Each question has: category, difficulty, question text,
        4 options (A/B/C/D), and the correct answer letter.

        Total: 3 categories × 3 difficulties × 10 questions = 90 questions
        """

        # SQL statement for inserting a single question
        insert_sql = """
            INSERT INTO questions
                (category, difficulty, question,
                 option_a, option_b, option_c, option_d, answer)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """

        # ══════════════════════════════════════════════════
        #   PYTHON QUESTIONS
        # ══════════════════════════════════════════════════

        python_easy = [
            ("Python", "Easy",
             "What is the correct file extension for Python files?",
             ".py", ".pt", ".pyt", ".python", "A"),
            ("Python", "Easy",
             "Which keyword is used to define a function in Python?",
             "func", "define", "def", "fun", "C"),
            ("Python", "Easy",
             "Which of the following is a valid Python comment?",
             "// This is a comment", "/* comment */", "# This is a comment", "-- comment", "C"),
            ("Python", "Easy",
             "What is the output of: print(type(42))?",
             "<class 'str'>", "<class 'float'>", "<class 'int'>", "<class 'num'>", "C"),
            ("Python", "Easy",
             "Which function is used to get the length of a list?",
             "size()", "count()", "length()", "len()", "D"),
            ("Python", "Easy",
             "How do you create a list in Python?",
             "list = (1, 2, 3)", "list = {1, 2, 3}", "list = [1, 2, 3]", "list = <1, 2, 3>", "C"),
            ("Python", "Easy",
             "What does the 'print()' function do?",
             "Reads input", "Outputs to console", "Deletes a variable", "Defines a function", "B"),
            ("Python", "Easy",
             "Which data type stores True or False values?",
             "int", "str", "float", "bool", "D"),
            ("Python", "Easy",
             "What is the index of the first element in a Python list?",
             "1", "0", "-1", "None", "B"),
            ("Python", "Easy",
             "Which operator is used for exponentiation in Python?",
             "^", "**", "^^", "exp()", "B"),
            ("Python", "Easy",
             "What is the output of: print(2 + 3 * 4)?",
             "20", "14", "24", "10", "B"),
            ("Python", "Easy",
             "Which keyword is used to create a loop in Python?",
             "loop", "repeat", "for", "iterate", "C"),
        ]

        python_medium = [
            ("Python", "Medium",
             "What is the output of: print([1,2,3][1:])?",
             "[1, 2]", "[2, 3]", "[1, 2, 3]", "[3]", "B"),
            ("Python", "Medium",
             "Which method removes the last item from a list?",
             "remove()", "delete()", "pop()", "discard()", "C"),
            ("Python", "Medium",
             "What does 'lambda' create in Python?",
             "A class", "A module", "An anonymous function", "A decorator", "C"),
            ("Python", "Medium",
             "What is a Python dictionary?",
             "An ordered list", "A set of unique values", "A collection of key-value pairs", "A tuple", "C"),
            ("Python", "Medium",
             "What does the 'self' keyword refer to in a class?",
             "The class itself", "The parent class", "The current instance", "A global variable", "C"),
            ("Python", "Medium",
             "What is the output of: 'hello'.upper()?",
             "hello", "HELLO", "Hello", "hELLO", "B"),
            ("Python", "Medium",
             "Which built-in function converts a string to an integer?",
             "str()", "float()", "int()", "num()", "C"),
            ("Python", "Medium",
             "What does 'append()' do to a list?",
             "Removes an element", "Adds element at start", "Adds element at end", "Sorts the list", "C"),
            ("Python", "Medium",
             "What is a tuple in Python?",
             "A mutable list", "An immutable sequence", "A dictionary key", "A set of functions", "B"),
            ("Python", "Medium",
             "Which module is used for regular expressions in Python?",
             "regex", "re", "regexp", "pattern", "B"),
            ("Python", "Medium",
             "What does 'isinstance(x, int)' check?",
             "If x equals int", "If x is of type int", "If x is greater than int", "If x is defined", "B"),
            ("Python", "Medium",
             "Which keyword is used to handle exceptions?",
             "catch", "error", "except", "handle", "C"),
        ]

        python_hard = [
            ("Python", "Hard",
             "What is the time complexity of a Python list's append() operation?",
             "O(n)", "O(log n)", "O(1) amortized", "O(n²)", "C"),
            ("Python", "Hard",
             "What is a generator in Python?",
             "A class that generates objects", "A function that yields values lazily", "A module for random numbers", "A type of list comprehension", "B"),
            ("Python", "Hard",
             "What does the '@staticmethod' decorator do?",
             "Makes method private", "Removes 'self' parameter requirement", "Converts to class method", "Caches the method result", "B"),
            ("Python", "Hard",
             "What is the output of: list(map(lambda x: x**2, [1,2,3]))?",
             "[1, 4, 9]", "[2, 4, 6]", "[1, 2, 3]", "Error", "A"),
            ("Python", "Hard",
             "What is the Global Interpreter Lock (GIL) in Python?",
             "A security feature", "A mutex that protects Python objects from concurrent access", "A garbage collector", "A memory allocator", "B"),
            ("Python", "Hard",
             "What does '__slots__' do in a Python class?",
             "Defines allowed methods", "Restricts dynamic attribute creation to save memory", "Makes class immutable", "Enables multiple inheritance", "B"),
            ("Python", "Hard",
             "What is the output of: (lambda f: f(f))(lambda f: f(f))?",
             "None", "Infinite recursion", "0", "TypeError", "B"),
            ("Python", "Hard",
             "Which of these correctly implements the Singleton pattern?",
             "Using __new__ to check if instance exists", "Using __init__ with a counter", "Using a global variable", "Using a class decorator only", "A"),
            ("Python", "Hard",
             "What is 'monkey patching' in Python?",
             "Fixing bugs in C extensions", "Dynamically modifying a class or module at runtime", "A testing framework", "A memory optimization technique", "B"),
            ("Python", "Hard",
             "What does 'functools.lru_cache' do?",
             "Runs function in a loop", "Caches function results to avoid recomputation", "Limits function call recursion", "Logs function calls", "B"),
            ("Python", "Hard",
             "What is the MRO (Method Resolution Order) in Python?",
             "The order methods are deleted", "The order Python searches base classes for a method", "The order of method overloading", "The method execution order in threads", "B"),
        ]

        # ══════════════════════════════════════════════════
        #   GENERAL KNOWLEDGE QUESTIONS
        # ══════════════════════════════════════════════════

        gk_easy = [
            ("General Knowledge", "Easy",
             "What is the capital of France?",
             "Berlin", "London", "Paris", "Rome", "C"),
            ("General Knowledge", "Easy",
             "How many continents are there on Earth?",
             "5", "6", "7", "8", "C"),
            ("General Knowledge", "Easy",
             "Which is the largest ocean in the world?",
             "Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean", "D"),
            ("General Knowledge", "Easy",
             "How many days are in a leap year?",
             "364", "365", "366", "367", "C"),
            ("General Knowledge", "Easy",
             "What is the national animal of India?",
             "Lion", "Elephant", "Tiger", "Peacock", "C"),
            ("General Knowledge", "Easy",
             "Which planet is known as the Red Planet?",
             "Venus", "Jupiter", "Saturn", "Mars", "D"),
            ("General Knowledge", "Easy",
             "How many sides does a hexagon have?",
             "5", "6", "7", "8", "B"),
            ("General Knowledge", "Easy",
             "Who painted the Mona Lisa?",
             "Pablo Picasso", "Vincent van Gogh", "Leonardo da Vinci", "Michelangelo", "C"),
            ("General Knowledge", "Easy",
             "Which gas do plants absorb from the atmosphere?",
             "Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen", "C"),
            ("General Knowledge", "Easy",
             "What is the smallest country in the world?",
             "Monaco", "Liechtenstein", "Vatican City", "San Marino", "C"),
            ("General Knowledge", "Easy",
             "How many colors are in a rainbow?",
             "5", "6", "7", "8", "C"),
            ("General Knowledge", "Easy",
             "Which is the longest river in the world?",
             "Amazon", "Nile", "Yangtze", "Mississippi", "B"),
        ]

        gk_medium = [
            ("General Knowledge", "Medium",
             "In which year did World War II end?",
             "1943", "1944", "1945", "1946", "C"),
            ("General Knowledge", "Medium",
             "Which country is the largest by land area?",
             "China", "USA", "Canada", "Russia", "D"),
            ("General Knowledge", "Medium",
             "What is the chemical symbol for Gold?",
             "Go", "Gd", "Au", "Ag", "C"),
            ("General Knowledge", "Medium",
             "Which organ pumps blood in the human body?",
             "Liver", "Lungs", "Kidney", "Heart", "D"),
            ("General Knowledge", "Medium",
             "What is the speed of light (approx.) in km/s?",
             "3,00,000", "1,50,000", "5,00,000", "2,00,000", "A"),
            ("General Knowledge", "Medium",
             "Which is the most spoken language in the world?",
             "Spanish", "English", "Hindi", "Mandarin Chinese", "D"),
            ("General Knowledge", "Medium",
             "Who wrote 'Romeo and Juliet'?",
             "Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain", "B"),
            ("General Knowledge", "Medium",
             "How many bones are in the adult human body?",
             "196", "206", "216", "226", "B"),
            ("General Knowledge", "Medium",
             "Which element has atomic number 1?",
             "Helium", "Carbon", "Oxygen", "Hydrogen", "D"),
            ("General Knowledge", "Medium",
             "Which sport is associated with the Wimbledon Championship?",
             "Cricket", "Badminton", "Tennis", "Squash", "C"),
            ("General Knowledge", "Medium",
             "What is the currency of Japan?",
             "Yuan", "Won", "Yen", "Baht", "C"),
            ("General Knowledge", "Medium",
             "How many players are on a standard football (soccer) team?",
             "9", "10", "11", "12", "C"),
        ]

        gk_hard = [
            ("General Knowledge", "Hard",
             "Which ancient wonder of the world was located in Alexandria?",
             "The Colossus of Rhodes", "The Lighthouse of Alexandria", "The Hanging Gardens", "The Temple of Artemis", "B"),
            ("General Knowledge", "Hard",
             "What is the Fibonacci sequence's 10th term?",
             "34", "55", "89", "144", "B"),
            ("General Knowledge", "Hard",
             "Which country has the most natural lakes?",
             "Russia", "Brazil", "USA", "Canada", "D"),
            ("General Knowledge", "Hard",
             "What is the rarest blood type?",
             "O-", "A-", "AB-", "B-", "C"),
            ("General Knowledge", "Hard",
             "Which treaty ended the First World War?",
             "Treaty of Paris", "Treaty of Rome", "Treaty of Versailles", "Treaty of Utrecht", "C"),
            ("General Knowledge", "Hard",
             "Who was the first woman to win a Nobel Prize?",
             "Rosalind Franklin", "Marie Curie", "Dorothy Hodgkin", "Lise Meitner", "B"),
            ("General Knowledge", "Hard",
             "What is the term for a word that reads the same forwards and backwards?",
             "Anagram", "Palindrome", "Homonym", "Acronym", "B"),
            ("General Knowledge", "Hard",
             "In economics, what does GDP stand for?",
             "General Development Plan", "Gross Domestic Product", "Global Demand Price", "Growth and Development Policy", "B"),
            ("General Knowledge", "Hard",
             "Which philosopher is known for the 'Allegory of the Cave'?",
             "Aristotle", "Socrates", "Descartes", "Plato", "D"),
            ("General Knowledge", "Hard",
             "What is the half-life of Carbon-14?",
             "~1,000 years", "~3,000 years", "~5,730 years", "~10,000 years", "C"),
            ("General Knowledge", "Hard",
             "Which mountain is the tallest when measured from the Earth's center?",
             "Mount Everest", "K2", "Mount Chimborazo", "Denali", "C"),
        ]

        # ══════════════════════════════════════════════════
        #   MATHS QUESTIONS
        # ══════════════════════════════════════════════════

        maths_easy = [
            ("Maths", "Easy", "What is 7 + 8?", "13", "14", "15", "16", "B"),
            ("Maths", "Easy", "What is 12 - 5?", "6", "7", "8", "9", "B"),
            ("Maths", "Easy", "What is 6 × 4?", "20", "24", "28", "32", "B"),
            ("Maths", "Easy", "What is 20 ÷ 5?", "3", "4", "5", "6", "B"),
            ("Maths", "Easy", "What is the value of 3²?", "6", "8", "9", "12", "C"),
            ("Maths", "Easy", "How many sides does a triangle have?", "2", "3", "4", "5", "B"),
            ("Maths", "Easy", "What is the next number: 2, 4, 6, 8, ?", "9", "10", "11", "12", "B"),
            ("Maths", "Easy", "What is 15% of 200?", "15", "20", "25", "30", "C"),
            ("Maths", "Easy", "What is 9 + 9?", "16", "17", "18", "19", "C"),
            ("Maths", "Easy", "How many minutes are in 1 hour?", "30", "45", "60", "90", "C"),
            ("Maths", "Easy", "What is the Roman numeral for 5?", "I", "V", "X", "L", "B"),
            ("Maths", "Easy", "Which is larger: 0.5 or 0.25?", "0.25", "0.5", "Both equal", "Cannot say", "B"),
        ]

        maths_medium = [
            ("Maths", "Medium", "What is 25% of 80?", "15", "20", "25", "30", "B"),
            ("Maths", "Medium", "Solve: 3x + 2 = 11", "2", "3", "4", "5", "C"),
            ("Maths", "Medium", "What is the perimeter of a rectangle with length 8 and width 3?", "11", "16", "22", "24", "C"),
            ("Maths", "Medium", "What is 7 × 8?", "49", "54", "56", "63", "C"),
            ("Maths", "Medium", "What is the area of a square with side 5?", "10", "15", "20", "25", "D"),
            ("Maths", "Medium", "What is 2^3?", "4", "6", "8", "10", "C"),
            ("Maths", "Medium", "What is the value of π approximately?", "2.14", "3.14", "4.14", "5.14", "B"),
            ("Maths", "Medium", "If a triangle has angles 60° and 70°, what is the third angle?", "40°", "50°", "60°", "70°", "B"),
            ("Maths", "Medium", "What is the HCF of 12 and 18?", "2", "3", "6", "9", "C"),
            ("Maths", "Medium", "What is the LCM of 4 and 6?", "8", "10", "12", "24", "C"),
            ("Maths", "Medium", "What is 0.75 as a fraction?", "1/2", "3/4", "2/3", "4/5", "B"),
            ("Maths", "Medium", "How many degrees are in a right angle?", "45°", "60°", "90°", "180°", "C"),
        ]

        maths_hard = [
            ("Maths", "Hard", "Solve: 2x + 5 = 17", "4", "5", "6", "7", "D"),
            ("Maths", "Hard", "What is 12²?", "121", "122", "144", "169", "C"),
            ("Maths", "Hard", "What is the volume of a cube with side 3?", "9", "18", "27", "36", "C"),
            ("Maths", "Hard", "What is 3/4 + 1/2?", "1/4", "5/4", "1", "3/2", "B"),
            ("Maths", "Hard", "If x = 4 and y = 5, what is x² + y²?", "20", "25", "41", "81", "C"),
            ("Maths", "Hard", "What is the probability of getting heads in a fair coin toss?", "1/2", "1/3", "1/4", "1", "A"),
            ("Maths", "Hard", "What is the derivative of x²?", "x", "2x", "x²", "2", "B"),
            ("Maths", "Hard", "How many diagonals does a hexagon have?", "6", "8", "9", "12", "C"),
            ("Maths", "Hard", "What is the sum of the interior angles of a pentagon?", "360°", "540°", "720°", "900°", "B"),
            ("Maths", "Hard", "What is 15 × 15?", "200", "225", "240", "250", "B"),
            ("Maths", "Hard", "Which number is prime?", "21", "27", "29", "33", "C"),
            ("Maths", "Hard", "What is the square root of 81?", "7", "8", "9", "10", "C"),
        ]

        # ══════════════════════════════════════════════════
        #   SCIENCE QUESTIONS
        # ══════════════════════════════════════════════════

        science_easy = [
            ("Science", "Easy",
             "What force keeps us on the ground?",
             "Magnetism", "Friction", "Gravity", "Tension", "C"),
            ("Science", "Easy",
             "What is H₂O commonly known as?",
             "Salt", "Sugar", "Water", "Acid", "C"),
            ("Science", "Easy",
             "Which planet is closest to the Sun?",
             "Venus", "Earth", "Mercury", "Mars", "C"),
            ("Science", "Easy",
             "What is the powerhouse of the cell?",
             "Nucleus", "Ribosome", "Mitochondria", "Golgi Body", "C"),
            ("Science", "Easy",
             "What is the boiling point of water at sea level (°C)?",
             "90", "95", "100", "105", "C"),
            ("Science", "Easy",
             "Which part of the plant makes food using sunlight?",
             "Root", "Stem", "Flower", "Leaf", "D"),
            ("Science", "Easy",
             "What is the chemical symbol for Sodium?",
             "So", "Sa", "Sd", "Na", "D"),
            ("Science", "Easy",
             "How many planets are in our Solar System?",
             "7", "8", "9", "10", "B"),
            ("Science", "Easy",
             "What type of energy does the Sun produce?",
             "Chemical", "Nuclear", "Kinetic", "Potential", "B"),
            ("Science", "Easy",
             "What is the unit of electrical current?",
             "Volt", "Ohm", "Watt", "Ampere", "D"),
            ("Science", "Easy",
             "Which gas makes up most of Earth's atmosphere?",
             "Oxygen", "Carbon dioxide", "Nitrogen", "Argon", "C"),
            ("Science", "Easy",
             "What does DNA stand for?",
             "Dioxyribo Nucleic Acid", "Deoxyribonucleic Acid", "Deoxyribo Nitrogen Acid", "Dinucleic Acid", "B"),
        ]

        science_medium = [
            ("Science", "Medium",
             "What is Newton's Second Law of Motion?",
             "For every action there is an equal reaction", "F = ma", "Energy cannot be created or destroyed", "Objects in motion stay in motion", "B"),
            ("Science", "Medium",
             "What is the pH of a neutral solution?",
             "0", "7", "14", "5", "B"),
            ("Science", "Medium",
             "Which type of bond involves sharing of electron pairs?",
             "Ionic bond", "Metallic bond", "Covalent bond", "Hydrogen bond", "C"),
            ("Science", "Medium",
             "What is the speed of sound in air at 20°C (approx.)?",
             "200 m/s", "343 m/s", "500 m/s", "700 m/s", "B"),
            ("Science", "Medium",
             "Which blood cells are responsible for carrying oxygen?",
             "White blood cells", "Platelets", "Plasma cells", "Red blood cells", "D"),
            ("Science", "Medium",
             "What is the atomic number of Carbon?",
             "4", "6", "8", "12", "B"),
            ("Science", "Medium",
             "Which process converts glucose into energy in cells?",
             "Photosynthesis", "Diffusion", "Osmosis", "Cellular respiration", "D"),
            ("Science", "Medium",
             "What is Ohm's Law?",
             "P = IV", "V = IR", "F = ma", "E = mc²", "B"),
            ("Science", "Medium",
             "What planet has the Great Red Spot?",
             "Saturn", "Uranus", "Jupiter", "Neptune", "C"),
            ("Science", "Medium",
             "Which vitamin is produced by the skin when exposed to sunlight?",
             "Vitamin A", "Vitamin B12", "Vitamin C", "Vitamin D", "D"),
            ("Science", "Medium",
             "What is the chemical formula for table salt?",
             "KCl", "NaOH", "NaCl", "CaCl₂", "C"),
            ("Science", "Medium",
             "What type of rock is formed from cooled magma?",
             "Sedimentary", "Metamorphic", "Limestone", "Igneous", "D"),
        ]

        science_hard = [
            ("Science", "Hard",
             "What is the Heisenberg Uncertainty Principle?",
             "Energy is always conserved", "You cannot know both position and momentum of a particle precisely", "Light travels at constant speed", "Matter cannot be created or destroyed", "B"),
            ("Science", "Hard",
             "What is the Chandrasekhar Limit?",
             "Max mass of a planet", "Max mass of a white dwarf star (~1.4 solar masses)", "Speed of light in a vacuum", "Temperature of the Sun's core", "B"),
            ("Science", "Hard",
             "Which particle is responsible for the weak nuclear force?",
             "Photon", "Gluon", "W and Z bosons", "Graviton", "C"),
            ("Science", "Hard",
             "What is the term for the minimum energy required to start a chemical reaction?",
             "Enthalpy", "Entropy", "Activation Energy", "Gibbs Free Energy", "C"),
            ("Science", "Hard",
             "What is CRISPR-Cas9?",
             "A protein folding algorithm", "A gene editing tool using RNA-guided endonuclease", "A type of virus", "An RNA sequencing technique", "B"),
            ("Science", "Hard",
             "In quantum mechanics, what does the Schrödinger equation describe?",
             "Gravitational waves", "The wave function of a quantum system", "Particle momentum only", "Nuclear decay rates", "B"),
            ("Science", "Hard",
             "What is the Stefan-Boltzmann Law related to?",
             "Thermal radiation emitted by a black body", "Refraction of light", "Ohm's electrical law extension", "Radioactive decay", "A"),
            ("Science", "Hard",
             "Which phenomenon is explained by Einstein's General Theory of Relativity?",
             "Photoelectric effect", "Blackbody radiation", "Gravitational lensing of light", "Quantum entanglement", "C"),
            ("Science", "Hard",
             "What is dark matter?",
             "Matter in black holes", "Hypothetical matter that doesn't emit light but affects gravity", "Antimatter", "Cold plasma", "B"),
            ("Science", "Hard",
             "What is the SI unit of magnetic flux?",
             "Tesla", "Gauss", "Weber", "Henry", "C"),
            ("Science", "Hard",
             "What does the Hardy-Weinberg principle describe?",
             "Gene mutation rates", "Allele frequencies in a non-evolving population", "DNA replication fidelity", "Protein folding rules", "B"),
        ]

        # ── Combine all question lists ─────────────────────
        all_questions = (
            python_easy + python_medium + python_hard +
            gk_easy     + gk_medium     + gk_hard     +
            maths_easy  + maths_medium  + maths_hard  +
            science_easy + science_medium + science_hard
        )

        # ── Insert all questions in one batch ──────────────
        # executemany() is faster than calling execute() in a loop
        self.cursor.executemany(insert_sql, all_questions)
        self.conn.commit()

    def _insert_math_questions(self):
        """Adds Maths questions to an existing database when the category is missing."""
        insert_sql = """
            INSERT INTO questions
                (category, difficulty, question,
                 option_a, option_b, option_c, option_d, answer)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """

        maths_easy = [
            ("Maths", "Easy", "What is 7 + 8?", "13", "14", "15", "16", "B"),
            ("Maths", "Easy", "What is 12 - 5?", "6", "7", "8", "9", "B"),
            ("Maths", "Easy", "What is 6 × 4?", "20", "24", "28", "32", "B"),
            ("Maths", "Easy", "What is 20 ÷ 5?", "3", "4", "5", "6", "B"),
            ("Maths", "Easy", "What is the value of 3²?", "6", "8", "9", "12", "C"),
            ("Maths", "Easy", "How many sides does a triangle have?", "2", "3", "4", "5", "B"),
            ("Maths", "Easy", "What is the next number: 2, 4, 6, 8, ?", "9", "10", "11", "12", "B"),
            ("Maths", "Easy", "What is 15% of 200?", "15", "20", "25", "30", "C"),
            ("Maths", "Easy", "What is 9 + 9?", "16", "17", "18", "19", "C"),
            ("Maths", "Easy", "How many minutes are in 1 hour?", "30", "45", "60", "90", "C"),
            ("Maths", "Easy", "What is the Roman numeral for 5?", "I", "V", "X", "L", "B"),
            ("Maths", "Easy", "Which is larger: 0.5 or 0.25?", "0.25", "0.5", "Both equal", "Cannot say", "B"),
        ]

        maths_medium = [
            ("Maths", "Medium", "What is 25% of 80?", "15", "20", "25", "30", "B"),
            ("Maths", "Medium", "Solve: 3x + 2 = 11", "2", "3", "4", "5", "C"),
            ("Maths", "Medium", "What is the perimeter of a rectangle with length 8 and width 3?", "11", "16", "22", "24", "C"),
            ("Maths", "Medium", "What is 7 × 8?", "49", "54", "56", "63", "C"),
            ("Maths", "Medium", "What is the area of a square with side 5?", "10", "15", "20", "25", "D"),
            ("Maths", "Medium", "What is 2^3?", "4", "6", "8", "10", "C"),
            ("Maths", "Medium", "What is the value of π approximately?", "2.14", "3.14", "4.14", "5.14", "B"),
            ("Maths", "Medium", "If a triangle has angles 60° and 70°, what is the third angle?", "40°", "50°", "60°", "70°", "B"),
            ("Maths", "Medium", "What is the HCF of 12 and 18?", "2", "3", "6", "9", "C"),
            ("Maths", "Medium", "What is the LCM of 4 and 6?", "8", "10", "12", "24", "C"),
            ("Maths", "Medium", "What is 0.75 as a fraction?", "1/2", "3/4", "2/3", "4/5", "B"),
            ("Maths", "Medium", "How many degrees are in a right angle?", "45°", "60°", "90°", "180°", "C"),
        ]

        maths_hard = [
            ("Maths", "Hard", "Solve: 2x + 5 = 17", "4", "5", "6", "7", "D"),
            ("Maths", "Hard", "What is 12²?", "121", "122", "144", "169", "C"),
            ("Maths", "Hard", "What is the volume of a cube with side 3?", "9", "18", "27", "36", "C"),
            ("Maths", "Hard", "What is 3/4 + 1/2?", "1/4", "5/4", "1", "3/2", "B"),
            ("Maths", "Hard", "If x = 4 and y = 5, what is x² + y²?", "20", "25", "41", "81", "C"),
            ("Maths", "Hard", "What is the probability of getting heads in a fair coin toss?", "1/2", "1/3", "1/4", "1", "A"),
            ("Maths", "Hard", "What is the derivative of x²?", "x", "2x", "x²", "2", "B"),
            ("Maths", "Hard", "How many diagonals does a hexagon have?", "6", "8", "9", "12", "C"),
            ("Maths", "Hard", "What is the sum of the interior angles of a pentagon?", "360°", "540°", "720°", "900°", "B"),
            ("Maths", "Hard", "What is 15 × 15?", "200", "225", "240", "250", "B"),
            ("Maths", "Hard", "Which number is prime?", "21", "27", "29", "33", "C"),
            ("Maths", "Hard", "What is the square root of 81?", "7", "8", "9", "10", "C"),
        ]

        all_questions = maths_easy + maths_medium + maths_hard
        self.cursor.executemany(insert_sql, all_questions)
        self.conn.commit()

    # ══════════════════════════════════════════════════════
    #   USER OPERATIONS
    # ══════════════════════════════════════════════════════

    def user_exists(self, username: str) -> bool:
        """
        Checks whether a username already exists in the database.
        The COLLATE NOCASE in the table definition makes this
        case-insensitive ("Alice" == "alice").

        Parameters:
            username (str): Username to check.

        Returns:
            bool: True if user exists, False otherwise.
        """
        self.cursor.execute(
            "SELECT id FROM users WHERE username = ? COLLATE NOCASE",
            (username.strip(),)
        )
        return self.cursor.fetchone() is not None

    def register_user(self, username: str) -> bool:
        """
        Inserts a new user into the users table.

        Parameters:
            username (str): The new username to register.

        Returns:
            bool: True if registration succeeded, False if username already exists.
        """
        try:
            self.cursor.execute(
                "INSERT INTO users (username) VALUES (?)",
                (username.strip(),)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            # UNIQUE constraint failed → username already exists
            return False

    def get_all_users(self) -> list:
        """
        Returns a list of all registered usernames.

        Returns:
            list[str]: All usernames in the users table.
        """
        self.cursor.execute("SELECT username FROM users ORDER BY username")
        rows = self.cursor.fetchall()
        return [row["username"] for row in rows]

    # ══════════════════════════════════════════════════════
    #   QUESTION OPERATIONS
    # ══════════════════════════════════════════════════════

    def get_questions(
        self,
        category: str,
        difficulty: str,
        limit: int = 10
    ) -> list:
        """
        Fetches a randomized set of quiz questions for the given
        category and difficulty level.

        Uses ORDER BY RANDOM() to shuffle questions at the DB level.
        The answer options are further shuffled in Python to randomize
        which position (A/B/C/D) the correct answer appears in.

        Parameters:
            category   (str): e.g. "Python", "Science"
            difficulty (str): "Easy", "Medium", or "Hard"
            limit      (int): Max number of questions to return (default 10)

        Returns:
            list[dict]: Each dict has keys:
                question, options (list of 4), correct_index (0-3)
        """
        self.cursor.execute(
            """
            SELECT question, option_a, option_b, option_c, option_d, answer
            FROM questions
            WHERE category = ? AND difficulty = ?
            ORDER BY RANDOM()
            LIMIT ?
            """,
            (category, difficulty, limit)
        )
        rows = self.cursor.fetchall()

        # Convert each row into a clean dict with shuffled options
        questions = []
        for row in rows:
            # Map answer letter to the actual option text
            answer_map = {
                "A": row["option_a"],
                "B": row["option_b"],
                "C": row["option_c"],
                "D": row["option_d"],
            }
            correct_text = answer_map[row["answer"]]

            # Build the options list in original order
            options = [
                row["option_a"],
                row["option_b"],
                row["option_c"],
                row["option_d"],
            ]

            # Shuffle the options randomly
            random.shuffle(options)

            # Find the new index of the correct answer after shuffling
            correct_index = options.index(correct_text)

            questions.append({
                "question"      : row["question"],
                "options"       : options,
                "correct_index" : correct_index,
            })

        return questions

    def get_question_count(self, category: str, difficulty: str) -> int:
        """
        Returns how many questions are available for a category/difficulty.
        Useful for validation before starting a quiz.

        Parameters:
            category   (str): Quiz category.
            difficulty (str): Difficulty level.

        Returns:
            int: Number of available questions.
        """
        self.cursor.execute(
            "SELECT COUNT(*) FROM questions WHERE category = ? AND difficulty = ?",
            (category, difficulty)
        )
        return self.cursor.fetchone()[0]

    # ══════════════════════════════════════════════════════
    #   LEADERBOARD OPERATIONS
    # ══════════════════════════════════════════════════════

    def save_result(
        self,
        username  : str,
        category  : str,
        difficulty: str,
        score     : int,
        total     : int,
        percentage: float,
        time_taken: int,
    ) -> bool:
        """
        Saves a completed quiz result to the leaderboard table.

        Parameters:
            username   (str)  : Player's username.
            category   (str)  : Quiz category played.
            difficulty (str)  : Difficulty level played.
            score      (int)  : Points scored.
            total      (int)  : Maximum possible points.
            percentage (float): Score percentage.
            time_taken (int)  : Total seconds taken.

        Returns:
            bool: True if saved successfully, False on error.
        """
        try:
            self.cursor.execute(
                """
                INSERT INTO leaderboard
                    (username, category, difficulty, score, total,
                     percentage, time_taken)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (username, category, difficulty, score, total,
                 percentage, time_taken)
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[DB ERROR] save_result: {e}")
            return False

    def set_setting(self, key: str, value: str) -> bool:
        """Stores a single app setting in SQLite."""
        try:
            self.cursor.execute(
                "INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value)),
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[DB ERROR] set_setting: {e}")
            return False

    def get_setting(self, key: str, default: str = "") -> str:
        """Reads a single app setting from SQLite."""
        self.cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = self.cursor.fetchone()
        return row[0] if row else default

    def get_badge_definitions(self) -> list:
        """Returns the list of badge definitions supported by the app."""
        return [dict(badge) for badge in BADGE_DEFINITIONS]

    def get_user_achievements(self, username: str) -> list:
        """Returns all unlocked achievements for a user, newest first."""
        username = (username or "").strip()
        if not username:
            return []

        self.cursor.execute(
            """
            SELECT badge_key, badge_title, badge_description, unlocked_at
            FROM achievements
            WHERE username = ? COLLATE NOCASE
            ORDER BY unlocked_at DESC
            """,
            (username,),
        )
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def unlock_achievements(self, username: str, result: dict) -> list:
        """Unlocks any new achievements for a completed quiz result."""
        username = (username or "").strip()
        if not username or not result:
            return []

        total_attempts = len(self.search_scores(username))
        percentage = float(result.get("percentage", 0) or 0)
        time_taken = int(result.get("time_taken", 0) or 0)
        score = int(result.get("score", 0) or 0)
        total = int(result.get("total", 0) or 0)

        unlocked = []
        existing = {row["badge_key"] for row in self.get_user_achievements(username)}

        if "first_quiz" not in existing and total_attempts >= 1:
            unlocked.append(self._insert_achievement(username, "first_quiz"))

        if "score_above_80" not in existing and percentage >= 80:
            unlocked.append(self._insert_achievement(username, "score_above_80"))

        if "score_above_90" not in existing and percentage >= 90:
            unlocked.append(self._insert_achievement(username, "score_above_90"))

        if "five_quiz_streak" not in existing and total_attempts >= 5:
            unlocked.append(self._insert_achievement(username, "five_quiz_streak"))

        if "under_two_minutes" not in existing and time_taken <= 120:
            unlocked.append(self._insert_achievement(username, "under_two_minutes"))

        if "perfect_accuracy" not in existing and total > 0 and score >= total and percentage >= 100:
            unlocked.append(self._insert_achievement(username, "perfect_accuracy"))

        self.conn.commit()
        return unlocked

    def _insert_achievement(self, username: str, badge_key: str) -> dict:
        """Inserts a new achievement row and returns a readable dict."""
        badge = next((item for item in BADGE_DEFINITIONS if item["key"] == badge_key), None)
        if not badge:
            return {}

        self.cursor.execute(
            """
            INSERT INTO achievements (username, badge_key, badge_title, badge_description)
            VALUES (?, ?, ?, ?)
            """,
            (
                username,
                badge_key,
                badge["title"],
                badge["description"],
            ),
        )
        self.conn.commit()
        return {
            "key": badge_key,
            "title": badge["title"],
            "description": badge["description"],
            "badge_key": badge_key,
            "badge_title": badge["title"],
            "badge_description": badge["description"],
        }

    def get_leaderboard(
        self,
        category  : str = None,
        difficulty: str = None,
        limit     : int = 20
    ) -> list:
        """
        Fetches leaderboard entries sorted by percentage descending,
        then by time_taken ascending (faster = better for equal scores).

        Optionally filters by category and/or difficulty.

        Parameters:
            category   (str|None): Filter by category (None = all).
            difficulty (str|None): Filter by difficulty (None = all).
            limit      (int)     : Max rows to return.

        Returns:
            list[dict]: Each dict has leaderboard row fields.
        """
        # Build the query dynamically based on filters provided
        query  = "SELECT * FROM leaderboard WHERE 1=1"
        params = []

        if category:
            query  += " AND category = ?"
            params.append(category)

        if difficulty:
            query  += " AND difficulty = ?"
            params.append(difficulty)

        query += " ORDER BY percentage DESC, time_taken ASC LIMIT ?"
        params.append(limit)

        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()

        # Convert sqlite3.Row objects to plain dicts
        return [dict(row) for row in rows]

    def search_scores(self, username: str) -> list:
        """
        Returns all leaderboard entries for a specific username.
        Used on the 'Search Previous Scores' feature.

        Parameters:
            username (str): The username to search for.

        Returns:
            list[dict]: All scores for that user (newest first).
        """
        self.cursor.execute(
            """
            SELECT * FROM leaderboard
            WHERE username = ? COLLATE NOCASE
            ORDER BY played_at DESC
            """,
            (username.strip(),)
        )
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def reset_leaderboard(self) -> bool:
        """
        Deletes ALL entries from the leaderboard table.
        This is an irreversible action — confirmed by the user in the UI.

        Returns:
            bool: True if reset succeeded, False on error.
        """
        try:
            self.cursor.execute("DELETE FROM leaderboard")
            # Reset the auto-increment counter as well
            self.cursor.execute(
                "DELETE FROM sqlite_sequence WHERE name='leaderboard'"
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[DB ERROR] reset_leaderboard: {e}")
            return False

    def get_user_best_score(self, username: str, category: str, difficulty: str) -> dict:
        """
        Returns the best (highest percentage) score for a user
        in a specific category and difficulty.

        Parameters:
            username   (str): Player's username.
            category   (str): Quiz category.
            difficulty (str): Difficulty level.

        Returns:
            dict | None: Best score row, or None if no record exists.
        """
        self.cursor.execute(
            """
            SELECT * FROM leaderboard
            WHERE username = ? COLLATE NOCASE
              AND category = ?
              AND difficulty = ?
            ORDER BY percentage DESC, time_taken ASC
            LIMIT 1
            """,
            (username.strip(), category, difficulty)
        )
        row = self.cursor.fetchone()
        return dict(row) if row else None

    # ══════════════════════════════════════════════════════
    #   CONNECTION MANAGEMENT
    # ══════════════════════════════════════════════════════

    def close(self):
        """
        Closes the database connection gracefully.
        Always call this before the app exits to prevent
        data corruption or locked .db files.
        """
        if self.conn:
            self.conn.close()
