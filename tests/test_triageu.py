"""Unit and Integration Tests for TriageU Prototype (Dynamic Code Analysis Suite)."""

import sqlite3
from pathlib import Path

from triageu.database import ingest_ticket_etl_and_elt, init_database, run_elt_analytics_queries
from triageu.language_sentiment import analyze_language_and_sentiment
from triageu.pii_masker import mask_ticket_pii
from triageu.synthetic_data import SYNTHETIC_TICKETS
from triageu.triage_engine import triage_ticket


def test_pii_masking_ferpa_compliance() -> None:
    """Verify student names, 9-digit student IDs, emails, and phones are scrubbed."""
    raw = (
        "Hello, my name is Fikunmi Olusanya, student ID 300123456, "
        "email folus001@uottawa.ca, phone 613-555-0199. I cannot log in."
    )
    res = mask_ticket_pii(raw)
    assert "300123456" not in res.masked_text
    assert "folus001@uottawa.ca" not in res.masked_text
    assert "613-555-0199" not in res.masked_text
    assert "Fikunmi Olusanya" not in res.masked_text
    assert res.pii_count == 4
    assert len(res.token_map) == 4


def test_empty_pii_masking() -> None:
    """Verify empty text returns clean empty MaskResult."""
    res = mask_ticket_pii("")
    assert res.masked_text == ""
    assert res.pii_count == 0


def test_bilingual_language_detection() -> None:
    """Verify English, French, and Mixed-language tickets are accurately detected."""
    en_res = analyze_language_and_sentiment("Hello, my password cannot login to Outlook email.")
    fr_res = analyze_language_and_sentiment(
        "Bonjour, je ne peux pas connecter mon mot de passe courriel aujourd'hui."
    )
    mix_res = analyze_language_and_sentiment(
        "Bonjour, my password is locked and je ne peux pas login to my course."
    )
    empty_res = analyze_language_and_sentiment("12345 ???")

    assert en_res.language == "EN"
    assert fr_res.language == "FR"
    assert mix_res.language == "MIXED"
    assert empty_res.language == "EN"


def test_impact_first_priority_over_loud_complaint() -> None:
    """Verify Risk R9 mitigation: serious outage outranks a furious single-user ticket."""
    outage_decision = triage_ticket(
        "T-OUTAGE",
        "Brightspace LMS outage for the whole class of 100 students during exam right now.",
    )
    loud_complaint = triage_ticket(
        "T-LOUD",
        "THIS IS UNACCEPTABLE!! I am furious and angry! Reset my uoZone password ASAP!!!",
    )

    assert outage_decision.priority_tier == "P1_URGENT"
    assert outage_decision.priority_score > loud_complaint.priority_score
    assert loud_complaint.sentiment_label == "NEGATIVE"


def test_low_confidence_routes_to_human_triage() -> None:
    """Verify ambiguous out-of-domain tickets route to Q_HUMAN_TRIAGE_REVIEW."""
    decision = triage_ticket("T-AMB", "Where can I pay for a campus parking garage permit?")
    assert decision.category == "OTHER"
    assert decision.needs_human_triage is True
    assert decision.assigned_queue == "Q_HUMAN_TRIAGE_REVIEW"


def test_end_to_end_etl_elt_and_accuracy_targets(tmp_path: Path) -> None:
    """Verify ETL/ELT persistence and >= 85% accuracy across EN, FR, and MIXED tickets."""
    db_file = str(tmp_path / "test_triageu.db")
    conn: sqlite3.Connection = init_database(db_file)

    for event in SYNTHETIC_TICKETS:
        ingest_ticket_etl_and_elt(conn, event)

    analytics = run_elt_analytics_queries(conn)
    lang_rows = analytics["bilingual_accuracy_by_language"]
    assert len(lang_rows) == 3

    for row in lang_rows:
        assert row["accuracy_pct"] >= 85.0, f"Language {row['language']} below 85% target"

    sla_rows = analytics["urgent_sla_compliance"]
    p1_rows = [r for r in sla_rows if r["priority_tier"] == "P1_URGENT"]
    assert len(p1_rows) == 1
    assert p1_rows[0]["max_routing_sec"] <= 300.0
    conn.close()
