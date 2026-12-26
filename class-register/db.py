import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("school.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS classes(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS students(
  id INTEGER PRIMARY KEY,
  class_id INTEGER NOT NULL REFERENCES classes(id),
  roll_no INTEGER NOT NULL, name TEXT NOT NULL,
  UNIQUE(class_id, roll_no));
CREATE TABLE IF NOT EXISTS assessments(
  id INTEGER PRIMARY KEY,
  class_id INTEGER NOT NULL REFERENCES classes(id),
  subject TEXT NOT NULL, title TEXT NOT NULL,
  held_on TEXT NOT NULL, max_marks REAL NOT NULL CHECK(max_marks > 0));
CREATE TABLE IF NOT EXISTS scores(
  assessment_id INTEGER REFERENCES assessments(id),
  student_id INTEGER REFERENCES students(id),
  marks REAL, PRIMARY KEY(assessment_id, student_id));
CREATE TABLE IF NOT EXISTS attendance(
  student_id INTEGER REFERENCES students(id),
  day TEXT NOT NULL, present INTEGER NOT NULL,
  PRIMARY KEY(student_id, day));
"""


def run(sql, params=()):
    """Run one statement and return any rows as a list of dicts."""
    with closing(sqlite3.connect(DB)) as con:
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        with con:
            return [dict(r) for r in con.execute(sql, params).fetchall()]


def init():
    with closing(sqlite3.connect(DB)) as con:
        con.executescript(SCHEMA)