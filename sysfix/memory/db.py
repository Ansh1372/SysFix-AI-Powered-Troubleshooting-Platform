"""
SysFix Database

SQLite setup and connection management.
Creates tables on first run automatically.
"""

import sqlite3
from pathlib import Path
from sysfix.config import settings
from sysfix.logger import logger


def get_connection() -> sqlite3.Connection:
    """Get a SQLite connection. Creates database and tables if they don't exist."""
    settings.ensure_dirs()

    db_path = settings.DB_PATH
    is_new = not db_path.exists()

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row  # Access columns by name
    conn.execute("PRAGMA journal_mode=WAL")  # Better concurrent access

    if is_new:
        _create_tables(conn)
        logger.info(f"Database created at {db_path}")

    return conn


def _create_tables(conn: sqlite3.Connection):
    """Create all required tables."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS incidents (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            sub_type TEXT DEFAULT '',
            root_cause TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'planned',
            confidence INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT NOT NULL,
            command TEXT NOT NULL,
            output TEXT DEFAULT '',
            return_code INTEGER DEFAULT 0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        );

        CREATE TABLE IF NOT EXISTS actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT NOT NULL,
            action TEXT NOT NULL,
            result TEXT DEFAULT '',
            approved BOOLEAN DEFAULT 0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        );

        CREATE INDEX IF NOT EXISTS idx_evidence_incident ON evidence(incident_id);
        CREATE INDEX IF NOT EXISTS idx_actions_incident ON actions(incident_id);
        CREATE INDEX IF NOT EXISTS idx_incidents_category ON incidents(category);
        CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status);
    """)
    conn.commit()
    logger.info("Database tables created")


def check_database() -> bool:
    """Health check — verify database is accessible."""
    try:
        conn = get_connection()
        conn.execute("SELECT 1")
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False
