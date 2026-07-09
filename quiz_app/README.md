# 🧠 QuizMaster Pro
### A Python Desktop Quiz Application — B.Tech Microproject

---

## 📖 Project Description

**QuizMaster Pro** is a feature-rich desktop quiz application built using **Python 3**, **Tkinter**, and **SQLite**. It provides an engaging quiz experience across multiple categories and difficulty levels, with a persistent leaderboard, dark/light mode, and a professional-looking UI.

This project was developed as a **B.Tech Semester Microproject**, demonstrating concepts of:
- Object-Oriented Programming (OOP)
- GUI development with Tkinter/ttk
- Database management with SQLite3
- Modular project structure
- Separation of business logic from UI

---

## 📁 Folder Structure

```
quiz_app/
│
├── main.py          ← Entry point. Run this file to start the app.
├── constants.py     ← All colors, fonts, and app-wide settings
├── utils.py         ← Helper functions + RoundedButton widget
├── database.py      ← All SQLite operations (CRUD)
├── quiz.py          ← Quiz session logic (scoring, timer state)
├── ui.py            ← All 9 GUI screens (Tkinter)
│
├── assets/          ← Optional icons/images
│   └── icon.ico
│
├── quiz_app.db      ← SQLite database (auto-created on first run)
└── README.md        ← This documentation file
```

---

## 🗄️ Database Design

Three tables are automatically created in `quiz_app.db`:

### `users`
| Column     | Type    | Description               |
|------------|---------|---------------------------|
| id         | INTEGER | Primary key (auto)        |
| username   | TEXT    | Unique username           |
| created_at | TEXT    | Registration timestamp    |

### `questions`
| Column     | Type    | Description                          |
|------------|---------|--------------------------------------|
| id         | INTEGER | Primary key (auto)                   |
| category   | TEXT    | Python / General Knowledge / Science |
| difficulty | TEXT    | Easy / Medium / Hard                 |
| question   | TEXT    | Question text                        |
| option_a   | TEXT    | Option A                             |
| option_b   | TEXT    | Option B                             |
| option_c   | TEXT    | Option C                             |
| option_d   | TEXT    | Option D                             |
| answer     | TEXT    | Correct answer letter (A/B/C/D)      |

### `leaderboard`
| Column     | Type    | Description                     |
|------------|---------|---------------------------------|
| id         | INTEGER | Primary key (auto)              |
| username   | TEXT    | Player's username               |
| category   | TEXT    | Category played                 |
| difficulty | TEXT    | Difficulty level                |
| score      | INTEGER | Points scored (max 100)         |
| total      | INTEGER | Maximum possible score          |
| percentage | REAL    | Score percentage                |
| time_taken | INTEGER | Total seconds taken             |
| played_at  | TEXT    | Timestamp of the attempt        |

---

## ⚙️ Technology Stack

| Technology     | Purpose                              |
|----------------|--------------------------------------|
| Python 3       | Core programming language            |
| Tkinter + ttk  | GUI framework (built-in to Python)   |
| SQLite3        | Database (built-in, no server needed)|
| OOP            | Classes, encapsulation, modularity   |
| Custom Widgets | Canvas-based RoundedButton           |

---

## ✨ Features

- ✅ **9 Screens**: Welcome, Login, Home, Category, Difficulty, Quiz, Result, Leaderboard, About
- ✅ **3 Categories**: Python 🐍, General Knowledge 🌍, Science 🔬
- ✅ **3 Difficulty Levels**: Easy 🟢, Medium 🟡, Hard 🔴
- ✅ **90 Questions**: 10 per category per difficulty
- ✅ **Randomized**: Questions and answer options shuffled every time
- ✅ **30-Second Timer**: Per question with colour-coded countdown
- ✅ **Auto-Submit**: On timer expiry
- ✅ **Progress Bar**: Shows quiz completion percentage
- ✅ **Instant Feedback**: Green/red flash on correct/wrong answer
- ✅ **Scoring**: 10 points per correct answer (max 100)
- ✅ **Grade + Performance**: A+/A/B/C/D/F and Excellent/Good/Average/Needs Improvement
- ✅ **Motivational Quotes**: Random quote after each quiz
- ✅ **Fun Facts**: Random interesting fact after each quiz
- ✅ **Persistent Leaderboard**: Saved to SQLite; filterable by category/difficulty
- ✅ **Search**: Find scores by username
- ✅ **Reset Leaderboard**: Clear all entries (with confirmation)
- ✅ **Dark/Light Mode**: Toggle anytime from any screen
- ✅ **Exit Confirmation**: Dialog before quitting
- ✅ **Hover Effects**: On buttons and cards
- ✅ **User Stats**: Games played, best score, average on dashboard

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher installed
- No additional packages needed — all libraries are built-in!

### Steps

**1. Download / Clone the project:**
```
quiz_app/
  main.py, constants.py, utils.py, database.py, quiz.py, ui.py
```

**2. Open terminal in the `quiz_app` folder:**
```bash
cd path/to/quiz_app
```

**3. Run the application:**
```bash
python main.py
```

> On first run, `quiz_app.db` is automatically created with all 90 questions pre-loaded.

---

## 🎮 How to Play

1. **Launch** the app by running `python main.py`
2. **Enter your username** on the Login screen (3–20 characters)
   - New users are automatically registered
   - Returning users are logged in directly
3. **Click "Start Quiz"** from the Home Dashboard
4. **Select a Category**: Python, General Knowledge, or Science
5. **Select Difficulty**: Easy, Medium, or Hard
6. **Answer questions** — you have 30 seconds per question
   - Click an option to select it
   - Click "Submit Answer" to confirm
   - If time runs out, the question is auto-marked as wrong
7. **View your Results** — see your score, grade, a quote and a fun fact
8. **Check the Leaderboard** to see how you rank!

---

## 📊 Scoring System

| Correct Answers | Score | Percentage | Grade | Performance        |
|-----------------|-------|------------|-------|--------------------|
| 10 / 10         | 100   | 100%       | A+    | 🏆 Excellent        |
| 8–9 / 10        | 80–90 | 80–90%     | A     | 🏆 Excellent        |
| 6–7 / 10        | 60–70 | 60–70%     | B/C   | 👍 Good             |
| 4–5 / 10        | 40–50 | 40–50%     | D     | 📘 Average          |
| 0–3 / 10        | 0–30  | 0–30%      | F     | 💪 Needs Improvement|

---

## 🗂️ File Explanations (for Viva)

| File            | What to say                                                                      |
|-----------------|----------------------------------------------------------------------------------|
| `main.py`       | Entry point. Creates the Tk window, initializes DB and UI, starts event loop.    |
| `constants.py`  | Stores all fixed values — colors, fonts, categories — in one place.             |
| `utils.py`      | Helper functions and the custom RoundedButton widget.                            |
| `database.py`   | DatabaseManager class — creates tables, seeds questions, all SQL operations.     |
| `quiz.py`       | QuizSession class — manages Q&A flow, timer state, scoring, result calculation.  |
| `ui.py`         | AppUI class — all 9 Tkinter screens, widgets, and user interaction handlers.     |

---

## 🔮 Future Scope

- [ ] Add more question categories (History, Sports, Movies, etc.)
- [ ] Add multiplayer mode (2 players on same PC)
- [ ] Add sound effects for correct/wrong answers
- [ ] Export results to CSV/PDF
- [ ] Add image-based questions
- [ ] Add timed challenge mode (all questions in 3 minutes)
- [ ] Add an admin panel to add/edit questions
- [ ] Add user profile with avatar selection
- [ ] Deploy as a web app using Flask or FastAPI

---

## 📋 Requirements

```
Python >= 3.8
tkinter  (built-in)
sqlite3  (built-in)
```

No `requirements.txt` needed — all modules are from the Python standard library!

---

## 👨‍💻 Author

**[Your Name]**
B.Tech Student | Microproject — Quiz Application
Year: 2026

---

*Built with ❤️ using Python 3, Tkinter, and SQLite*
