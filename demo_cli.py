"""Interactive CLI Demo for TriageU Prototype.

Run this script to see TriageU process English, French, and Mixed-language
tickets step-by-step (PII masking -> Language/Sentiment -> Category/Priority ->
Queue Routing -> Draft Reply) and inspect live SQLite database metrics.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from triageu.database import init_database, run_elt_analytics_queries  # noqa: E402
from triageu.triage_engine import triage_ticket  # noqa: E402


DEMO_SAMPLES = [
    (
        "DEMO-EN-OUTAGE",
        "URGENT: Brightspace LMS down during final exam! My name is Dr. Sarah Connor "
        "(sconnor@uottawa.ca, 613-555-0199). System down for the whole class of 100 students "
        "in SITE 2052 and exam starts right now!",
    ),
    (
        "DEMO-FR-ACCOUNT",
        "Bonjour, je m'appelle Jean-Luc Picard, matricule 300456789, courriel jpicard@uottawa.ca. "
        "Mon mot de passe uoZone est verrouillé et je ne peux plus me connecter à mon compte.",
    ),
    (
        "DEMO-LOUD-SINGLE",
        "THIS IS UNACCEPTABLE!! I am furious and angry! My uoZone password expired again! "
        "Student ID 300987654, email angry01@uottawa.ca. Fix it ASAP!!!",
    ),
]


def main() -> None:
    """Run live step-by-step demonstration of TriageU."""
    print("=" * 80)
    print("  TRIAGEU LIVE PROTOTYPE VERIFICATION DEMO (uOttawa IT Help Desk)")
    print("=" * 80)

    for ticket_id, raw_text in DEMO_SAMPLES:
        decision = triage_ticket(ticket_id, raw_text)
        print(f"\n[TICKET ID: {decision.ticket_id}]")
        print(f"  1. Raw Input Text       : {raw_text}")
        print(f"  2. PII-Masked Text      : {decision.masked_text}")
        print(f"  3. Local PII Vault Map  : {decision.token_map} ({decision.pii_count} entities masked)")
        print(
            f"  4. Language & Sentiment : Lang={decision.language} | "
            f"Sentiment={decision.sentiment_label} ({decision.sentiment_score:+.2f})"
        )
        print(
            f"  5. Category & Confidence: {decision.category} "
            f"(Confidence={decision.confidence * 100:.0f}%)"
        )
        print(
            f"  6. Priority Scoring     : Impact={decision.impact_level}/3 | "
            f"Urgency={decision.urgency_level}/3 -> Score={decision.priority_score}/100 ({decision.priority_tier})"
        )
        print(
            f"  7. Routed Queue         : {decision.assigned_queue} "
            f"(Human Review Flag={decision.needs_human_triage})"
        )
        print(f"  8. Suggested Draft Reply: {decision.draft_reply}")
        print("-" * 80)

    db_path = ROOT / "data" / "triageu.db"
    if db_path.exists():
        conn = init_database(str(db_path))
        analytics = run_elt_analytics_queries(conn)
        print("\n[LIVE SQLITE DATABASE ANALYTICS (data/triageu.db - 30 Synthetic Tickets)]")
        print("\n  A. Bilingual Categorization Accuracy (Target >= 85%):")
        for row in analytics["bilingual_accuracy_by_language"]:
            print(
                f"     - Language {row['language']:<5}: {row['correct_predictions']}/{row['total_tickets']} "
                f"correct ({row['accuracy_pct']}% accuracy | avg confidence {row['avg_confidence']})"
            )

        print("\n  B. Urgent Ticket 5-Minute SLA Compliance (Target <= 300s):")
        for row in analytics["urgent_sla_compliance"]:
            print(
                f"     - {row['priority_tier']:<10}: {row['ticket_count']:>2} tickets | "
                f"Avg Latency: {row['avg_routing_sec']}s | Max: {row['max_routing_sec']}s | "
                f"Within 5-min SLA: {row['within_5min_sla']}/{row['ticket_count']}"
            )
        conn.close()
    print("=" * 80)


if __name__ == "__main__":
    main()
