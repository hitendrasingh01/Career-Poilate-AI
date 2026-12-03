import json
import sqlite3
from datetime import datetime


def get_connection(database_path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(database_path):
    with get_connection(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                target_role TEXT NOT NULL,
                extracted_skills TEXT NOT NULL,
                scores_json TEXT NOT NULL,
                suggestions_json TEXT NOT NULL,
                passport_json TEXT NOT NULL,
                report_path TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def save_analysis(database_path, user_name, target_role, extracted_skills, scores, suggestions, passport, report_path):
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO analyses (
                user_name,
                target_role,
                extracted_skills,
                scores_json,
                suggestions_json,
                passport_json,
                report_path,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_name or "Student",
                target_role,
                json.dumps(extracted_skills),
                json.dumps(scores),
                json.dumps(suggestions),
                json.dumps(passport),
                report_path,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        connection.commit()
        return cursor.lastrowid


def get_analysis(database_path, analysis_id):
    with get_connection(database_path) as connection:
        row = connection.execute(
            "SELECT * FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()

    return row
