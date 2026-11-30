# TriageU — System Architecture (`ARCHITECTURE.md`)

**Course:** SEG 4105 | **Lab 8 & Term Project Phase 2**

## 1. Architectural Overview
**TriageU** employs a layered, privacy-first pipeline architecture that separates **unstructured event ingestion (Schema-on-Read ELT)**, **local FERPA PII token isolation**, **bilingual (EN/FR) AI classification and impact-first priority scoring**, and **human-in-the-loop technician review (Schema-on-Write ETL)**.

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
        PII -->|Reversible Token Map| VAULT[("D2: Encrypted PII Vault<br/>(Local SQLite Only)")]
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

## 3. Key Architectural Decisions
1. **Zero-PII External Boundary (Risk R1 Mitigation):** Personal identifiers (`[EMAIL_1]`, `[STUDENT_ID_2]`, `[PHONE_3]`, `[PERSON_NAME_4]`) are stripped in `pii_masker.py` and stored exclusively in the local `pii_vault` table before any prompt is constructed.
2. **Impact-First Escalation with Bounded Sentiment Tie-Breaker (Risk R9 Mitigation):** Base priority ($0\text{–}90$ points) is determined strictly by $\text{Impact } (1..3) \times 15 + \text{Urgency } (1..3) \times 15$, while sentiment polarity ($-1.0\text{ to }+1.0$) contributes at most $+10$ tie-breaker points. Multi-user classroom or Brightspace exam outages always receive `P1_URGENT` routing ahead of loud single-user complaints.
3. **Dual Schema-on-Read (ELT) and Schema-on-Write (ETL) Persistence:** Raw intake payloads are written immediately to `raw_ticket_events` for schema-tolerant JSON analytics, while validated triage entities populate relational tables with strict foreign-key constraints.
