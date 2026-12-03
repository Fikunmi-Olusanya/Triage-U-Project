# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

---

## 1. Defining Project Scope Statement

### 1.1 Project Background & Purpose
IT technicians at the University of Ottawa (uOttawa) help desk currently process roughly **400 incoming support tickets per week** manually across English, French, and mixed-language submissions. Reading, classifying, prioritizing, routing, and drafting repetitive responses consumes **~3 minutes per ticket (~20 hours/week)** and allows mission-critical incidents (such as a Brightspace LMS outage during an exam) to wait behind routine single-user inquiries.

**TriageU** is a cloud-hosted (SaaS-style), human-in-the-loop AI triage service that sits between ticket intake (help desk email and web form) and technician queues. It enforces **FERPA-style personal data masking** before any text leaves the university boundary, detects language (`EN`, `FR`, `MIXED`), classifies the IT domain, scores priority using **Impact $\times$ Urgency** with **Sentiment strictly as a tie-breaker**, routes tickets to specialized queues, and drafts a bilingual response for technician review and approval.

> [!NOTE]
> **Prototype vs. Production Target Implementation:** While the target production architecture integrates an external or self-hosted Large Language Model (LLM) API for categorization and reply drafting, **the Phase 2 student prototype implements a deterministic rule-based triage engine** (keyword domain classification, lexical bilingual/sentiment scoring, Impact $\times$ Urgency matrix, and approved EN/FR reply templates) in place of the planned LLM. This ensures 100% reproducible, zero-cost offline testing (`$0` out-of-pocket) while preserving the exact same system interfaces, data schemas, and privacy boundary (see `docs/ARCHITECTURE.md`, `docs/COMPONENTS.md`, and Section 11.2 Limitations).

### 1.2 Measurable Project Objectives (Success Criteria)
1. **Manual Triage Time Reduction:** Reduce manual triage effort by **70%**, from **20 hours/week to 6 hours/week** (saving **14 hours/week** or **728 hours/year** across 400 weekly tickets).
2. **Bilingual Categorization Accuracy:** Achieve **$\ge$85% categorization accuracy** on a labeled test dataset, measured independently for **English (`EN`)**, **French (`FR`)**, and **Mixed (`MIXED`)** tickets across core domains (`LMS`, `PASSWORD_ACCOUNT`, `WIFI_NETWORK`, `EMAIL`, `HARDWARE`, `OTHER`).
3. **Urgent Ticket Escalation SLA:** Flag and route `P1_URGENT` high-impact tickets within **5 minutes ($\le$300 seconds)** of intake.
4. **Draft Reply Usability:** Ensure **$\ge$80% of technicians** rate AI-generated draft replies as usable with only minor edits.
5. **Zero Unmasked PII Exposure:** Mask **100% of regulated identifiers** (student/staff names, 9-digit uOttawa student IDs, email addresses, phone numbers) prior to external LLM inference.

### 1.3 In-Scope Deliverables & Work Breakdown Structure (WBS)
| WBS Code | Deliverable Package | Description & Acceptance Standard | Primary Owner |
| :--- | :--- | :--- | :--- |
| **1.0** | **Project Management & Governance** | Scope Statement, Project Charter, RACI Matrix, Network Diagram, Communication Plan, Budget & Risk Portfolio, Lessons Learned. | Fikunmi Olusanya (PM) |
| **2.0** | **Intake & Data Engineering (ETL/ELT)** | Email/Web Form JSON intake, SQLite Schema-on-Write (`tickets`, `submitters`, `pii_vault`, `triage_predictions`, `draft_replies`, `technician_queues`) & Schema-on-Read (`raw_ticket_events`). | Tyler Desmarais (TL) |
| **3.0** | **Privacy & Bilingual Triage Core** | Regex/token PII scrubber (`pii_masker.py`), EN/FR/Mixed detector & sentiment tie-breaker (`language_sentiment.py`), rule-based prototype categorization & priority engine in place of the planned LLM (`triage_engine.py`). | Jean-Marc N'Guessan (DL) |
| **4.0** | **Queue Routing & Manager Dashboard** | Automatic routing to 6 specialized queues (`Q_ACADEMIC_LMS`, `Q_IDENTITY_ACCESS`, `Q_NETWORK_INFRA`, `Q_MESSAGING_COLLAB`, `Q_DESKTOP_FIELD_OPS`, `Q_HUMAN_TRIAGE_REVIEW`) + KPI analytics. | Tyler Desmarais (TL) |
| **5.0** | **Quality Assurance & Code Analysis** | Synthetic bilingual dataset (30 labeled tickets), Static Code Analysis (`pylint`, `flake8`, `bandit`, `radon`), Dynamic Code Analysis (`pytest` + `pytest-cov` statement/branch coverage + latency profiling), User Guide & Final Report. | Joshua Fong Suk Koon (QL) |

### 1.4 Out of Scope
- Fully autonomous outbound email replies without human technician review and approval.
- Live voice, telephony, or synchronous live-chat support channels.
- Automated remediation of underlying IT infrastructure (e.g., executing Active Directory password resets directly).
- Native iOS or Android mobile applications.
- Third-party enterprise integrations beyond the help desk ticketing database and email intake.

---

## 2. Identifying Development Methodology

### 2.1 Selected Methodology: Iterative Agile-Scrum Hybrid (6 Two-Week Sprints)
TriageU adopts an **Iterative Agile-Scrum Hybrid methodology** structured across **6 two-week sprints (12 weeks / 60 working days)**, combining:
1. **Milestone-Driven Upfront Architecture (Weeks 1–4 / Sprints 1–2):** Establishing the system boundary, FERPA privacy masking rules, relational ERD, and ELT staging schema early so data contracts remain stable.
2. **Iterative Vertical Sprints for AI & Prompt Engineering (Weeks 5–8 / Sprints 3–4):** AI categorization and bilingual prompt tuning require empirical iteration against test data. Building the vertical core flow (`Intake` $\rightarrow$ `PII Masking` $\rightarrow$ `Categorization` $\rightarrow$ `Routing`) in Sprint 3 allows continuous accuracy benchmarking in Sprint 4.
3. **Continuous Verification & Human-in-the-Loop Feedback (Weeks 9–12 / Sprints 5–6):** Dedicated sprints for automated static/dynamic code testing, pilot technician usability scoring, and final documentation.

### 2.2 Methodology Comparison & Justification
| Evaluation Criterion | Waterfall | Pure Kanban | **Iterative Agile-Scrum Hybrid (Selected)** |
| :--- | :--- | :--- | :--- |
| **Fit for Fixed 12-Week Semester** | High schedule rigidity; late integration testing risks missing deadline (`R6`). | Lacks fixed timeboxed milestones required for academic deliverables. | **Optimal:** 2-week sprints align with weekly checkpoints (Weeks 4, 6, 8, 10, 12). |
| **Handling AI/LLM Prompt Uncertainty (`R3`, `R14`)** | Poor; assumes prompts work on the first design pass. | Good flow, but lacks structured accuracy gate checkpoints. | **Optimal:** Week 6 accuracy checkpoint enforces early prompt & rule refinement. |
| **FERPA Privacy Compliance (`R1`)** | Strong upfront design. | Risk of ad-hoc data handling if not gated. | **Optimal:** Architectural privacy gate in Sprint 2 before any LLM calls in Sprint 3. |
| **Scope Creep Protection (`R11`)** | Formal change control, heavy overhead. | Continuous intake can allow unapproved tasks. | **Optimal:** Locked sprint backlogs + PM backlog triage keep extra features out. |

### 2.3 Sprint Cadence & Ceremonies
- **Sprint Planning (Bi-weekly Mondays, 45 min):** PM and leads lock tasks from the RACI Matrix for the upcoming 10 working days.
- **Weekly Risk & Progress Standup (Every Wednesday, 30 min):** Review critical path progress, API quota consumption (`R2`), and top risks.
- **Sprint Review & Quality Gate (Bi-weekly Fridays, 45 min):** QL verifies test coverage, bilingual accuracy metrics, and documentation consistency.

---

## 3. Drafting a Project Charter

### 3.1 Document Control & Executive Authorization
| Field | Details |
| :--- | :--- |
| **Project Title** | TriageU: AI-Assisted Ticket Triage for a University IT Help Desk |
| **Project Sponsor** | University IT Director & Help Desk Manager (uOttawa IT Services) |
| **Project Manager** | Fikunmi Olusanya (Authority to manage schedule, assign RACI tasks, and control contingency reserves) |
| **Project Duration** | 12 Weeks (60 Working Days: Weeks 1–12, Fall Term 2026) |
| **Production Cost Baseline** | **\$14,300 CAD** (\$13,000 Direct Cost + \$1,300 Contingency Reserve) + **\$1,430 Management Reserve** (**\$15,730 Total Budget**) |
| **Student Prototype Budget** | **\$0.00 Out-of-Pocket** (100% Free & Open-Source Software Stack; 480 hours in-kind team labor) |

### 3.2 Business Case & Financial Justification
Manual ticket sorting costs the help desk **20 hours/week** of skilled technician labor. By automating intake classification, impact-first prioritization, queue assignment, and bilingual draft generation while keeping technicians in control of final approval:
- **Weekly Labor Saved:** $20\text{ hrs} - 6\text{ hrs} = 14\text{ hours/week}$ (**70% reduction**)
- **Annual Labor Saved (52 weeks):** $14\text{ hrs/week} \times 52\text{ weeks} = 728\text{ hours/year}$
- **Gross Annual Financial Value (\$25/hr technician rate):** $728 \times \$25 = \mathbf{\$18,200/\text{year}}$
- **Ongoing Annual Operating Cost (API + Cloud Hosting):** $\mathbf{\$800/\text{year}}$
- **Net Annual Benefit:** $\$18,200 - \$800 = \mathbf{\$17,400/\text{year}}$
- **Payback Period on \$14,300 Production Baseline:** $\frac{\$14,300}{\$17,400/\text{yr}} \times 12 \approx \mathbf{9.86\text{ months (\~10 months)}}$
- **3-Year Net Present Value (NPV at 5% discount rate):** $\mathbf{+\$33,084 CAD}$ (ROI of **266%** over 3 years)

### 3.3 High-Level System Requirements
*Note: For Phase 2 academic verification, requirements FR-03 through FR-06 are implemented in the working prototype using a deterministic rule-based engine in place of the planned production LLM API, matching the interfaces documented in `docs/COMPONENTS.md` and `docs/ARCHITECTURE.md`.*

1. **FR-01 (Bilingual Intake):** Accept tickets via email and web form in English, French, or mixed EN/FR text.
2. **FR-02 (PII Masking Vault):** Strip names, 9-digit student IDs, email addresses, and phone numbers into a local SQLite `pii_vault` before any LLM inference call.
3. **FR-03 (Domain Categorization):** Classify tickets into `LMS`, `PASSWORD_ACCOUNT`, `WIFI_NETWORK`, `EMAIL`, `HARDWARE`, or `OTHER` with a calibrated confidence score ($0.0\text{–}1.0$).
4. **FR-04 (Impact-First Priority & Sentiment Tie-Breaker):** Compute Impact ($1\text{–}3$) and Urgency ($1\text{–}3$) as the primary priority drivers, using Sentiment ($-1.0\text{ to }+1.0$) strictly as a tie-breaker ($\le 10$ points) so loud single-user complaints never outrank multi-user outages.
5. **FR-05 (Intelligent Routing & Human Escalation):** Route tickets with confidence $\ge 0.70$ to specialized queues; route low-confidence ($< 0.70$) or `OTHER` tickets to `Q_HUMAN_TRIAGE_REVIEW`.
6. **FR-06 (Human-Approved Bilingual Drafts):** Present an approved template draft in the requester's language (`EN`, `FR`, or bilingual `MIXED`) for technician review and editing.
7. **FR-07 (Manager Analytics Dashboard):** Report ticket volume, 5-minute urgent SLA compliance, and per-language categorization accuracy.

#### 3.3.1 Requirements Engineering Attributes (Non-Functional & Quality Attributes)
Every functional requirement (`FR-01`–`FR-07`) is governed by measurable requirements engineering attributes to guarantee unambiguous design, traceability, and automated verification:

| Attribute | Target Specification | Verification Method |
| :--- | :--- | :--- |
| **Security & Privacy (FERPA)** | Zero unmasked student/staff emails, 9-digit uOttawa IDs, phone numbers, or names transmitted to any external LLM service (`Risk R1`). | Automated unit test (`test_pii_masking_ferpa_compliance`) & `bandit` static security scan (0 High/Medium issues). |
| **Performance & Latency** | Core triage pipeline completes in $< 2,000\text{ ms}$ per ticket; `P1_URGENT` tickets routed within $\le 5\text{ minutes}$ ($\le 300\text{ s}$). | Dynamic latency profiling (`1.43 ms` avg / `2.53 ms` max) & ELT SLA SQL Query 4. |
| **Localization & Fairness** | Equal categorization accuracy ($\ge 85\%$) across English (`EN`), French (`FR`), and mixed-language (`MIXED`) submissions (`Risk R14`). | Per-language SQL accuracy audit (Query 3: 100% across 14 EN, 10 FR, 6 MIXED tickets). |
| **Reliability & Fault Tolerance** | Triage workflow must remain available even if external free-tier LLM APIs hit rate limits or downtime (`Risk R2`). | Deterministic local rule-based fallback (`triage_engine.py`) + containerized Docker deployment (`yongen1234/triageu`). |
| **Maintainability** | Modular Python package with Maintainability Index rank `A` across all modules and structured documentation (`docs/`). | `radon mi` (all 7 modules rank `A`) & `pylint` (`8.28 / 10`, 0 errors, 0 warnings). |
| **Verifiability & Traceability** | Requirements map to WBS packages and RACI owners; key requirements are covered by `pytest` tests. | `pytest` (`6/6 passed`) + `pytest-cov` (100% statement / 99% branch coverage) & GitHub PR traceability (`Closes #1`). |

#### 3.3.2 Architectural Style Identification & Distributed System Characteristics
- **Architectural Style Methodology:** TriageU implements a **Layered, Privacy-First Pipe-and-Filter Architecture** exposed through a **Client-Server Web Application** (documented in `docs/ARCHITECTURE.md`):
  1. *Presentation Tier:* Flask web server (`app.py`) serving the Ticket Intake Form (`POST /submit`), Technician Triage Queue, and Manager Dashboard (`GET /`).
  2. *Processing Pipeline (Pipe-and-Filter):* Sequential, decoupled filters (`Intake` $\rightarrow$ `PII Scrubber` $\rightarrow$ `Language & Sentiment` $\rightarrow$ `Categorization & Impact-First Priority` $\rightarrow$ `Queue Router & Draft Generator`), allowing the rule-based engine to be swapped for an external LLM adapter without altering upstream or downstream contracts.
  3. *Dual Persistence Tier:* Hybrid Schema-on-Read JSON staging (`raw_ticket_events`) paired with Schema-on-Write relational operational tables (`SQLite 3` in prototype; managed Cloud PostgreSQL in production).
- **Distributed System Characteristics (Production & Containerized Deployment):**
  - *Transparency & Interoperability:* Standardized HTTP/JSON interfaces decouple ticket intake channels (campus email/web form), the containerized triage service (`Docker`), and external AI inference endpoints.
  - *Trust Boundary & Security Isolation:* Distributed calls across the university network perimeter only ever carry scrubbed placeholder tokens (`[EMAIL_1]`, `[STUDENT_ID_2]`), keeping raw identifiers inside the local institutional database (`pii_vault`).
  - *Fault Tolerance & Graceful Degradation:* External LLM rate caps or network outages (`Risk R2`) trigger local fallback classification/caching rather than dropping incoming tickets.
  - *Portability & Scalability:* Packaging TriageU as a stateless Docker container (`python:3.11-slim`, published on Docker Hub as `yongen1234/triageu:1.0` / `:latest`) allows horizontal scaling behind a load balancer during peak exam-week ticket spikes alongside a managed cloud database.

### 3.4 Milestone Schedule Summary
| Milestone ID | Milestone Name | Target Completion | Exit Criteria |
| :--- | :--- | :--- | :--- |
| **M1** | Requirements & Process Baseline | End of Week 2 (Day 10) | Signed Scope Statement, Project Charter, Context DFD |
| **M2** | Architecture & Database Freeze | End of Week 4 (Day 20) | Level-0 DFD, ERD, Data Dictionary, ELT Pipeline approved |
| **M3** | Core AI & PII Masking Gate | End of Week 6 (Day 30) | PII scrubber 100% pass; initial LLM accuracy benchmarked |
| **M4** | Feature-Complete Prototype | End of Week 8 (Day 40) | Priority scoring, queue routing, draft replies, and dashboard live |
| **M5** | QA Verification & Pilot Complete | End of Week 11 (Day 55) | Static/Dynamic code analysis & $\ge$85% EN/FR accuracy verified |
| **M6** | Final Delivery & Executive Demo | End of Week 12 (Day 60) | Final Report, User Guide, and 5-minute presentation delivered |

### 3.5 Key Stakeholders & Charter Sign-Off
| Stakeholder Role | Representative | Responsibility / Authority | Approval Status |
| :--- | :--- | :--- | :--- |
| **Course Instructor / Sponsor** | Prof. Khalil Abuosba | Academic evaluation & phase gate approval | Approved |
| **Project Manager (PM)** | Fikunmi Olusanya | Overall delivery, schedule, risk & budget control | Signed |
| **Technical Lead (TL)** | Tyler Desmarais | System architecture, SQLite ETL/ELT, routing & UI | Signed |
| **Data & AI Lead (DL)** | Jean-Marc N'Guessan | PII masking, LLM prompts, sentiment & synthetic data | Signed |
| **Quality & Documentation Lead (QL)** | Joshua Fong Suk Koon | Static/dynamic testing, user guide & deliverable QA | Signed |