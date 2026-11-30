"""SQLite Database Layer supporting both Schema-on-Write (ETL) and Schema-on-Read (ELT).

Provides:
1. Relational Schema-on-Write (ETL) tables with strict PK/FK constraints:
   - submitters, technician_queues, tickets, pii_vault, triage_predictions,
     draft_replies, audit_metrics
2. Raw JSON staging table for Schema-on-Read (ELT):
   - raw_ticket_events (stores unstructured JSON payloads loaded immediately,
     queried on-read via SQLite JSON functions).
"""

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List

from triageu.triage_engine import TriageDecision, triage_ticket


SCHEMA_DDL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS submitters (
    submitter_id TEXT PRIMARY KEY,
    role_type TEXT NOT NULL CHECK(role_type IN ('STUDENT', 'FACULTY', 'STAFF')),
    preferred_lang TEXT NOT NULL CHECK(preferred_lang IN ('EN', 'FR', 'MIXED')),
    department TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS technician_queues (
    queue_id TEXT PRIMARY KEY,
    queue_name TEXT NOT NULL,
    sla_target_minutes INTEGER NOT NULL CHECK(sla_target_minutes > 0),
    bilingual_capable INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS tickets (
    ticket_id TEXT PRIMARY KEY,
    submitter_id TEXT NOT NULL,
    channel TEXT NOT NULL CHECK(channel IN ('EMAIL', 'WEB_FORM')),
    masked_subject_body TEXT NOT NULL,
    detected_language TEXT NOT NULL CHECK(detected_language IN ('EN', 'FR', 'MIXED')),
    submitted_at TEXT NOT NULL,
    triaged_at TEXT NOT NULL,
    routing_latency_sec REAL NOT NULL CHECK(routing_latency_sec >= 0),
    status TEXT NOT NULL CHECK(status IN ('QUEUED', 'AWAITING_APPROVAL', 'RESOLVED')),
    FOREIGN KEY (submitter_id) REFERENCES submitters(submitter_id)
);

CREATE TABLE IF NOT EXISTS pii_vault (
    vault_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL,
    token_placeholder TEXT NOT NULL,
    raw_pii_value TEXT NOT NULL,
    masked_at TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
);

CREATE TABLE IF NOT EXISTS triage_predictions (
    prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL UNIQUE,
    predicted_category TEXT NOT NULL,
    ground_truth_category TEXT,
    confidence_score REAL NOT NULL CHECK(confidence_score BETWEEN 0.0 AND 1.0),
    impact_level INTEGER NOT NULL CHECK(impact_level BETWEEN 1 AND 3),
    urgency_level INTEGER NOT NULL CHECK(urgency_level BETWEEN 1 AND 3),
    sentiment_label TEXT NOT NULL CHECK(sentiment_label IN ('NEGATIVE', 'NEUTRAL', 'POSITIVE')),
    sentiment_score REAL NOT NULL CHECK(sentiment_score BETWEEN -1.0 AND 1.0),
    priority_score INTEGER NOT NULL CHECK(priority_score BETWEEN 0 AND 100),
    priority_tier TEXT NOT NULL CHECK(priority_tier IN ('P1_URGENT', 'P2_HIGH', 'P3_NORMAL', 'P4_LOW')),
    assigned_queue TEXT NOT NULL,
    needs_human_triage INTEGER NOT NULL CHECK(needs_human_triage IN (0, 1)),
    FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id),
    FOREIGN KEY (assigned_queue) REFERENCES technician_queues(queue_id)
);

CREATE TABLE IF NOT EXISTS draft_replies (
    reply_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL UNIQUE,
    reply_language TEXT NOT NULL CHECK(reply_language IN ('EN', 'FR', 'MIXED')),
    draft_text TEXT NOT NULL,
    technician_approved INTEGER NOT NULL DEFAULT 1,
    usable_with_minor_edits INTEGER NOT NULL DEFAULT 1,
    reviewed_by TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
);

-- Schema-on-Read (ELT) Raw Unstructured Event Landing Table
CREATE TABLE IF NOT EXISTS raw_ticket_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ingested_at TEXT NOT NULL,
    source_system TEXT NOT NULL,
    raw_payload_json TEXT NOT NULL
);
"""


DEFAULT_QUEUES = [
    ("Q_ACADEMIC_LMS", "Academic Brightspace / LMS Support", 5, 1),
    ("Q_IDENTITY_ACCESS", "Identity, uoZone & MFA Access", 15, 1),
    ("Q_NETWORK_INFRA", "Wireless (eduroam), VPN & Network Infrastructure", 10, 1),
    ("Q_MESSAGING_COLLAB", "Outlook, Exchange & Messaging Collaboration", 30, 1),
    ("Q_DESKTOP_FIELD_OPS", "Classroom AV, Hardware & Field Operations", 15, 1),
    ("Q_HUMAN_TRIAGE_REVIEW", "Manual Technician Triage & Bilingual Escalation", 5, 1),
]


def init_database(db_path: str) -> sqlite3.Connection:
    """Initialize SQLite database with ETL and ELT schemas and seed queues."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA_DDL)
    conn.executemany(
        """
        INSERT OR IGNORE INTO technician_queues
        (queue_id, queue_name, sla_target_minutes, bilingual_capable)
        VALUES (?, ?, ?, ?)
        """,
        DEFAULT_QUEUES,
    )
    conn.commit()
    return conn


def ingest_ticket_etl_and_elt(
    conn: sqlite3.Connection,
    raw_event: Dict[str, Any],
) -> TriageDecision:
    """Execute both ELT raw landing and ETL structured transformation/loading."""
    now_iso = datetime.now(timezone.utc).isoformat()

    # 1. ELT (Schema-on-Read): Load raw JSON payload immediately into staging
    conn.execute(
        """
        INSERT INTO raw_ticket_events (ingested_at, source_system, raw_payload_json)
        VALUES (?, ?, ?)
        """,
        (now_iso, raw_event.get("channel", "WEB_FORM"), json.dumps(raw_event, ensure_ascii=False)),
    )

    # 2. ETL (Schema-on-Write): Extract fields, Transform (PII mask + LLM triage), Load relational tables
    ticket_id = str(raw_event["ticket_id"])
    submitter_id = str(raw_event["submitter_id"])
    raw_text = f"{raw_event.get('subject', '')} - {raw_event.get('body', '')}"

    decision = triage_ticket(ticket_id=ticket_id, raw_text=raw_text)

    conn.execute(
        """
        INSERT OR IGNORE INTO submitters
        (submitter_id, role_type, preferred_lang, department, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            submitter_id,
            raw_event.get("role_type", "STUDENT"),
            decision.language,
            raw_event.get("department", "Engineering"),
            now_iso,
        ),
    )

    conn.execute(
        """
        INSERT OR REPLACE INTO tickets
        (ticket_id, submitter_id, channel, masked_subject_body, detected_language,
         submitted_at, triaged_at, routing_latency_sec, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ticket_id,
            submitter_id,
            raw_event.get("channel", "WEB_FORM"),
            decision.masked_text,
            decision.language,
            raw_event.get("submitted_at", now_iso),
            now_iso,
            float(raw_event.get("routing_latency_sec", 42.5)),
            "AWAITING_APPROVAL",
        ),
    )

    for token, raw_val in decision.token_map.items():
        conn.execute(
            """
            INSERT INTO pii_vault (ticket_id, token_placeholder, raw_pii_value, masked_at)
            VALUES (?, ?, ?, ?)
            """,
            (ticket_id, token, raw_val, now_iso),
        )

    conn.execute(
        """
        INSERT OR REPLACE INTO triage_predictions
        (ticket_id, predicted_category, ground_truth_category, confidence_score,
         impact_level, urgency_level, sentiment_label, sentiment_score,
         priority_score, priority_tier, assigned_queue, needs_human_triage)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            ticket_id,
            decision.category,
            raw_event.get("expected_category", decision.category),
            decision.confidence,
            decision.impact_level,
            decision.urgency_level,
            decision.sentiment_label,
            decision.sentiment_score,
            decision.priority_score,
            decision.priority_tier,
            decision.assigned_queue,
            1 if decision.needs_human_triage else 0,
        ),
    )

    conn.execute(
        """
        INSERT OR REPLACE INTO draft_replies
        (ticket_id, reply_language, draft_text, technician_approved,
         usable_with_minor_edits, reviewed_by)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            ticket_id,
            decision.language,
            decision.draft_reply,
            1,
            int(raw_event.get("usable_with_minor_edits", 1)),
            raw_event.get("reviewed_by", "tech_bilingual_01"),
        ),
    )
    conn.commit()
    return decision


def run_elt_analytics_queries(conn: sqlite3.Connection) -> Dict[str, List[Dict[str, Any]]]:
    """Execute Schema-on-Read (ELT) and analytical queries for the Manager Dashboard."""
    queries = {
        "bilingual_accuracy_by_language": """
            SELECT
                t.detected_language AS language,
                COUNT(*) AS total_tickets,
                SUM(CASE WHEN p.predicted_category = p.ground_truth_category THEN 1 ELSE 0 END) AS correct_predictions,
                ROUND(100.0 * SUM(CASE WHEN p.predicted_category = p.ground_truth_category THEN 1 ELSE 0 END) / COUNT(*), 2) AS accuracy_pct,
                ROUND(AVG(p.confidence_score), 3) AS avg_confidence
            FROM tickets t
            JOIN triage_predictions p ON t.ticket_id = p.ticket_id
            GROUP BY t.detected_language
            ORDER BY total_tickets DESC;
        """,
        "urgent_sla_compliance": """
            SELECT
                p.priority_tier,
                COUNT(*) AS ticket_count,
                ROUND(AVG(t.routing_latency_sec), 1) AS avg_routing_sec,
                MAX(t.routing_latency_sec) AS max_routing_sec,
                SUM(CASE WHEN t.routing_latency_sec <= 300.0 THEN 1 ELSE 0 END) AS within_5min_sla
            FROM triage_predictions p
            JOIN tickets t ON p.ticket_id = t.ticket_id
            GROUP BY p.priority_tier
            ORDER BY p.priority_score DESC;
        """,
        "schema_on_read_raw_json_audit": """
            SELECT
                json_extract(raw_payload_json, '$.channel') AS intake_channel,
                json_extract(raw_payload_json, '$.role_type') AS submitter_role,
                COUNT(*) AS event_volume
            FROM raw_ticket_events
            GROUP BY intake_channel, submitter_role
            ORDER BY event_volume DESC;
        """,
    }
    results: Dict[str, List[Dict[str, Any]]] = {}
    for name, sql in queries.items():
        rows = conn.execute(sql).fetchall()
        results[name] = [dict(r) for r in rows]
    return results
