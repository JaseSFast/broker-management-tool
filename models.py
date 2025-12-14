import sqlite3
from pathlib import Path

DB_PATH = Path("broker_tool.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
              CREATE TABLE IF NOT EXISTS brokers (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              account_id TEXT,
              account_name TEXT,
              primary_ID TEXT,
              cluster_1 TEXT,
              cluster_2 TEXT,
              cluster_3 TEXT,
              ar TEXT,
              strategic_group TEXT
              )
        """)
    
    c.execute("""
              CREATE TABLE IF NOT EXISTS grouping_options(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              field_name TEXT,
              value TEXT,
              is_active INTEGER DEFAULT 1,
              sort_order INTEGER
              )
        """)
    
    conn.commit()
    conn.close()