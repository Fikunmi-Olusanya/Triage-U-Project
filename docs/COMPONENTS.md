# TriageU — System Components Specification (`COMPONENTS.md`)

**Course:** SEG 4105 | **Lab 8 & Term Project Phase 2**

This document describes the core software and data components of **TriageU: AI-Assisted Ticket Triage for a University IT Help Desk**.

---

## 1. Component Inventory

| Component | Source File | Responsibility | Inputs | Outputs | Key Dependencies |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. FERPA PII Scrubber** | `src/triageu/pii_masker.py` | Scrubs student/staff names, 9-digit uOttawa student IDs (`300xxxxxx`), email addresses, and phone numbers before any text reaches an external LLM. | Raw ticket subject and body (`str`) | `MaskResult` (`masked_text`, reversible `token_map`, `pii_count`) | Python standard library (`re`, `dataclasses`) |
| **2. Bilingual Language & Sentiment Analyzer** | `src/triageu/language_sentiment.py` | Detects ticket language (`EN`, `FR`, `MIXED`) and calculates a bounded sentiment polarity score (`-1.0` to `+1.0`) and priority tie-breaker boost (`0` to `15`). | PII-masked ticket text (`str`) | `LanguageSentimentResult` (`language`, `fr_ratio`, `sentiment_label`, `sentiment_score`, `tie_breaker_boost`) | Python standard library (`re`, `dataclasses`) |
| **3. Triage & Priority Scoring Engine** | `src/triageu/triage_engine.py` | Classifies tickets into IT domains (`LMS`, `PASSWORD_ACCOUNT`, `WIFI_NETWORK`, `EMAIL`, `HARDWARE`, `OTHER`), computes **Impact x Urgency** priority with sentiment as a tie-breaker, assigns technician queues, and generates bilingual draft replies. | `ticket_id`, `raw_text`, `confidence_threshold` | `TriageDecision` dataclass | Components 1 and 2; Python standard library (`dataclasses`) |
| **4. Hybrid ETL / ELT SQLite Database Layer** | `src/triageu/database.py` | Persists raw unstructured ticket JSON payloads into `raw_ticket_events` (Schema-on-Read ELT) and normalized relational records into `submitters`, `tickets`, `pii_vault`, `triage_predictions`, `technician_queues`, and `draft_replies` (Schema-on-Write ETL). | Raw ticket event dictionary (`dict`) | SQLite ACID commit + Manager Dashboard analytical query results | Component 3; Python standard library (`sqlite3`, `json`, `datetime`) |
| **5. Synthetic Bilingual Benchmark Dataset** | `src/triageu/synthetic_data.py` | Provides 30 realistic uOttawa IT help desk tickets (14 `EN`, 10 `FR`, 6 `MIXED`) across all categories and urgency levels for automated testing. | N/A | `SYNTHETIC_TICKETS` (`List[Dict]`) | Python standard library (`typing`) |
| **6. Technician & Manager Web UI** | `app.py` | Flask web application exposing live ticket intake (`POST /submit`), Technician Triage Queue table, and Help Desk Manager Analytics Dashboard (`GET /`). | HTTP browser requests on port `5000` | Rendered HTML dashboard | Flask (`>=3.0.0`); Components 4 and 5 |
| **7. Static & Dynamic QA Runner** | `run_code_analysis.py` & `tests/test_triageu.py` | Executes AST static security/complexity/typing analysis and `pytest` dynamic coverage and SLA latency verification. | Source tree (`src/`, `tests/`) | `reports/code_analysis_results.json` | pytest (`>=8.0.0`); Python standard library (`ast`, `subprocess`, `sys.settrace`); Components 1–5 |

---

## 2. External Interfaces & APIs

The web app listens on `http://127.0.0.1:5000`. Its routes handle HTML forms and pages; there is no JSON REST API.

### 2.1 Input Interfaces

| Interface | Format | Details |
| :--- | :--- | :--- |
| **Ticket submission:** `POST /submit` | HTML form data | Fields: `role_type` (`STUDENT`, `FACULTY`, `STAFF`), `department`, `channel` (`WEB_FORM`, `EMAIL`), `subject`, and `body`. The server generates the ticket ID, submitter ID, and submission time. |
| **Python ingestion:** `ingest_ticket_etl_and_elt(conn, raw_event)` | Python `dict` | Requires `ticket_id` and `submitter_id`. Used by the web app, benchmark data loader, and tests. |
| **Python triage:** `triage_ticket(ticket_id, raw_text, confidence_threshold=0.70)` | Python arguments | Runs triage without writing to the database. |

`EMAIL` is a channel label in the prototype; no mailbox is connected.

### 2.2 Output Interfaces

| Interface | Format | Details |
| :--- | :--- | :--- |
| **Dashboard:** `GET /` | HTML page | Shows the technician queue, draft replies, and manager metrics. |
| **Submission response:** `POST /submit` | HTTP redirect | Redirects to `GET /`, where the new ticket appears first in the queue. |
| **Python triage result** | `TriageDecision` dataclass | Contains masked text, the local PII token map, language, sentiment, category, confidence, priority, queue, and draft reply. The token map contains original PII and must stay local. |
| **SQLite database:** `data/triageu.db` | Relational tables and raw JSON | Stores tickets, predictions, draft replies, PII mappings, and raw events. |
| **QA report:** `reports/code_analysis_results.json` | JSON file | Stores the static and dynamic analysis results from `run_code_analysis.py`. |

**External services:** The prototype uses local rules and does not call an external LLM or email service. The external LLM shown in [ARCHITECTURE.md](ARCHITECTURE.md) is a planned integration point that would receive only masked text. Draft replies are displayed but not sent.
