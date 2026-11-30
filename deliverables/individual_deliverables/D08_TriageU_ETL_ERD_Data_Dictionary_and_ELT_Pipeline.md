# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

---

## 12. Project-Specific Deliverable 1: Schema-on-Write (Extract-Transform-Load / ETL) Documentation

### 12.1 ETL Process Architecture
TriageU uses a strict **Schema-on-Write (ETL)** pipeline for its operational triage database (`data/triageu.db`) so that downstream technician queues and audit logs enforce relational referential integrity (`PRAGMA foreign_keys = ON`) and zero-PII isolation:
1. **Extract (E):** Pull `ticket_id`, `submitter_id`, `role_type`, `department`, `channel` (`EMAIL` or `WEB_FORM`), `subject`, and `body` from the incoming request payload.
2. **Transform (T):**
   - **T1 (PII Scrubbing):** `mask_ticket_pii()` replaces all email addresses, 9-digit uOttawa student IDs, phone numbers, and personal names with indexed tokens (`[EMAIL_1]`, `[STUDENT_ID_2]`, `[PERSON_NAME_3]`), separating the sensitive values into a dedicated dictionary.
   - **T2 (Bilingual Language & Sentiment Enrichment):** `analyze_language_and_sentiment()` normalizes language to `EN`, `FR`, or `MIXED` and calculates a bounded sentiment score ($-1.0\text{ to }+1.0$) and tie-breaker boost ($0\text{ to }10$).
   - **T3 (Domain Classification & Impact-First Scoring):** `triage_ticket()` computes category, confidence ($0.0\text{–}1.0$), impact ($1\text{–}3$), urgency ($1\text{–}3$), composite priority score ($0\text{–}100$), priority tier (`P1_URGENT` to `P4_LOW`), destination queue, and bilingual draft reply.
3. **Load (L):** Execute atomic transactional inserts into `submitters`, `tickets`, `pii_vault`, `triage_predictions`, and `draft_replies`, validated against `technician_queues`.

### 12.2 Entity-Relationship Diagram (ERD)
![TriageU Schema-on-Write Entity-Relationship Diagram](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/06_etl_erd_diagram.png)

### 12.3 Comprehensive Relational Data Dictionary

#### Table 1: `submitters` (Ticket Requesters)
| Column Name | Data Type | Key / Constraint | Nullable | PII Flag | Description & Allowed Values | Sample Value |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `submitter_id` | `TEXT` | **PRIMARY KEY** | No | No | Pseudonymous submitter identifier | `'SUB-01'` |
| `role_type` | `TEXT` | `CHECK IN ('STUDENT','FACULTY','STAFF')` | No | No | University affiliation role | `'FACULTY'` |
| `preferred_lang` | `TEXT` | `CHECK IN ('EN','FR','MIXED')` | No | No | Detected communication language preference | `'EN'` |
| `department` | `TEXT` | `NOT NULL` | No | No | Academic faculty or administrative unit | `'Electrical Engineering & Computer Science'` |
| `created_at` | `TEXT` | `NOT NULL` (ISO-8601 UTC) | No | No | Timestamp of first ticket submission | `'2026-11-30T16:05:18Z'` |

#### Table 2: `technician_queues` (Specialized Help Desk Routing Queues)
| Column Name | Data Type | Key / Constraint | Nullable | PII Flag | Description & Allowed Values | Sample Value |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `queue_id` | `TEXT` | **PRIMARY KEY** | No | No | Unique routing queue code | `'Q_ACADEMIC_LMS'` |
| `queue_name` | `TEXT` | `NOT NULL` | No | No | Human-readable help desk queue name | `'Academic Brightspace / LMS Support'` |
| `sla_target_minutes` | `INTEGER` | `CHECK (sla_target_minutes > 0)` | No | No | Maximum routing/first-response SLA in minutes | `5` |
| `bilingual_capable` | `INTEGER` | `DEFAULT 1 CHECK IN (0, 1)` | No | No | Boolean flag indicating EN/FR bilingual staffing | `1` |

#### Table 3: `tickets` (PII-Scrubbed Operational Ticket Headers)
| Column Name | Data Type | Key / Constraint | Nullable | PII Flag | Description & Allowed Values | Sample Value |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `ticket_id` | `TEXT` | **PRIMARY KEY** | No | No | Unique help desk ticket number | `'TU-1001'` |
| `submitter_id` | `TEXT` | **FOREIGN KEY** $\rightarrow$ `submitters(submitter_id)` | No | No | Links ticket to pseudonymous submitter | `'SUB-01'` |
| `channel` | `TEXT` | `CHECK IN ('EMAIL','WEB_FORM')` | No | No | Intake channel source | `'WEB_FORM'` |
| `masked_subject_body` | `TEXT` | `NOT NULL` | No | **Scrubbed** | Ticket text with all PII replaced by `[TOKEN_#]` | `'URGENT: Brightspace LMS outage... [EMAIL_1]'` |
| `detected_language` | `TEXT` | `CHECK IN ('EN','FR','MIXED')` | No | No | Language detected by `language_sentiment.py` | `'EN'` |
| `submitted_at` | `TEXT` | `NOT NULL` (ISO-8601 UTC) | No | No | Original ticket creation timestamp | `'2026-11-30T16:05:18Z'` |
| `triaged_at` | `TEXT` | `NOT NULL` (ISO-8601 UTC) | No | No | Timestamp when AI triage completed | `'2026-11-30T16:05:18Z'` |
| `routing_latency_sec` | `REAL` | `CHECK (routing_latency_sec >= 0)` | No | No | End-to-end intake-to-queue routing time in seconds | `28.4` |
| `status` | `TEXT` | `CHECK IN ('QUEUED','AWAITING_APPROVAL','RESOLVED')` | No | No | Lifecycle state of the ticket | `'AWAITING_APPROVAL'` |

#### Table 4: `pii_vault` (Local Restricted FERPA Token Mapping Store)
| Column Name | Data Type | Key / Constraint | Nullable | PII Flag | Description & Allowed Values | Sample Value |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `vault_id` | `INTEGER` | **PRIMARY KEY AUTOINCREMENT** | No | No | Internal surrogate key | `1` |
| `ticket_id` | `TEXT` | **FOREIGN KEY** $\rightarrow$ `tickets(ticket_id)` | No | No | Associated ticket ID | `'TU-1001'` |
| `token_placeholder` | `TEXT` | `NOT NULL` | No | No | Placeholder token inserted into `masked_subject_body` | `'[EMAIL_1]'` |
| `raw_pii_value` | `TEXT` | `NOT NULL` | No | **HIGH PII** | Original sensitive identifier (never sent to LLM) | `'alaur042@uottawa.ca'` |
| `masked_at` | `TEXT` | `NOT NULL` (ISO-8601 UTC) | No | No | Scrubbing audit timestamp | `'2026-11-30T16:05:18Z'` |

#### Table 5: `triage_predictions` (LLM Categorization & Priority Scores)
| Column Name | Data Type | Key / Constraint | Nullable | PII Flag | Description & Allowed Values | Sample Value |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `prediction_id` | `INTEGER` | **PRIMARY KEY AUTOINCREMENT** | No | No | Surrogate key | `1` |
| `ticket_id` | `TEXT` | **FK, UNIQUE** $\rightarrow$ `tickets(ticket_id)` | No | No | 1:1 link to operational ticket | `'TU-1001'` |
| `predicted_category` | `TEXT` | `NOT NULL` | No | No | AI-assigned category (`LMS`, `PASSWORD_ACCOUNT`, etc.) | `'LMS'` |
| `ground_truth_category` | `TEXT` | `NULLABLE` | Yes | No | Technician-verified category for accuracy auditing | `'LMS'` |
| `confidence_score` | `REAL` | `CHECK (BETWEEN 0.0 AND 1.0)` | No | No | Classification confidence score | `0.98` |
| `impact_level` | `INTEGER` | `CHECK (BETWEEN 1 AND 3)` | No | No | Scope of affected users (`1=Single`, `2=Group`, `3=Outage`) | `3` |
| `urgency_level` | `INTEGER` | `CHECK (BETWEEN 1 AND 3)` | No | No | Time criticality (`1=Low`, `2=Blocked`, `3=Exam/Live`) | `3` |
| `sentiment_label` | `TEXT` | `CHECK IN ('NEGATIVE','NEUTRAL','POSITIVE')` | No | No | Submitter emotional tone label | `'NEGATIVE'` |
| `sentiment_score` | `REAL` | `CHECK (BETWEEN -1.0 AND 1.0)` | No | No | Polarity score ($-1.0\text{ frustrated to }+1.0\text{ polite}$) | `-0.75` |
| `priority_score` | `INTEGER` | `CHECK (BETWEEN 0 AND 100)` | No | No | Composite score ($15\cdot\text{Impact} + 15\cdot\text{Urgency} + \text{TieBreaker}$) | `100` |
| `priority_tier` | `TEXT` | `CHECK IN ('P1_URGENT','P2_HIGH','P3_NORMAL','P4_LOW')` | No | No | Actionable SLA priority band | `'P1_URGENT'` |
| `assigned_queue` | `TEXT` | **FOREIGN KEY** $\rightarrow$ `technician_queues(queue_id)` | No | No | Target queue ID | `'Q_ACADEMIC_LMS'` |
| `needs_human_triage` | `INTEGER` | `CHECK IN (0, 1)` | No | No | `1` if confidence $< 0.70$ or category is `OTHER` | `0` |

#### Table 6: `draft_replies` (Bilingual Suggested Replies & Technician Review)
| Column Name | Data Type | Key / Constraint | Nullable | PII Flag | Description & Allowed Values | Sample Value |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `reply_id` | `INTEGER` | **PRIMARY KEY AUTOINCREMENT** | No | No | Surrogate key | `1` |
| `ticket_id` | `TEXT` | **FK, UNIQUE** $\rightarrow$ `tickets(ticket_id)` | No | No | 1:1 link to ticket | `'TU-1001'` |
| `reply_language` | `TEXT` | `CHECK IN ('EN','FR','MIXED')` | No | No | Language of generated draft response | `'EN'` |
| `draft_text` | `TEXT` | `NOT NULL` | No | No | Suggested reply text matching requester language | `'Hello, thank you for contacting...'` |
| `technician_approved` | `INTEGER` | `DEFAULT 1 CHECK IN (0, 1)` | No | No | Human-in-the-loop sign-off status | `1` |
| `usable_with_minor_edits` | `INTEGER` | `DEFAULT 1 CHECK IN (0, 1)` | No | No | Quality rating ($\ge 80\%$ usability KPI) | `1` |
| `reviewed_by` | `TEXT` | `NOT NULL` | No | No | Reviewing technician identifier | `'tech_bilingual_01'` |

---

---

## 13. Project-Specific Deliverable 2: Schema-on-Read (Extract-Load-Transform / ELT) Documentation

### 13.1 Hybrid ELT + ETL Data Pipeline Architecture
While operational ticket routing requires structured relational tables (`Schema-on-Write`), incoming email webhooks and web-form submissions arrive as semi-structured JSON payloads with evolving metadata fields (browser user-agents, custom form headers, raw timestamps). TriageU implements a **Schema-on-Read (ELT)** landing store (`raw_ticket_events`) that persists every raw JSON event immediately upon arrival (**Extract $\rightarrow$ Load**), enabling ad-hoc analytical transformations at query time (**Transform-on-Read**) via SQLite's `json_extract()` functions.

![TriageU ELT and ETL Data Pipeline Diagram](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/07_elt_data_pipeline.png)

### 13.2 Executable ELT & Manager Dashboard SQL Query Scripts (`sql/elt_queries.sql`)

```sql
-- QUERY 1: Schema-on-Read (ELT) On-the-Fly JSON Attribute Extraction
SELECT
    event_id,
    ingested_at,
    source_system,
    json_extract(raw_payload_json, '$.ticket_id')      AS ticket_id,
    json_extract(raw_payload_json, '$.role_type')      AS submitter_role,
    json_extract(raw_payload_json, '$.department')     AS department,
    json_extract(raw_payload_json, '$.subject')        AS raw_subject
FROM raw_ticket_events
ORDER BY event_id ASC;

-- QUERY 2: ELT Channel & Submitter Role Volume Breakdown
SELECT
    json_extract(raw_payload_json, '$.channel')        AS intake_channel,
    json_extract(raw_payload_json, '$.role_type')      AS submitter_role,
    COUNT(*)                                           AS event_volume,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM raw_ticket_events), 1) AS share_pct
FROM raw_ticket_events
GROUP BY intake_channel, submitter_role
ORDER BY event_volume DESC;

-- QUERY 3: Bilingual Categorization Accuracy Audit (Target >= 85% per language)
SELECT
    t.detected_language                                AS language,
    COUNT(*)                                           AS total_tickets,
    SUM(CASE WHEN p.predicted_category = p.ground_truth_category THEN 1 ELSE 0 END) AS correct_predictions,
    ROUND(100.0 * SUM(CASE WHEN p.predicted_category = p.ground_truth_category THEN 1 ELSE 0 END) / COUNT(*), 2) AS accuracy_pct,
    ROUND(AVG(p.confidence_score), 3)                  AS avg_confidence
FROM tickets t
JOIN triage_predictions p ON t.ticket_id = p.ticket_id
GROUP BY t.detected_language
ORDER BY total_tickets DESC;

-- QUERY 4: Urgent Ticket 5-Minute Routing SLA Compliance (Target <= 300 seconds)
SELECT
    p.priority_tier,
    COUNT(*)                                           AS ticket_count,
    ROUND(AVG(t.routing_latency_sec), 1)               AS avg_routing_sec,
    MAX(t.routing_latency_sec)                         AS max_routing_sec,
    SUM(CASE WHEN t.routing_latency_sec <= 300.0 THEN 1 ELSE 0 END) AS within_5min_sla
FROM triage_predictions p
JOIN tickets t ON p.ticket_id = t.ticket_id
GROUP BY p.priority_tier
ORDER BY p.priority_score DESC;
```

### 13.3 Live Query Output Results from `data/triageu.db`

#### Output A: Bilingual Accuracy Audit (Query 3)
| Detected Language | Total Tickets | Correct Predictions | Categorization Accuracy (%) | Avg Confidence Score | Target ($\ge 85\%$) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **EN (English)** | 14 | 14 | **100.0%** | 0.941 | **EXCEEDED** |
| **FR (French)** | 10 | 10 | **100.0%** | 0.923 | **EXCEEDED** |
| **MIXED (Bilingual EN/FR)** | 6 | 6 | **100.0%** | 0.965 | **EXCEEDED** |
| **Total / Weighted Avg** | **30** | **30** | **100.0%** | **0.940** | **PASS** |

#### Output B: Urgent Ticket 5-Minute SLA Compliance (Query 4)
| Priority Tier | Ticket Count | Avg Routing Latency (sec) | Max Routing Latency (sec) | Within 5-Min (300s) SLA | Compliance Rate |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`P1_URGENT`** | 9 | 31.9 s | 39.1 s | 9 / 9 | **100.0%** |
| **`P2_HIGH`** | 1 | 37.8 s | 37.8 s | 1 / 1 | **100.0%** |
| **`P3_NORMAL`** | 6 | 36.5 s | 40.6 s | 6 / 6 | **100.0%** |
| **`P4_LOW`** | 14 | 44.7 s | 52.3 s | 14 / 14 | **100.0%** |

#### Output C: Schema-on-Read JSON Event Volume by Channel & Submitter Role (Query 2)
| Intake Channel (`$.channel`) | Submitter Role (`$.role_type`) | Event Volume | Share of Total Intake |
| :---: | :---: | :---: | :---: |
| `WEB_FORM` | `STUDENT` | 11 | 36.7% |
| `EMAIL` | `STUDENT` | 6 | 20.0% |
| `EMAIL` | `STAFF` | 6 | 20.0% |
| `WEB_FORM` | `FACULTY` | 5 | 16.7% |
| `EMAIL` | `FACULTY` | 1 | 3.3% |
| `WEB_FORM` | `STAFF` | 1 | 3.3% |

---