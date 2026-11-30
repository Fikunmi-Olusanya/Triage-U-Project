# TriageU — System Components Specification (`COMPONENTS.md`)

**Course:** SEG 4105 | **Lab 8 & Term Project Phase 2**

This document describes the core software and data components of **TriageU: AI-Assisted Ticket Triage for a University IT Help Desk**.

---

## 1. Component Inventory

| Component | Source File | Responsibility | Inputs | Outputs |
| :--- | :--- | :--- | :--- | :--- |
| **1. FERPA PII Scrubber** | `src/triageu/pii_masker.py` | Scrubs student/staff names, 9-digit uOttawa student IDs (`300xxxxxx`), email addresses, and phone numbers before any text reaches an external LLM. | Raw ticket subject and body (`str`) | `MaskResult` (`masked_text`, reversible `token_map`, `pii_count`) |
| **2. Bilingual Language & Sentiment Analyzer** | `src/triageu/language_sentiment.py` | Detects ticket language (`EN`, `FR`, `MIXED`) and calculates a bounded sentiment polarity score (`-1.0` to `+1.0`) and priority tie-breaker boost (`0` to `15`). | PII-masked ticket text (`str`) | `LanguageSentimentResult` (`language`, `fr_ratio`, `sentiment_label`, `sentiment_score`, `tie_breaker_boost`) |
| **3. Triage & Priority Scoring Engine** | `src/triageu/triage_engine.py` | Classifies tickets into IT domains (`LMS`, `PASSWORD_ACCOUNT`, `WIFI_NETWORK`, `EMAIL`, `HARDWARE`, `OTHER`), computes **Impact x Urgency** priority with sentiment as a tie-breaker, assigns technician queues, and generates bilingual draft replies. | `ticket_id`, `raw_text`, `confidence_threshold` | `TriageDecision` dataclass |
| **4. Hybrid ETL / ELT SQLite Database Layer** | `src/triageu/database.py` | Persists raw unstructured ticket JSON payloads into `raw_ticket_events` (Schema-on-Read ELT) and normalized relational records into `submitters`, `tickets`, `pii_vault`, `triage_predictions`, `technician_queues`, and `draft_replies` (Schema-on-Write ETL). | Raw ticket event dictionary (`dict`) | SQLite ACID commit + Manager Dashboard analytical query results |
| **5. Synthetic Bilingual Benchmark Dataset** | `src/triageu/synthetic_data.py` | Provides 30 realistic uOttawa IT help desk tickets (14 `EN`, 10 `FR`, 6 `MIXED`) across all categories and urgency levels for automated testing. | N/A | `SYNTHETIC_TICKETS` (`List[Dict]`) |
| **6. Technician & Manager Web UI** | `app.py` | Flask web application exposing live ticket intake (`POST /submit`), Technician Triage Queue table, and Help Desk Manager Analytics Dashboard (`GET /`). | HTTP browser requests on port `5000` | Rendered HTML dashboard |
| **7. Static & Dynamic QA Runner** | `run_code_analysis.py` & `tests/test_triageu.py` | Executes AST static security/complexity/typing analysis and `pytest` dynamic coverage and SLA latency verification. | Source tree (`src/`, `tests/`) | `reports/code_analysis_results.json` |
