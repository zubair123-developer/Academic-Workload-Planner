import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.environ.get('AWP_DB_PATH', str(Path(__file__).resolve().parent / 'academic.db')))


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = get_connection()
    try:
        connection.executescript('''
        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT NOT NULL UNIQUE,
          password_hash TEXT NOT NULL,
          role TEXT NOT NULL DEFAULT 'student'
        );
        CREATE TABLE IF NOT EXISTS courses (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          course_name TEXT NOT NULL,
          course_code TEXT NOT NULL,
          UNIQUE(user_id, course_code),
          UNIQUE(id, user_id)
        );
        CREATE TABLE IF NOT EXISTS tasks (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          course_id INTEGER NOT NULL,
          title TEXT NOT NULL,
          task_type TEXT NOT NULL DEFAULT 'Assignment',
          due_date TEXT NOT NULL,
          importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 5),
          estimated_hours REAL NOT NULL CHECK(estimated_hours > 0),
          completed_hours REAL NOT NULL DEFAULT 0 CHECK(completed_hours >= 0),
          status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'in_progress', 'completed')),
          FOREIGN KEY(course_id,user_id) REFERENCES courses(id,user_id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS availability (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          study_date TEXT NOT NULL,
          available_hours REAL NOT NULL CHECK(available_hours >= 0 AND available_hours <= 24),
          UNIQUE(user_id,study_date)
        );
        CREATE TABLE IF NOT EXISTS dependencies (
          task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
          depends_on_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
          PRIMARY KEY(task_id,depends_on_id),
          CHECK(task_id != depends_on_id)
        );
        CREATE INDEX IF NOT EXISTS idx_tasks_owner_deadline ON tasks(user_id,due_date);
        CREATE INDEX IF NOT EXISTS idx_avail_owner_day ON availability(user_id,study_date);
        ''')
        connection.commit()
    finally:
        connection.close()


if __name__ == '__main__':
    init_db()
    print('Database initialized: users, courses, tasks, availability, dependencies.')
