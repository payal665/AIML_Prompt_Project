"""
db_utils.py
------------
Handles all SQLite database operations for storing student activity:
    - Quiz attempts and scores
    - Topics studied (notes generated / questions asked)
    - Activity log for the Dashboard page

The database file is created automatically at: database/study_assistant.db
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join("database", "study_assistant.db")


def get_connection():
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn


def init_db():
    """Create tables if they do not already exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            subject TEXT,
            score INTEGER,
            total INTEGER,
            timestamp TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS topics_studied (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            subject TEXT,
            difficulty TEXT,
            activity_type TEXT,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()


def log_quiz_attempt(topic, subject, score, total):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO quiz_attempts (topic, subject, score, total, timestamp) VALUES (?, ?, ?, ?, ?)",
        (topic, subject, score, total, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def log_topic_activity(topic, subject, difficulty, activity_type):
    """activity_type examples: 'Ask AI', 'Notes Generator', 'Difficulty Predictor', 'Quiz Generator'"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO topics_studied (topic, subject, difficulty, activity_type, timestamp) VALUES (?, ?, ?, ?, ?)",
        (topic, subject, difficulty, activity_type, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_quiz_stats():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*), AVG(score * 100.0 / total) FROM quiz_attempts")
    row = cur.fetchone()
    conn.close()
    total_quizzes = row[0] or 0
    avg_score = round(row[1], 2) if row[1] is not None else 0
    return total_quizzes, avg_score


def get_topics_distribution():
    """Returns count of Easy / Medium / Hard topics studied."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT difficulty, COUNT(*) FROM topics_studied WHERE difficulty IS NOT NULL GROUP BY difficulty")
    rows = cur.fetchall()
    conn.close()
    dist = {"Easy": 0, "Medium": 0, "Hard": 0}
    for difficulty, count in rows:
        if difficulty in dist:
            dist[difficulty] = count
    return dist


def get_recent_activities(limit=10):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT topic, subject, difficulty, activity_type, timestamp FROM topics_studied ORDER BY id DESC LIMIT ?",
        (limit,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def get_unique_topics_count():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(DISTINCT topic) FROM topics_studied")
    row = cur.fetchone()
    conn.close()
    return row[0] or 0
