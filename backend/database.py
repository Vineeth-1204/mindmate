"""
Database Layer: SQLite persistence for facts, telemetry history, mood check-ins, and schedules.
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Any, Optional

DB_FILE = "mindmate.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Telemetry & Facts Log Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS telemetry_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            telemetry_data TEXT,
            derived_state TEXT,
            asserted_facts TEXT
        )
    """)
    
    # Mood Check-in Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mood_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            mood TEXT,
            notes TEXT
        )
    """)
    
    # Daily Schedule Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_str TEXT UNIQUE,
            schedule_json TEXT,
            wellness_score REAL
        )
    """)
    
    conn.commit()
    conn.close()

def log_telemetry(telemetry: Dict[str, Any], state: str, facts: List[str]):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO telemetry_logs (telemetry_data, derived_state, asserted_facts) VALUES (?, ?, ?)",
        (json.dumps(telemetry), state, json.dumps(facts))
    )
    conn.commit()
    conn.close()

def log_mood(mood: str, notes: str = ""):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO mood_logs (mood, notes) VALUES (?, ?)", (mood, notes))
    conn.commit()
    conn.close()

def get_recent_moods(limit: int = 10) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, mood, notes FROM mood_logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def save_schedule(date_str: str, schedule: Dict[str, str], wellness_score: float):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO daily_schedules (date_str, schedule_json, wellness_score)
        VALUES (?, ?, ?)
    """, (date_str, json.dumps(schedule), wellness_score))
    conn.commit()
    conn.close()

def get_schedule(date_str: str) -> Optional[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT schedule_json, wellness_score FROM daily_schedules WHERE date_str = ?", (date_str,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {
            "schedule": json.loads(row["schedule_json"]),
            "wellness_score": row["wellness_score"]
        }
    return None
