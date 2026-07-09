import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import database
from quiz import QuizSession


class QuizSessionTests(unittest.TestCase):
    def test_marks_only_correct_answers_and_tracks_progress(self):
        session = QuizSession(
            username="test",
            category="Python",
            difficulty="Easy",
            questions=[
                {"question": "Q1", "options": ["A", "B", "C", "D"], "correct_index": 1},
                {"question": "Q2", "options": ["A", "B", "C", "D"], "correct_index": 3},
            ],
        )

        session.submit_answer(0)
        session.submit_answer(3)

        self.assertEqual(session.score, 20)
        self.assertEqual(session.correct_count, 2)
        self.assertEqual(session.wrong_count, 0)

    def test_wrong_answer_does_not_add_marks(self):
        session = QuizSession(
            username="test",
            category="Python",
            difficulty="Easy",
            questions=[
                {"question": "Q1", "options": ["A", "B", "C", "D"], "correct_index": 0},
            ],
        )
        session.submit_answer(-1)
        self.assertEqual(session.correct_count, 0)
        self.assertEqual(session.score, 0)


class AchievementTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = os.path.join(self.tmpdir, "test_quiz_app.db")
        self.db = database.DatabaseManager()
        self.db.initialize()

    def tearDown(self):
        self.db.close()
        database.DB_PATH = self.original_db_path
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_unlocks_first_quiz_and_perfect_accuracy_badges(self):
        unlocked = self.db.unlock_achievements(
            username="alice",
            result={"percentage": 100.0, "time_taken": 30, "score": 10, "total": 10},
        )

        self.assertEqual([item["key"] for item in unlocked], ["first_quiz", "perfect_accuracy"])

        saved = self.db.get_user_achievements("alice")
        self.assertEqual({item["badge_key"] for item in saved}, {"first_quiz", "perfect_accuracy"})

    def test_settings_are_persisted_and_retrieved(self):
        self.db.set_setting("theme", "dark")
        self.db.set_setting("timer_enabled", "0")

        self.assertEqual(self.db.get_setting("theme", "light"), "dark")
        self.assertEqual(self.db.get_setting("timer_enabled", "1"), "0")


if __name__ == "__main__":
    unittest.main()
