"""
SysFix Memory Store

CRUD operations for incidents, evidence, and actions.
All database interactions go through this module.
"""

from datetime import datetime
from sysfix.memory.db import get_connection
from sysfix.logger import logger


# ============================================================
# INCIDENTS
# ============================================================

def save_incident(
    incident_id: str,
    title: str,
    category: str,
    sub_type: str = "",
    status: str = "planned",
    confidence: int = 0,
    root_cause: str = "",
) -> None:
    """Save a new incident to the database."""
    conn = get_connection()
    try:
        conn.execute(
            """INSERT INTO incidents (id, title, category, sub_type, status, confidence, root_cause)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (incident_id, title, category, sub_type, status, confidence, root_cause),
        )
        conn.commit()
        logger.info(f"Incident saved: {incident_id}")
    finally:
        conn.close()


def get_incident(incident_id: str) -> dict | None:
    """Get a single incident by ID."""
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM incidents WHERE id = ?", (incident_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def list_incidents(limit: int = 20, category: str | None = None) -> list[dict]:
    """List recent incidents, optionally filtered by category."""
    conn = get_connection()
    try:
        if category:
            rows = conn.execute(
                "SELECT * FROM incidents WHERE category = ? ORDER BY created_at DESC LIMIT ?",
                (category, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM incidents ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def update_incident_status(incident_id: str, status: str, root_cause: str = "") -> None:
    """Update an incident's status and optionally root cause."""
    conn = get_connection()
    try:
        conn.execute(
            """UPDATE incidents SET status = ?, root_cause = ?, updated_at = ?
               WHERE id = ?""",
            (status, root_cause, datetime.now().isoformat(), incident_id),
        )
        conn.commit()
        logger.info(f"Incident updated: {incident_id} → {status}")
    finally:
        conn.close()


# ============================================================
# STATS
# ============================================================

def get_stats() -> dict:
    """Get overall statistics for the sysfix stats command."""
    conn = get_connection()
    try:
        total = conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0]
        resolved = conn.execute(
            "SELECT COUNT(*) FROM incidents WHERE status = 'resolved'"
        ).fetchone()[0]
        unresolved = conn.execute(
            "SELECT COUNT(*) FROM incidents WHERE status = 'unresolved'"
        ).fetchone()[0]
        needs_review = conn.execute(
            "SELECT COUNT(*) FROM incidents WHERE status = 'needs_human_review'"
        ).fetchone()[0]

        # Per-category breakdown
        categories = conn.execute(
            "SELECT category, COUNT(*) as count FROM incidents GROUP BY category ORDER BY count DESC"
        ).fetchall()

        # Average confidence
        avg_conf = conn.execute(
            "SELECT AVG(confidence) FROM incidents WHERE confidence > 0"
        ).fetchone()[0]

        return {
            "total": total,
            "resolved": resolved,
            "unresolved": unresolved,
            "needs_review": needs_review,
            "success_rate": round((resolved / total) * 100, 1) if total > 0 else 0,
            "avg_confidence": round(avg_conf, 1) if avg_conf else 0,
            "by_category": {row["category"]: row["count"] for row in categories},
        }
    finally:
        conn.close()
