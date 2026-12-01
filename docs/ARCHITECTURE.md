# TriageU — System Architecture (`ARCHITECTURE.md`)

**Course:** SEG 4105 | **Lab 8 & Term Project Phase 2**

## 1. Architectural Style
**Pattern:** Layered, privacy-first pipeline.

**TriageU** employs a layered, privacy-first pipeline architecture that separates **unstructured event ingestion (Schema-on-Read ELT)**, **local FERPA PII token isolation**, **bilingual (EN/FR) AI classification and impact-first priority scoring**, and **human-in-the-loop technician review (Schema-on-Write ETL)**.

**Rationale:**
- **Privacy:** Masking runs before language analysis, classification, and scoring, so these stages receive masked text.
- **Maintainability:** Masking, language analysis, triage, storage, and the web UI are in separate modules that can be tested or replaced individually.
- **Traceability:** Raw events and structured results are both stored, so a triage result can be compared with its original input.
- **Simplicity:** One Flask process and a local SQLite database are enough for the prototype and do not require separate services.

---

## 2. Architecture & Data Flow Diagram (Mermaid)

```mermaid
flowchart TD
    subgraph Intake["1. Bilingual Ticket Intake"]
        U["uOttawa Student / Faculty / Staff"] -->|Email or Web Form JSON| IN["1.0 Intake & Parse Ticket"]
    end

    subgraph StorageELT["2. Schema-on-Read (ELT)"]
        IN -->|Immediate Raw JSON Load| RAW[("D1a: raw_ticket_events<br/>(SQLite JSON1 Staging)")]
    end

    subgraph Privacy["3. FERPA Privacy Boundary"]
        IN -->|Unmasked Text| PII["2.0 PII Scrubber<br/>(pii_masker.py)"]
        PII -->|Reversible Token Map| VAULT[("D2: PII Vault<br/>(Local SQLite Only)")]
    end

    subgraph AIEngine["4. Bilingual AI Triage Engine"]
        PII -->|Zero-PII Masked Text| LANG["3.0 Language & Sentiment<br/>(EN / FR / MIXED + Tie-Breaker)"]
        LANG --> LLM["4.0 Domain Categorization &<br/>Impact x Urgency Scoring"]
        LLM <-->|Zero-PII Prompt / Response| EXT["External LLM API / Local Model"]
        LLM --> ROUTE["5.0 Queue Router &<br/>Bilingual Draft Reply Generator"]
    end

    subgraph StorageETL["5. Schema-on-Write (ETL) & Human Review"]
        ROUTE -->|ACID Relational Load| DB[("D1b/D4: tickets, triage_predictions,<br/>draft_replies, technician_queues")]
        DB --> TECH["6.0 IT Technician Queue UI<br/>(Human-in-the-Loop Approval)"]
        DB --> MGR["7.0 Help Desk Manager Dashboard<br/>(5-Min SLA & >=85% EN/FR Accuracy)"]
        RAW -->|"json_extract() Queries"| MGR
    end
```

---

## 3. Data Flow & Execution Lifecycle

The diagram above shows the target architecture. The steps below describe how the current prototype handles a ticket submitted through the web form.

### 3.1 Ingestion
1. The user submits the form to `POST /submit`. Flask builds a `raw_event` dictionary with generated IDs and a submission time.
2. `ingest_ticket_etl_and_elt()` inserts the original event as JSON into the local `raw_ticket_events` table. This copy is **not masked**, so the database must be protected as sensitive data.
3. The subject and body are combined and passed to `triage_ticket()`.

### 3.2 Processing
1. `mask_ticket_pii()` replaces detected personal identifiers with tokens and returns a local token map.
2. `analyze_language_and_sentiment()` detects the language (`EN`, `FR`, or `MIXED`) and sentiment in the masked text.
3. `classify_category()` assigns an IT category and confidence score using local rules.
4. `score_priority()` combines impact, urgency, and a sentiment boost of up to 10 points, then assigns a tier from `P1_URGENT` to `P4_LOW`.
5. Tickets with confidence below `0.70` or category `OTHER` go to `Q_HUMAN_TRIAGE_REVIEW`. Other tickets go to the queue for their category.
6. A template provides the draft reply in English or French. `MIXED` tickets get both.

### 3.3 Persistence & Response
1. The submitter, masked ticket, PII token mappings, prediction, and draft reply are written to their relational tables. These writes and the raw event insert are committed together at the end.
2. Flask redirects the browser to `GET /`.
3. The dashboard reads the saved data and displays the updated queue, draft replies, and metrics.

**Prototype limits:** There is no external LLM call or mailbox connection. Draft replies can be viewed, but the UI has no approve or send action. The web route saves a fixed sample routing time (`18.4` seconds), so the dashboard's SLA values do not measure live performance.

---

## 4. Key Architectural Decisions
1. **Zero-PII External Boundary (Risk R1 Mitigation):** Detected personal identifiers are replaced with tokens (`[EMAIL_1]`, `[STUDENT_ID_2]`, `[PHONE_3]`, `[PERSON_NAME_4]`) in `pii_masker.py` before any prompt is constructed. The original values stay in the local SQLite database: `pii_vault` stores the token mappings, and `raw_ticket_events` stores the unmasked ticket. The prototype does not encrypt either table, so access to the database file must be restricted.
2. **Impact-First Escalation with Bounded Sentiment Tie-Breaker (Risk R9 Mitigation):** Base priority ($0\text{–}90$ points) is determined strictly by $\text{Impact } (1..3) \times 15 + \text{Urgency } (1..3) \times 15$, while sentiment polarity ($-1.0\text{ to }+1.0$) contributes at most $+10$ tie-breaker points. Multi-user classroom or Brightspace exam outages always receive `P1_URGENT` routing ahead of loud single-user complaints.
3. **Dual Schema-on-Read (ELT) and Schema-on-Write (ETL) Persistence:** Raw intake payloads are written immediately to `raw_ticket_events` for schema-tolerant JSON analytics, while validated triage entities populate relational tables with strict foreign-key constraints.
