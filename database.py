
import sqlite3
import json
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "leadflow.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS leads (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                name TEXT,
                email TEXT,
                phone TEXT,
                company TEXT,
                sender_id TEXT,
                message TEXT NOT NULL,
                received_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS webhook_events (
                event_id TEXT PRIMARY KEY,
                lead_id TEXT NOT NULL,
                source TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
            );

            CREATE INDEX IF NOT EXISTS idx_leads_email
            ON leads(email);

            CREATE INDEX IF NOT EXISTS idx_leads_phone
            ON leads(phone);

            CREATE TABLE IF NOT EXISTS qualification_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id TEXT NOT NULL,
                extraction_json TEXT NOT NULL,
                qualification_json TEXT NOT NULL,
                final_state TEXT NOT NULL,
                routing_json TEXT NOT NULL,
                processing_time_ms REAL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
            );

            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                details_json TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
            );

            CREATE TABLE IF NOT EXISTS error_queue (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id TEXT NOT NULL,
                error_message TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                attempts INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (lead_id) REFERENCES leads(id)
            );
        """)


def normalize_phone(phone):
    if not phone:
        return None
    digits = "".join(ch for ch in str(phone) if ch.isdigit())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    return digits or None


def save_lead(lead):
    now = datetime.now(timezone.utc).isoformat()

    email = lead.get("email")
    email = email.strip().lower() if email else None

    phone = lead.get("phone")
    phone = normalize_phone(phone)

    sender_id = lead.get("sender_id")
    event_id = lead["event_id"]

    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        previous_event = conn.execute(
            "SELECT lead_id FROM webhook_events WHERE event_id = ?",
            (event_id,)
        ).fetchone()

        if previous_event:
            existing = conn.execute(
                "SELECT * FROM leads WHERE id = ?",
                (previous_event["lead_id"],)
            ).fetchone()

            result = dict(existing)
            result["duplicate"] = True
            result["duplicate_event"] = True
            return result

        conditions = []
        values = []

        if email:
            conditions.append("LOWER(email) = ?")
            values.append(email)

        if phone:
            conditions.append("phone = ?")
            values.append(phone)

        if sender_id:
            conditions.append("sender_id = ?")
            values.append(sender_id)

        existing = None

        if conditions:
            query = (
                "SELECT * FROM leads WHERE "
                + " OR ".join(conditions)
                + " ORDER BY received_at ASC LIMIT 1"
            )
            existing = conn.execute(query, values).fetchone()

        if existing:
            lead_id = existing["id"]

            conn.execute("""
                UPDATE leads
                SET message = ?, updated_at = ?
                WHERE id = ?
            """, (lead["message"], now, lead_id))

            duplicate_contact = True

        else:
            lead_id = lead["id"]

            conn.execute("""
                INSERT INTO leads (
                    id, source, name, email, phone, company,
                    sender_id, message, received_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                lead_id,
                lead["source"],
                lead.get("name"),
                email,
                phone,
                lead.get("company"),
                sender_id,
                lead["message"],
                lead["received_at"],
                now
            ))

            duplicate_contact = False

        conn.execute("""
            INSERT INTO webhook_events (
                event_id, lead_id, source, message, created_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (event_id, lead_id, lead["source"], lead["message"], now))

        saved = conn.execute(
            "SELECT * FROM leads WHERE id = ?", (lead_id,)
        ).fetchone()

        result = dict(saved)
        result["duplicate"] = duplicate_contact
        result["duplicate_event"] = False

        return result


def save_qualification(lead_id, workflow):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO qualification_results (
                lead_id, extraction_json, qualification_json,
                final_state, routing_json, processing_time_ms, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            lead_id,
            json.dumps(workflow["extraction"]),
            json.dumps(workflow["qualification"]),
            workflow["final_state"],
            json.dumps(workflow["routing"]),
            workflow["processing_time_ms"],
            now
        ))


def log_audit(lead_id, event_type, details=None):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO audit_logs (
                lead_id, event_type, details_json, created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            lead_id,
            event_type,
            json.dumps(details or {}),
            now
        ))


def enqueue_error(lead_id, error_message):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO error_queue (
                lead_id, error_message, status, attempts,
                created_at, updated_at
            )
            VALUES (?, ?, 'PENDING', 1, ?, ?)
        """, (lead_id, error_message, now, now))


def get_table_counts():
    with get_connection() as conn:
        tables = [
            "leads",
            "webhook_events",
            "qualification_results",
            "audit_logs",
            "error_queue"
        ]

        return {
            table: conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            for table in tables
        }
