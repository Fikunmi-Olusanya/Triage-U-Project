# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
## Term Project Phase 2 Specifications — Complete Design & Engineering Portfolio

- **Course:** SEG 4105
- **Instructor:** Khalil Abuosba
- **Project Name:** TriageU
- **Group Members:**
  - **Fikunmi Olusanya** — Project Manager (PM)
  - **Tyler Desmarais** — Technical Lead (TL)
  - **Jean-Marc N'Guessan** — Data and AI Lead (DL)
  - **Joshua Fong Suk Koon** — Quality and Documentation Lead (QL)
- **Date:** November 30, 2026

---

# Part I: Common Design Deliverables For All Projects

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

---

## 4. Project RACI Matrix (Corrected & Expanded for Phase 2)

> [!IMPORTANT]
> **Phase 2 Corrections Applied:** In Phase 1 Deliverable 5, Section 3 contained a leftover template line (*"Replace the placeholders with real names"*) and swapped the role labels of Jean-Marc N'Guessan and Joshua Fong Suk Koon relative to Sections 4–6. Those inconsistencies are permanently corrected below, and 7 new Phase 2 engineering tasks (`Tasks 24–30`) have been added.

### 4.1 Role Definitions & Team Roster
- **R (Responsible):** Performs the work to complete the task.
- **A (Accountable):** Final owner who signs off on the deliverable (exactly one `A` per task; `A/R` indicates the accountable owner also executes the work).
- **C (Consulted):** Provides technical, domain, or quality input before completion.
- **I (Informed):** Kept updated on task outcomes and milestones.

| Team Member | Project Role | Code | Primary Ownership Focus |
| :--- | :--- | :--- | :--- |
| **Fikunmi Olusanya** | Project Manager | **PM** | Scope, Charter, Schedule/Network Diagram, Budget & Reserves, Risk Portfolio, Comm Plan |
| **Tyler Desmarais** | Technical Lead | **TL** | Context & Level-0 DFDs, SQLite Schema-on-Write (ETL/ERD), Schema-on-Read (ELT), Routing & Dashboard |
| **Jean-Marc N'Guessan** | Data and AI Lead | **DL** | Bilingual Synthetic Dataset, FERPA PII Masking, LLM Categorization, Priority & Sentiment Engine |
| **Joshua Fong Suk Koon** | Quality and Documentation Lead | **QL** | Static & Dynamic Code Analysis, PERT/Monte Carlo Validation, Lessons Learned, User Guide, Final QA |

### 4.2 Complete RACI Matrix (Phase 1, 12-Week Build, and Phase 2 Deliverables)
| # | Deliverable / Task | Timing | Fikunmi Olusanya (PM) | Tyler Desmarais (TL) | Jean-Marc N'Guessan (DL) | Joshua Fong Suk Koon (QL) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | Project Scope Statement (Phase 1 & Phase 2 WBS) | Wk 1–2 | **A/R** | C | C | C |
| **2** | Context Data Flow Diagram (DFD) | Wk 2 | C | **A/R** | C | C |
| **3** | Project Proposal & Financial Business Case | Wk 2 | **A/R** | R | R | R |
| **4** | Risk Analysis Report & Risk Register (`R1`–`R14`) | Wk 2–4 | **A/R** | R | R | R |
| **5** | RACI Matrix & Governance Rules | Wk 2–4 | **A/R** | C | C | C |
| **6** | 5-Minute Presentation Video Script | Wk 2 | R | R | R | **A/R** |
| **7** | Video Recording and Editing | Wk 2 | R | R | R | **A/R** |
| **8** | Final Review of Phase 1 & Phase 2 Packages | Wk 2 & 12 | C | C | C | **A/R** |
| **9** | Requirements & Help Desk Process Analysis (`Act A`) | Wk 1–2 | **A/R** | C | R | R |
| **10** | System Design & Architecture (`Act B`) | Wk 3–4 | C | **A/R** | R | I |
| **11** | Synthetic Bilingual Dataset (`EN`/`FR`/`MIXED`) (`Act C`) | Wk 5 | I | C | **A/R** | R |
| **12** | Ticket Intake & SQLite Database Layer (`Act D`) | Wk 5–6 | I | **A/R** | C | I |
| **13** | LLM Categorization & Bilingual Prompt Design (`Act E`) | Wk 6 | I | C | **A/R** | C |
| **14** | Priority Scoring (Impact, Urgency, Sentiment) (`Act F`) | Wk 7 | I | C | **A/R** | C |
| **15** | Queue Routing Logic & Escalation Rules (`Act G`) | Wk 7 | I | **A/R** | C | I |
| **16** | Bilingual Draft Reply Template Engine (`Act H`) | Wk 8 | I | C | **A/R** | C |
| **17** | Help Desk Manager Analytics Dashboard (`Act I`) | Wk 8 | C | **A/R** | C | C |
| **18** | FERPA Personal Data (PII) Masking Module (`Act C`) | Wk 5–8 | I | C | **A/R** | C |
| **19** | Integration Testing & Accuracy Measurement (`Act J`) | Wk 9–10 | I | R | R | **A/R** |
| **20** | Pilot Evaluation & Technician Feedback (`Act K`) | Wk 11 | R | C | C | **A/R** |
| **21** | End-User & Technician Guide (`Act K`) | Wk 10–11 | I | C | C | **A/R** |
| **22** | Final Report & Executive Presentation (`Act L`) | Wk 12 | **A** | R | R | R |
| **23** | Weekly Risk Review & Schedule Tracking | Wk 1–12 | **A/R** | C | C | C |
| **24** | Development Methodology & Project Charter (Phase 2) | Wk 3 | **A/R** | C | C | C |
| **25** | Project Network Diagram (PDM) & Critical Path (Phase 2) | Wk 3 | **A/R** | C | I | I |
| **26** | Level-0 Decomposed Data Flow Diagram (Phase 2) | Wk 4 | C | **A/R** | C | I |
| **27** | Budget Baseline, Contingency & Management Reserve + Comm Plan | Wk 4 | **A/R** | I | I | C |
| **28** | Schema-on-Write (ETL): ERD & Data Dictionary (Phase 2) | Wk 4–5 | I | **A/R** | R | C |
| **29** | Schema-on-Read (ELT): SQL Query Scripts & Pipeline (Phase 2) | Wk 5–6 | I | **A/R** | R | C |
| **30** | Static/Dynamic Code Analysis & PERT/Monte Carlo Simulation | Wk 9–10 | C | R | R | **A/R** |

### 4.3 Accountability Balance Across Team Members
| Team Member | Role | Accountable Tasks (`A` or `A/R`) | Total Accountable Count | Share of Project |
| :--- | :--- | :--- | :---: | :---: |
| **Fikunmi Olusanya** | Project Manager (PM) | Tasks 1, 3, 4, 5, 9, 22, 23, 24, 25, 27 | **10** | 33.3% |
| **Tyler Desmarais** | Technical Lead (TL) | Tasks 2, 10, 12, 15, 17, 26, 28, 29 | **8** | 26.7% |
| **Jean-Marc N'Guessan** | Data and AI Lead (DL) | Tasks 11, 13, 14, 16, 18 | **5** | 16.7% |
| **Joshua Fong Suk Koon** | Quality & Documentation Lead (QL) | Tasks 6, 7, 8, 19, 20, 21, 30 | **7** | 23.3% |
| **Total** | | **Every task has exactly one `A`** | **30** | **100.0%** |

---

## 5. Project Network Diagram (PDM & Critical Path Analysis)

### 5.1 Precedence Diagramming Method (Activity-on-Node) Schedule Table
The 12-week semester equals **60 working days** (5 working days/week). Using the Precedence Diagramming Method (PDM), we perform a forward pass (`ES`, `EF`) and backward pass (`LS`, `LF`) across the 12 core work packages (`Activities A–L`) mapped from Tasks 9–22 of the RACI Matrix:

| Activity ID | RACI Task Ref | Activity Description | Predecessors | Duration (Days) | Early Start (ES) | Early Finish (EF) | Late Start (LS) | Late Finish (LF) | Total Float (Days) | Critical Path? |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | T9 | Requirements & Process Analysis (Weeks 1–2) | — | 10 | 0 | 10 | 0 | 10 | **0** | **YES** |
| **B** | T10 | System Design & Data Architecture (Weeks 3–4) | A | 10 | 10 | 20 | 10 | 20 | **0** | **YES** |
| **C** | T11, T18 | Bilingual Dataset & FERPA PII Masker (Week 5) | B | 5 | 20 | 25 | 20 | 25 | **0** | **YES** |
| **D** | T12 | Ticket Intake & SQLite DB Setup (Weeks 5–6) | B | 8 | 20 | 28 | 22 | 30 | +2 | No |
| **E** | T13 | LLM Categorization & Prompt Design (Week 6) | C | 5 | 25 | 30 | 25 | 30 | **0** | **YES** |
| **F** | T14 | Priority Scoring & Sentiment Tie-Breaker (Week 7) | E | 5 | 30 | 35 | 30 | 35 | **0** | **YES** |
| **G** | T15 | Routing Logic & Technician Queues (Week 7) | D | 5 | 28 | 33 | 30 | 35 | +2 | No |
| **H** | T16 | Bilingual Draft Reply Template Engine (Week 8) | F | 5 | 35 | 40 | 35 | 40 | **0** | **YES** |
| **I** | T17 | Help Desk Manager Analytics Dashboard (Week 8) | G | 5 | 33 | 38 | 35 | 40 | +2 | No |
| **J** | T19 | Integration Testing & Accuracy Benchmark (Weeks 9–10) | H, I | 10 | 40 | 50 | 40 | 50 | **0** | **YES** |
| **K** | T20, T21 | Pilot Evaluation & User Guide (Week 11) | J | 5 | 50 | 55 | 50 | 55 | **0** | **YES** |
| **L** | T22 | Final Report & Executive Presentation (Week 12) | K | 5 | 55 | 60 | 55 | 60 | **0** | **YES** |

### 5.2 Visual Project Network Diagram & Critical Path
![TriageU Project Network Diagram and Critical Path](../diagrams/03_network_diagram_cpm.png)

- **Critical Path Sequence:** $\mathbf{A \rightarrow B \rightarrow C \rightarrow E \rightarrow F \rightarrow H \rightarrow J \rightarrow K \rightarrow L}$ (**60 working days / 12 weeks**, Total Float = **0 days**).
- **Near-Critical Technical Branch:** $\mathbf{D \rightarrow G \rightarrow I}$ requires **18 working days** inside the 20-day development window (Weeks 5–8), giving Tyler Desmarais (TL) **2 working days of Total Float** to assist Jean-Marc N'Guessan (DL) if LLM integration requires extra support.

---

## 6. Data Flow Diagrams (Context & Level-0 DFD)

### 6.1 Context Data Flow Diagram (System Boundary)
The Context Diagram establishes the boundary between `Process 0: TriageU Ticket Triage System` and the 5 external entities (`Student / Staff`, `Ticket System`, `External LLM & AI Service`, `IT Technicians`, and `Help Desk Manager`).

![TriageU Context Data Flow Diagram](../diagrams/01_context_dfd.png)

### 6.2 Level-0 Data Flow Diagram (Decomposed System View)
The Level-0 DFD decomposes Process 0 into **7 internal processes (`1.0`–`7.0`)** and **4 persistent data stores (`D1`–`D4`)**, illustrating how personal data is isolated into `D2 | Encrypted PII Vault` *before* masked text is transmitted to the external LLM service.

![TriageU Level-0 Data Flow Diagram](../diagrams/02_level0_dfd.png)

### 6.3 Level-0 Process & Data Flow Specification
| Process ID | Process Name | Input Data Flows | Output Data Flows | Data Store Interactions |
| :---: | :--- | :--- | :--- | :--- |
| **1.0** | **Intake & Parse Ticket** | `Raw Ticket` (Email / Web Form JSON) | `Parsed Text` | Writes raw JSON event to `D1 (Tickets & Raw ELT Store)` |
| **2.0** | **Mask Personal Data (PII Scrubber)** | `Parsed Text` | `Masked Text`, `PII Tokens` | Writes reversible `[EMAIL_1]`, `[STUDENT_ID_2]` mappings to `D2 (Encrypted PII Vault)` |
| **3.0** | **Detect Language & Sentiment** | `Masked Text` | `Lang + Sentiment` (`EN`/`FR`/`MIXED`, score $-1..+1$, tie-breaker boost) | Updates language metadata in `D1` |
| **4.0** | **Categorize & Score Priority** | `Lang + Sentiment`, `Category + Score` (from LLM API) | `Masked Prompt` (to LLM), `Triage Decision` | Zero-PII external inference call |
| **5.0** | **Route Queue & Generate Draft Reply** | `Triage Decision`, `EN/FR Templates` | `Queued Ticket + Draft`, `Log Prediction` | Reads `D3 (Routing Rules & Templates)`; writes prediction to `D4` |
| **6.0** | **Technician Review & Approval** | `Queued Ticket + Draft`, `Approved Reply` | `Review UI`, `Approval Status` | Updates final ticket status & usability flag in `D4` |
| **7.0** | **Aggregate Manager Dashboard KPIs** | `Audit Records` | `KPI Dashboard` (Volume, 5-min SLA, EN/FR Accuracy) | Queries `D1` and `D4` via ELT analytical views |

---

## 7. Lessons Learned Report

### 7.1 Purpose
This report captures technical, managerial, and data-engineering lessons from Phase 1 planning and Phase 2 prototype execution so that future university IT AI deployments avoid common pitfalls.

### 7.2 Categorized Lessons Learned Matrix
| Category | What Went Well (Successes) | Challenges & Pain Points Encountered | Actionable Recommendations for Production |
| :--- | :--- | :--- | :--- |
| **1. Privacy & FERPA Compliance (`R1`)** | Early architectural decision to place `2.0 Mask Personal Data` ahead of all LLM API calls prevented any raw student IDs or emails from entering prompts. | French and hyphenated names (e.g., *Jean-Marc*, *Chloé*) and 9-digit uOttawa IDs (`300xxxxxx`) required Unicode-aware regex patterns (`[A-ZÀ-Ÿ][a-zà-ÿ'-]+`). | Pair deterministic regex rules for structured IDs/emails with a local lightweight NER model (`spaCy fr_core_news_sm` / `en_core_web_sm`) on-premise. |
| **2. Bilingual EN/FR & Mixed Handling (`R14`)** | About 20% of realistic uOttawa tickets mix English and French in the same message (*"Locked out of Brightspace / Je n'ai plus accès à mon cours"*). Explicit `MIXED` detection achieved 100% test accuracy. | Single-language prompts occasionally replied in English to mixed-language tickets. | When `detected_language == 'MIXED'`, output a bilingual side-by-side draft reply (`EN` + `FR`) so the requester is served in both official languages. |
| **3. Priority Scoring & Outage Escalation (`R9`)** | Separating **Impact $\times$ Urgency** (up to 90 base points) from **Sentiment** (capped at +10 tie-breaker points) prevented angry single-user password complaints from outranking calm faculty exam-outage reports. | Early uncalibrated sentiment models weighted all-caps and exclamation marks too heavily. | Maintain strict mathematical bounds on sentiment tie-breakers ($\le 10\%$ of total priority score) and auto-flag multi-user keywords (*"whole class"*, *"toute la classe"*, *"outage"*, *"panne"*) as `Impact = 3`. |
| **4. Governance & RACI Hygiene (`R7`)** | Assigning exactly one Accountable (`A`) owner per task eliminated ambiguity during weekly standups. | In Phase 1 Deliverable 5, a table copy-paste swapped the `DL` and `QL` role descriptions in Section 3 and left a template instruction line. | Automate cross-document consistency checks (role titles, budget figures, risk counts) under Task 8 (`QL Final Package Review`) prior to submission. |
| **5. Hybrid ETL + ELT Database Architecture** | Combining Schema-on-Write (`tickets`, `triage_predictions`) with a Schema-on-Read JSON table (`raw_ticket_events`) allowed instant ingestion while supporting strict foreign-key reporting. | Raw email payloads have variable headers and optional fields that break rigid ETL schemas if parsed prematurely. | Always persist the unmodified raw event in `raw_ticket_events` first (`ELT`) before executing transformation and relational loading (`ETL`). |

---

## 8. Project Communication Plan

### 8.1 Stakeholder Communication Matrix
| Stakeholder Audience | Information & Deliverable Needs | Channel / Format | Frequency | Owner | Escalation / Response SLA |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **University IT Director (Executive Sponsor)** | Project Charter, Budget Baseline & Reserve status, High-priority risk exposure (`R1` Privacy), Final ROI Report | Executive Briefing PDF & Milestone Review Meeting | Milestone Gates (Weeks 2, 4, 8, 12) | **PM** (Fikunmi Olusanya) | Within 24 hours for any `High` privacy/budget risk trigger |
| **Help Desk Manager (Operational Sponsor)** | Categorization taxonomy, routing rules, 5-min SLA compliance, Manager Dashboard preview, Pilot results | Live Streamlit/Web Demo & Weekly KPI Snapshot | Bi-weekly Sprint Reviews (Fridays) | **TL** (Tyler Desmarais) | Within 1 business day for queue routing adjustments |
| **IT Help Desk Technicians (End Users)** | Draft reply quality, confidence score transparency, User Guide, feedback survey during Week 11 pilot | Interactive Pilot Workshop & Feedback Form | Weeks 2 (Intake), 8 (Preview), 11 (Pilot) | **QL** (Joshua Fong Suk Koon) | Same-day adjustment of reply templates (`D3`) |
| **Course Instructor & TA (Academic Evaluators)** | Phase 1 & Phase 2 Deliverable Packages, Code Analysis, Simulation Reports, 5-Minute Video & Final Presentation | Brightspace Submission Portal (`.zip`, `.pdf`, `.docx`) | Phase 1 (Oct 8), Phase 2 (Nov 30), Final (Wk 12) | **PM & QL** | Per SEG 4105 syllabus deadlines |
| **Internal Project Team (PM, TL, DL, QL)** | Task blockers, RACI handoffs, Pull Request reviews, API quota usage, test coverage & accuracy metrics | GitHub PRs, Discord/Teams Channel, Weekly Standup | Weekly Standup (Wednesdays) + Daily async | **All Leads (PM facilitates)** | Blockers >24 hrs escalated to PM for RACI reallocation |

### 8.2 Escalation Protocol
1. **Level 1 (Technical / Module Blocker < 24 hours):** Resolved directly between the Responsible (`R`) and Consulted (`C`) leads via GitHub Pull Request review.
2. **Level 2 (Critical Path Slip > 2 Working Days or Accuracy < 85% at Week 6 Gate):** Project Manager (`PM`) invokes the Risk Contingency Plan (`R3`/`R6`/`R7`), reallocates float from the non-critical branch (`Activities D–G–I`), and logs the action in the Weekly Risk Review.
3. **Level 3 (Privacy Breach `R1` or Scope Change Request `R11`):** Immediate halt of external API transmission; PM notifies the Project Sponsor and Instructor to authorize Management Reserve usage or formal scope deferral.

---

## 9. Budget Estimate Report (Baseline, Contingency & Management Reserves)

### 9.1 Financial Architecture Overview
In accordance with PMI PMBOK cost management standards, TriageU's funded production deployment budget is structured into three tiers:
1. **Direct Project Cost Estimate (\$13,000 CAD):** Bottom-up sum of work package labor (480 person-hours at \$25/hr = \$12,000) plus non-labor direct expenses (\$500 LLM API + \$300 Cloud Hosting + \$200 Tools).
2. **Contingency Reserve (\$1,300 CAD — 10% of Direct Cost):** Allocated specifically for **known-unknown risks** identified in the Risk Register (`R1`–`R14`), quantified using Expected Monetary Value (EMV) and validated via our 10,000-trial Monte Carlo simulation.
   $$\text{Cost Baseline} = \text{Direct Cost Estimate } (\$13,000) + \text{Contingency Reserve } (\$1,300) = \mathbf{\$14,300\text{ CAD}}$$
3. **Management Reserve (\$1,430 CAD — 10% of Cost Baseline):** Held at the sponsor/director level for **unknown-unknown risks** (e.g., unplanned university-wide authentication policy changes or regulatory audits outside the initial scope baseline).
   $$\text{Total Project Budget} = \text{Cost Baseline } (\$14,300) + \text{Management Reserve } (\$1,430) = \mathbf{\$15,730\text{ CAD}}$$

### 9.2 Time-Phased Budget Baseline (Weeks 1–12 / 6 Sprints)
| Cost Component | WBS / Activity Ref | Sprint 1 (Wk 1–2) | Sprint 2 (Wk 3–4) | Sprint 3 (Wk 5–6) | Sprint 4 (Wk 7–8) | Sprint 5 (Wk 9–10) | Sprint 6 (Wk 11–12) | Total Direct Cost |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **PM Labor (10 hrs/wk @ \$25)** | WBS 1.0 | \$500 | \$500 | \$500 | \$500 | \$500 | \$500 | **\$3,000** |
| **TL Labor (10 hrs/wk @ \$25)** | WBS 2.0, 4.0 | \$500 | \$500 | \$500 | \$500 | \$500 | \$500 | **\$3,000** |
| **DL Labor (10 hrs/wk @ \$25)** | WBS 3.0 | \$500 | \$500 | \$500 | \$500 | \$500 | \$500 | **\$3,000** |
| **QL Labor (10 hrs/wk @ \$25)** | WBS 5.0 | \$500 | \$500 | \$500 | \$500 | \$500 | \$500 | **\$3,000** |
| **LLM API Usage (Token Quotas)** | Act E, F, H, J | \$0 | \$25 | \$125 | \$150 | \$125 | \$75 | **\$500** |
| **Cloud Hosting & Managed DB** | Act D, I, K | \$0 | \$25 | \$50 | \$75 | \$75 | \$75 | **\$300** |
| **Tools, CI/CD & Miscellaneous** | All Sprints | \$30 | \$30 | \$40 | \$40 | \$30 | \$30 | **\$200** |
| **Direct Cost Subtotal** | | **\$2,030** | **\$2,080** | **\$2,215** | **\$2,265** | **\$2,230** | **\$2,180** | **\$13,000** |
| **Contingency Reserve Allocation** | Risks `R1`–`R14` | \$100 | \$150 | \$325 | \$325 | \$250 | \$150 | **\$1,300** |
| **Time-Phased Cost Baseline** | **Cumulative** | **\$2,130** (*\$2,130*) | **\$2,230** (*\$4,360*) | **\$2,540** (*\$6,900*) | **\$2,590** (*\$9,490*) | **\$2,480** (*\$11,970*) | **\$2,330** (*\$14,300*) | **\$14,300** |

### 9.3 Contingency Reserve Justification via Expected Monetary Value (EMV)
| Risk ID | Risk Event Description | Residual Prob ($P$) | Financial Impact if Triggered ($) | Expected Monetary Value ($\text{EMV} = P \times \text{Impact}$) | Reserve Earmarked |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **R1** | PII masking edge-case audit & remediation | 15% | \$1,000 | \$150.00 | \$150 |
| **R2** | Paid LLM API tier burst during benchmark runs | 30% | \$600 | \$180.00 | \$180 |
| **R3** | Extra prompt engineering & hybrid rule rework | 25% | \$1,200 | \$300.00 | \$300 |
| **R5 / R14** | Bilingual French/Mixed dataset curation & validation | 25% | \$800 | \$200.00 | \$200 |
| **R6 / R7** | Schedule compression / cross-training overtime buffer | 20% | \$1,250 | \$250.00 | \$250 |
| **R9 / R12** | Outage routing calibration & email parser adapter | 20% | \$1,100 | \$220.00 | \$220 |
| **Total** | **Quantified Known-Unknown Risk Exposure** | | | **\$1,300.00** | **\$1,300 (10.0%)** |

### 9.4 Production Deployment vs. Student Prototype Cost Comparison
| Budget Tier | Funded Production Deployment (uOttawa IT) | Student Academic Prototype (SEG 4105) |
| :--- | :---: | :---: |
| **Direct Labor (480 hours)** | \$12,000.00 | \$0.00 (In-kind student team contribution) |
| **LLM & Sentiment Inference** | \$500.00 (Enterprise API SLA) | \$0.00 (Free-tier API / Ollama local / Rule-assisted engine) |
| **Database & Web Hosting** | \$300.00 (Managed Cloud SQL + Web App) | \$0.00 (SQLite 3 + Local / Streamlit Community Cloud) |
| **Tools & Static/Dynamic QA** | \$200.00 | \$0.00 (GitHub Free, Python 3.11, `pytest`, `numpy`) |
| **Contingency Reserve (10%)** | \$1,300.00 | \$0.00 (Mitigated via local fallback & feature trimming) |
| **Cost Baseline** | **\$14,300.00** | **\$0.00** |
| **Management Reserve (10%)** | \$1,430.00 | \$0.00 |
| **Total Project Budget** | **\$15,730.00** | **\$0.00 Out-of-Pocket** |

---

## 10. Risk Analysis Portfolio

### 10.1 Risk Breakdown Structure (RBS)
The Risk Breakdown Structure organizes all 14 project risks (`R1`–`R14`) into five Level-1 risk domains (`1.0 Technical & AI`, `2.0 Security & Data`, `3.0 Schedule & Scope`, `4.0 Infrastructure & Budget`, and `5.0 Organizational`).

![TriageU Risk Breakdown Structure](../diagrams/04_risk_breakdown_structure.png)

### 10.2 Risk Register with Risk Response Matrix
Each risk is scored on a $1\text{ (Low)}\text{ to }3\text{ (High)}$ scale for **Probability ($P$)** and **Impact ($I$)**, yielding a Risk Score $S = P \times I \in [1, 9]$ (`6–9 = High`, `3–4 = Medium`, `1–2 = Low`). Both **Inherent (Pre-Mitigation)** and **Residual (Post-Mitigation)** scores are tracked alongside explicit trigger conditions.

| ID | RBS Cat. | Risk Description | Pre $P$ | Pre $I$ | Pre Score | Strategy | Proactive Mitigation Plan | Trigger Condition | Contingency Plan (Fallback) | Post $P$ | Post $I$ | Post Score | Owner |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **R1** | 2.0 Sec/Data | Personal student/staff PII exposed to external LLM or repo | 2 | 3 | **6 (High)** | **Avoid / Mitigate** | Mask names, 9-digit student IDs, emails, and phones in `pii_masker.py` before LLM calls; use synthetic data only. | Any unmasked PII pattern detected by unit test or audit log. | Halt external API calls immediately; purge log; switch to local offline model. | 1 | 3 | **3 (Med)** | **DL** |
| **R2** | 1.0 Tech/AI | Free-tier LLM rate caps or quota changes block testing | 3 | 2 | **6 (High)** | **Mitigate** | Cache repeated prompts; batch test runs; maintain local fallback classifier. | HTTP 429 rate-limit errors exceed 5% of test batch requests. | Switch to backup provider or local open-source model (Ollama / deterministic engine). | 2 | 2 | **4 (Med)** | **TL** |
| **R3** | 1.0 Tech/AI | Categorization accuracy falls below 85% target | 2 | 3 | **6 (High)** | **Mitigate** | Build labeled test set in Week 5; tune domain keywords & few-shot prompts in Week 6. | Accuracy on Week 6 benchmark $< 85\%$ in either `EN` or `FR`. | Add hybrid keyword/rule checks (`CATEGORY_KEYWORDS`); simplify ambiguous sub-categories. | 1 | 2 | **2 (Low)** | **DL** |
| **R4** | 1.0 Tech/AI | LLM produces incorrect or inappropriate draft replies | 2 | 2 | **4 (Med)** | **Mitigate** | Restrict drafts to approved bilingual templates (`REPLY_TEMPLATES`); require technician approval. | Technician rejects $> 20\%$ of drafts during pilot testing. | Disable free-form generation for affected category; use verified static templates only. | 1 | 2 | **2 (Low)** | **DL** |
| **R5** | 2.0 Sec/Data | No access to real tickets; synthetic data unrealistic | 3 | 2 | **6 (High)** | **Mitigate / Accept** | Craft 30 varied bilingual tickets with slang, urgent exam context, and multi-issue text. | Pilot reviewers note missing real-world ticket edge cases. | Document limitation transparently in Final Report; define Phase 3 pilot validation plan. | 2 | 2 | **4 (Med)** | **DL** |
| **R6** | 3.0 Sched | Development phase (Weeks 5–8) overruns into testing | 2 | 2 | **4 (Med)** | **Mitigate** | Build core vertical slice (`Intake` $\rightarrow$ `Mask` $\rightarrow$ `Categorize` $\rightarrow$ `Route`) first in Weeks 5–6. | Critical path tasks slip by $> 2$ working days at Week 7 check. | Trim lower-priority UI polish; reallocate +2d float from `Activities D–G–I`. | 1 | 2 | **2 (Low)** | **PM** |
| **R7** | 3.0 Sched | Team member unavailable or workload unevenly shared | 2 | 2 | **4 (Med)** | **Mitigate** | Enforce RACI Matrix (`A/R/C/I`); modularize Python code with 100% docstrings & type hints. | Team member misses a weekly deliverable checkpoint. | PM reassigns task to Consulted (`C`) backup lead and trims non-essential scope. | 1 | 2 | **2 (Low)** | **PM** |
| **R8** | 5.0 Org | Technicians distrust or ignore AI suggestions in pilot | 1 | 2 | **2 (Low)** | **Mitigate** | Display calibrated confidence scores, impact/urgency breakdown, and keep human sign-off. | Pilot usability survey score $< 80\%$. | Adjust confidence threshold ($0.70 \rightarrow 0.80$) and refine reply wording with technicians. | 1 | 1 | **1 (Low)** | **QL** |
| **R9** | 1.0 Tech/AI | Priority scoring misses a genuinely urgent outage ticket | 2 | 3 | **6 (High)** | **Mitigate** | Score Impact & Urgency first (up to 90 pts); cap Sentiment tie-breaker at $\le 10$ pts; route `<0.70` confidence to human queue. | Any simulated class/residence outage scored below `P1_URGENT`. | Lower human-review threshold and add explicit outage trigger keywords (`HIGH_IMPACT_CUES`). | 1 | 3 | **3 (Med)** | **DL** |
| **R10** | 4.0 Infra | Free cloud hosting slow or unavailable during final demo | 2 | 2 | **4 (Med)** | **Mitigate** | Keep full SQLite + Python prototype runnable 100% offline on local machine. | Cloud demo latency $> 3$ seconds during Week 11 rehearsal. | Run live demonstration locally and keep a pre-recorded backup video walkthrough. | 1 | 2 | **2 (Low)** | **TL** |
| **R11** | 3.0 Scope | Scope creep (requests for live chat or mobile app) | 2 | 2 | **4 (Med)** | **Avoid** | Enforce Section 1.4 Out-of-Scope boundary in Project Charter and Sprint Planning. | Stakeholder requests unscheduled feature during sprint review. | Log request in Final Report "Future Work" section; reject from current sprint backlog. | 1 | 2 | **2 (Low)** | **PM** |
| **R12** | 1.0 Tech/AI | Live email server integration takes longer than planned | 2 | 2 | **4 (Med)** | **Mitigate** | Implement clean JSON/web-form & email-payload ingestion interface in `database.py` first. | IMAP/Exchange connector not stable by end of Week 6. | Use structured JSON/CSV email payload ingestion for prototype and document connector architecture. | 1 | 2 | **2 (Low)** | **TL** |
| **R13** | 4.0 Budget | Production cost estimate (\$14,300) proves too low | 1 | 2 | **2 (Low)** | **Mitigate** | Base estimates on published API/cloud rates + 10% Contingency (\$1,300) + 10% Mgmt Reserve (\$1,430). | Simulated P90 cost exceeds \$14,300 baseline. | Update production financial model in Final Report using measured token latency/volume. | 1 | 1 | **1 (Low)** | **PM** |
| **R14** | 2.0 Sec/Data | Model handles French or mixed EN/FR tickets less accurately | 2 | 2 | **4 (Med)** | **Mitigate** | Dedicate >50% of synthetic test set to `FR` (11) and `MIXED` (5) tickets; bilingual vocabulary markers. | `FR` or `MIXED` accuracy lags `EN` accuracy by $> 5\%$. | Expand French lexical cues and route low-confidence French tickets to bilingual queue (`Q_HUMAN_TRIAGE_REVIEW`). | 1 | 2 | **2 (Low)** | **QL** |

### 10.3 Risk Severity Matrix (Pre-Mitigation vs. Post-Mitigation Residual Risk)
Active mitigation eliminates **all 5 High risks** (reducing high-risk count from **5 to 0**, medium risks from **7 to 4**, and increasing low-risk count from **2 to 10**).

![TriageU Risk Severity Matrix](../diagrams/05_risk_severity_matrix.png)

---

## 11. Testing Reports: Static & Dynamic Code Analysis

All results in this section were produced by running standard open-source tools on the TriageU prototype code (`src/triageu/` and `app.py`) on December 1, 2026. The raw tool output is saved in `reports/testing/` so every number below can be checked.

### 11.1 Static Code Analysis Report

Static analysis checks the code without running it. We used four tools:

| Tool | Version | What it checks |
| :--- | :---: | :--- |
| `pylint` | 4.1.5 | Errors, coding standard, design problems (overall score out of 10) |
| `flake8` | 7.4.1 | PEP 8 style, unused imports, undefined names (max line length 120) |
| `bandit` | 1.9.4 | Security issues (hardcoded secrets, SQL injection, unsafe calls) |
| `radon` | 6.0.1 | Cyclomatic complexity and maintainability index |

Commands used:

```text
pylint src/triageu app.py
flake8 --max-line-length=120 src app.py
bandit -r src app.py
radon cc -s -a src app.py
radon mi -s src app.py
```

#### Static Analysis Results Summary
| Tool | Result | Details |
| :--- | :--- | :--- |
| `pylint` | **8.28 / 10** | 40 messages, 0 errors, 0 warnings. 36 line-too-long (C0301), 2 wrong-import-position (C0413), 1 too-many-instance-attributes (R0902), 1 too-many-locals (R0914) |
| `flake8` | **42 issues, all E501** | All are lines over 120 characters: 26 in `synthetic_data.py` (test ticket text), 14 in `app.py` (HTML template), 1 in `database.py`, 1 in `pii_masker.py`. No unused imports or undefined names |
| `bandit` | **0 High, 0 Medium, 1 Low** | B105 "possible hardcoded password" in `triage_engine.py` line 46. This is a false positive: it is the queue name `Q_IDENTITY_ACCESS` under the key `PASSWORD_ACCOUNT`, not a real password. No SQL injection issues found (all queries are parameterized) |
| `radon cc` | **Average complexity A (4.5)** | 14 functions and classes analyzed. 12 rated A or B, 2 rated C |
| `radon mi` | **All modules rated A** | Lowest maintainability index is `triage_engine.py` (47.0), highest are `database.py` and `synthetic_data.py` (100.0) |

#### Cyclomatic Complexity by Function (radon)
| Function | File | Complexity | Rank |
| :--- | :--- | :---: | :---: |
| `score_priority` | `triage_engine.py` | 17 | C |
| `analyze_language_and_sentiment` | `language_sentiment.py` | 17 | C |
| `classify_category` | `triage_engine.py` | 7 | B |
| `triage_ticket` | `triage_engine.py` | 5 | A |
| `ingest_ticket_etl_and_elt` | `database.py` | 3 | A |
| `run_elt_analytics_queries` | `database.py` | 3 | A |
| `get_db` | `app.py` | 3 | A |
| `mask_ticket_pii` | `pii_masker.py` | 2 | A |
| Other 6 blocks (classes, `init_database`, Flask routes) | various | 1 | A |

#### Findings and Follow-Up Actions
| # | Finding | Severity | Action |
| :---: | :--- | :---: | :--- |
| 1 | `score_priority` and `analyze_language_and_sentiment` have complexity 17 (rank C) | Medium | Split into smaller helper functions or lookup tables. These two functions decide priority and language, so they matter most for correctness |
| 2 | 36 long lines (pylint) / 42 long lines (flake8) | Low | Mostly test ticket text and the HTML template. Wrap lines or move the template to a separate file |
| 3 | Imports not at top of `app.py` (C0413) | Low | Intentional, since `sys.path` is set before importing `triageu`. Can be removed by installing the package with `pip install -e .` |
| 4 | `TriageDecision` has 16 attributes, `triage_ticket` has 16 local variables | Low | Acceptable for a data record. Could group related fields into smaller dataclasses |
| 5 | Bandit B105 on queue name | None (false positive) | Mark the line with `# nosec B105` |

---

### 11.2 Dynamic Code Analysis Report

Dynamic analysis runs the code. We ran the 6 automated tests with `pytest` 9.2.0 and measured statement and branch coverage with `pytest-cov` 7.1.0 (Python 3.13).

Command used:

```text
pytest -v --cov=src/triageu --cov-branch --cov-report=term-missing
```

#### `pytest` Execution Output
```text
collected 6 items

tests/test_triageu.py::test_pii_masking_ferpa_compliance PASSED          [ 16%]
tests/test_triageu.py::test_empty_pii_masking PASSED                     [ 33%]
tests/test_triageu.py::test_bilingual_language_detection PASSED          [ 50%]
tests/test_triageu.py::test_impact_first_priority_over_loud_complaint PASSED [ 66%]
tests/test_triageu.py::test_low_confidence_routes_to_human_triage PASSED [ 83%]
tests/test_triageu.py::test_end_to_end_etl_elt_and_accuracy_targets PASSED [100%]

============================== 6 passed in 0.32s ===============================
```

#### Code Coverage by Module
| Module | Statements | Missed | Branches | Partial Branches | Coverage |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `triageu/__init__.py` | 1 | 0 | 0 | 0 | 100% |
| `triageu/database.py` | 36 | 0 | 4 | 0 | 100% |
| `triageu/language_sentiment.py` | 43 | 0 | 12 | 0 | 100% |
| `triageu/pii_masker.py` | 36 | 0 | 8 | 1 | 98% |
| `triageu/synthetic_data.py` | 2 | 0 | 0 | 0 | 100% |
| `triageu/triage_engine.py` | 79 | 0 | 20 | 0 | 100% |
| **Total** | **197** | **0** | **44** | **1** | **99%** |

All 197 statements are executed by the tests. One branch in `pii_masker.py` is only tested in one direction.

#### Results vs. Phase 1 Acceptance Criteria (30 Labeled Synthetic Tickets)
| Criterion | Target | Result | How it was obtained |
| :--- | :---: | :---: | :--- |
| English categorization accuracy | ≥ 85% | **100% (14 / 14)** | Measured: engine prediction compared to the labeled category |
| French categorization accuracy | ≥ 85% | **100% (10 / 10)** | Measured: engine prediction compared to the labeled category |
| Mixed EN/FR categorization accuracy | ≥ 85% | **100% (6 / 6)** | Measured: engine prediction compared to the labeled category |
| PII masking | All PII masked before triage | **31 PII tokens masked and stored in `pii_vault`** | Measured: emails, student IDs, names and phones replaced with tokens |
| Pipeline processing time | < 2,000 ms per ticket | **1.43 ms average (2.53 ms max)** | Measured: mask + triage + SQLite write for each ticket (local file database) |
| Urgent (P1) routing within 5 minutes | ≤ 300 s | **9 / 9 P1 tickets (avg 31.9 s, max 39.1 s)** | Simulated: routing times are values set in the synthetic dataset |
| Draft reply usability | ≥ 80% usable | **90% (27 / 30)** | Simulated: usability is a label set in the synthetic dataset |

#### Limitations
- The prototype uses a rule-based triage engine (keyword matching and scoring) in place of the LLM planned for the full system, so LLM accuracy and response time are not tested here.
- Accuracy was measured on the same 30 synthetic tickets used while building the rules, so it is likely higher than it would be on real tickets. A separate set of new tickets should be used for the final evaluation.
- Routing time and draft usability are simulated values. They need to be measured with real technicians during the pilot.

---

# Part II: Project-Specific Deliverables (All 4 Included)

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
![TriageU Schema-on-Write Entity-Relationship Diagram](../diagrams/06_etl_erd_diagram.png)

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

## 13. Project-Specific Deliverable 2: Schema-on-Read (Extract-Load-Transform / ELT) Documentation

### 13.1 Hybrid ELT + ETL Data Pipeline Architecture
While operational ticket routing requires structured relational tables (`Schema-on-Write`), incoming email webhooks and web-form submissions arrive as semi-structured JSON payloads with evolving metadata fields (browser user-agents, custom form headers, raw timestamps). TriageU implements a **Schema-on-Read (ELT)** landing store (`raw_ticket_events`) that persists every raw JSON event immediately upon arrival (**Extract $\rightarrow$ Load**), enabling ad-hoc analytical transformations at query time (**Transform-on-Read**) via SQLite's `json_extract()` functions.

![TriageU ELT and ETL Data Pipeline Diagram](../diagrams/07_elt_data_pipeline.png)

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

## 14. Project-Specific Deliverable 3: Risk Analysis Simulation (PERT & Monte Carlo)

### 14.1 Simulation Methodology (Open-Source Python Beta-PERT Engine)
Using open-source Python (`numpy 2.4.4` and `Pillow` in `run_simulation_and_diagrams.py`, seeded at `seed = 4105` for exact reproducibility), we executed **10,000 Monte Carlo trials** modeling both:
1. **Schedule Risk (PERT Network Simulation):** Each of the 12 work packages (`Activities A–L`) is parameterized with three-point estimates—**Optimistic ($O$)**, **Most Likely ($M$)**, and **Pessimistic ($P$)** working days—drawn from a continuous **Beta-PERT distribution**:
   $$\mu_{\text{PERT}} = \frac{O + 4M + P}{6}, \qquad \sigma_{\text{PERT}} = \frac{P - O}{6}$$
   In every trial, total project duration is evaluated across the parallel network branches:
   $$T_{\text{total}} = T_A + T_B + \max(T_C + T_E + T_F + T_H,\; T_D + T_G + T_I) + T_J + T_K + T_L$$
2. **Production Cost & Contingency Reserve Simulation:** Models three-point PERT uncertainty across Labor, LLM API Usage, Cloud Hosting, and Tools, plus discrete Bernoulli-Uniform risk shocks for residual risks (`R2`, `R3`, `R12`, `R14`).

### 14.2 Three-Point PERT Schedule Parameters (`Activities A–L`)
| Activity ID | Activity Name | Optimistic ($O$) | Most Likely ($M$) | Pessimistic ($P$) | PERT Mean ($\mu$) | PERT Std Dev ($\sigma$) | Variance ($\sigma^2$) | Schedule Sensitivity ($r$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | Requirements & Process Analysis | 8.0 d | 10.0 d | 13.0 d | **10.17 d** | 0.83 d | 0.689 | `+0.388` (Rank 3) |
| **B** | System Architecture & Data Design | 8.0 d | 10.0 d | 14.0 d | **10.33 d** | 1.00 d | 1.000 | `+0.431` (Rank 2) |
| **C** | Bilingual Dataset & PII Masker | 4.0 d | 5.0 d | 8.0 d | **5.33 d** | 0.67 d | 0.449 | `+0.237` (Rank 7) |
| **D** | Ticket Intake & SQLite DB Layer | 7.0 d | 9.0 d | 12.0 d | **9.17 d** | 0.83 d | 0.689 | `+0.070` (Non-Crit) |
| **E** | LLM Categorization & Prompt Tuning | 4.0 d | 5.0 d | 9.0 d | **5.50 d** | 0.83 d | 0.689 | `+0.330` (Rank 4) |
| **F** | Impact/Urgency & Sentiment Scoring | 4.0 d | 5.0 d | 8.0 d | **5.33 d** | 0.67 d | 0.449 | `+0.258` (Rank 5) |
| **G** | Routing Logic & Technician Queues | 3.0 d | 5.0 d | 7.0 d | **5.00 d** | 0.67 d | 0.449 | `+0.046` (Non-Crit) |
| **H** | Bilingual Draft Reply Engine | 4.0 d | 5.0 d | 8.0 d | **5.33 d** | 0.67 d | 0.449 | `+0.244` (Rank 6) |
| **I** | Manager Analytics Dashboard | 3.0 d | 5.0 d | 7.0 d | **5.00 d** | 0.67 d | 0.449 | `+0.041` (Non-Crit) |
| **J** | Testing & Accuracy Verification | 7.0 d | 10.0 d | 14.0 d | **10.17 d** | 1.17 d | 1.369 | **`+0.526` (Rank 1)** |
| **K** | Pilot Evaluation & User Guide | 4.0 d | 5.0 d | 7.0 d | **5.17 d** | 0.50 d | 0.250 | `+0.214` (Rank 8) |
| **L** | Final Report & Presentation | 4.0 d | 5.0 d | 6.0 d | **5.00 d** | 0.33 d | 0.109 | `+0.151` (Rank 9) |

### 14.3 Schedule Simulation Results & Visual Distribution (10,000 Trials)
![TriageU PERT and Monte Carlo Schedule Simulation](../diagrams/08_monte_carlo_schedule.png)

- **Key Schedule Findings:**
  - Because pessimistic tails ($P$) on AI prompt tuning (`Act E`: up to 9d) and integration testing (`Act J`: up to 14d) are right-skewed, the **unmitigated PERT mean duration is 62.44 working days** ($\sigma = 2.52\text{ days}$), with **P50 = 62.36 days**, **P80 = 64.54 days**, **P85 = 65.06 days**, and **P95 = 66.72 days**.
  - The AI/Data branch (`C -> E -> F -> H`) dominates the critical path in **87.0% of all simulated trials**, while the Technical/UI branch (`D -> G -> I`) becomes critical in only **13.0% of trials**.
  - **Actionable Schedule Control:** To raise on-time 60-day (12-week) completion probability from 16.9% to **>85%**, the team utilizes the **+2 to +5 days of buffer** built into Risk `R6` mitigation (trimming non-essential dashboard visual polish in Week 8 and shifting TL capacity to assist with Week 9–10 integration testing `Activity J`, which has the highest tornado sensitivity correlation at $r = +0.526$).

### 14.4 Cost & Reserve Adequacy Simulation Results (10,000 Trials)
![TriageU Monte Carlo Production Cost and Tornado Simulation](../diagrams/09_monte_carlo_cost_tornado.png)

| Percentile / Metric | Simulated Schedule Duration (Working Days) | Simulated Production Cost ($ CAD) | Budget Benchmark Comparison |
| :--- | :---: | :---: | :--- |
| **Minimum Simulated Value** | 54.06 days | \$12,165.70 | \$834 below \$13,000 Direct Cost Estimate |
| **Mean (Expected Value)** | **62.44 days** | **\$13,363.76** | Absorbs \$363.76 of expected risk variance |
| **Standard Deviation ($\sigma$)** | 2.52 days | \$505.29 | Tight cost control via fixed labor scope |
| **P50 (Median)** | 62.36 days | **\$13,335.39** | Well within \$14,300 Cost Baseline |
| **P80 Confidence Level** | 64.54 days | **\$13,795.98** | \$504.02 buffer remaining in Contingency Reserve |
| **P85 Confidence Level** | 65.06 days | **\$13,910.07** | \$389.93 buffer remaining in Contingency Reserve |
| **P90 Confidence Level** | 65.69 days | **\$14,050.38** | \$249.62 buffer remaining in Contingency Reserve |
| **P95 Confidence Level** | 66.72 days | **\$14,240.96** | **Covered by \$14,300 Cost Baseline (96.0% confidence!)** |
| **Maximum (10,000th Trial)** | 72.73 days | **\$15,111.17** | **100.0% covered by \$15,730 Total Budget (w/ Mgmt Reserve)** |

---

## 15. Project-Specific Deliverable 4: Tools and Resources

### 15.1 Modeling Tools Utilization
To ensure traceability across process architecture, relational schema design, service boundaries, schedule networks, and quantitative risk modeling, TriageU standardizes on the following open-source modeling toolchain:

| Modeling Category | Tool / Library Selected | Version | Artifacts Produced | Selection Rationale |
| :--- | :--- | :---: | :--- | :--- |
| **DFD & Process Modeling** | **Draw.io (diagrams.net) & Python Pillow Graphics Engine** | v24.7 / Pillow 12.2.0 | Context DFD (`01_context_dfd.png`), Level-0 DFD (`02_level0_dfd.png`) | Enforces Gane-Sarson / Yourdon DFD notation with version-controlled, reproducible diagram generation. |
| **ERD & Database Modeling** | **Mermaid ERD / Crow's Foot Modeler & SQLite 3** | SQLite 3.45+ | Schema-on-Write ERD (`06_etl_erd_diagram.png`), DDL Schema (`database.py`) | Zero-cost relational integrity (`FOREIGN KEY`, `CHECK` constraints) plus native `JSON1` support for ELT. |
| **Workflow & Schedule Modeling** | **Precedence Diagramming Method (PDM) Engine & NetworkX** | NetworkX 3.6.1 | Activity-on-Node Critical Path Diagram (`03_network_diagram_cpm.png`), RBS Tree (`04_risk_breakdown_structure.png`) | Automates forward/backward pass (`ES`/`EF`/`LS`/`LF`) and float calculations with zero arithmetic errors. |
| **Data Pipeline Modeling** | **Mermaid Flowchart & Pillow Architecture Engine** | Mermaid v11 / Pillow 12.2.0 | Hybrid ELT/ETL Pipeline (`07_elt_data_pipeline.png`), `docs/ARCHITECTURE.md` Mermaid flowchart | Visualizes dual Schema-on-Read (`raw_ticket_events`) and Schema-on-Write (`tickets`/`pii_vault`) ingestion flows. |
| **Web Service & Microservice Modeling** | **Flask HTTP Route Spec, Docker & Mermaid Service Boundaries** | Flask 3.1.3 / Docker | Containerized Web Service (`Dockerfile`, `GET /`, `POST /submit`), External LLM API boundary (`docs/COMPONENTS.md`) | Defines clean HTTP service contracts and isolates the zero-PII boundary for future microservice/LLM API decomposition. |
| **Stochastic Risk Simulation Modeling** | **Open-Source Python Scientific Stack (`numpy`)** | NumPy 2.4.4 | 10,000-Trial Beta-PERT Schedule & Cost Simulations (`08_monte_carlo_schedule.png`, `09_monte_carlo_cost_tornado.png`) | Open-source alternative to Oracle CrystalBall / Primavera Risk Analysis; 100% reproducible via fixed seed (`4105`). |

### 15.2 Versioning Tools Utilization
All source code, SQL scripts, synthetic datasets, Docker configurations, and documentation deliverables are managed under **Git** and hosted on **GitHub** (`https://github.com/Fikunmi-Olusanya/Triage-U-Project`) in compliance with our zero-PII constraint (`Risk R1`).

1. **Repository Structure & Branching Strategy (Feature-Branch Workflow):**
   - `main`: Stable integration branch containing peer-reviewed, merged milestone deliverables.
   - Feature & documentation branches (`feature/add-documentation`, `docs/architecture-and-methodology`, `feature/docker`, `docs/testing-reports`, `chore/phase2-final-cleanup`): Short-lived branches created from `main` so team members work in parallel without conflicts.
2. **Commit Message Convention (Conventional Commits):**
   - Format: `<type>(<scope>): <concise description>` (e.g., `docs(testing): update Section 11 with pylint, flake8, bandit, radon and pytest-cov results`, `feat(docker): add Dockerfile and .dockerignore`, `chore(phase2): clarify rule-based prototype`).
3. **Pull Request, Issue Traceability & Privacy Gate Governance:**
   - Pull Requests are peer-reviewed by a team member other than the author (e.g., PR #3 Changes Requested $\rightarrow$ Re-reviewed $\rightarrow$ Approved; PR #4 and PR #5 peer-approved) and linked to GitHub Issues using `Closes #1`.
   - `.gitignore` and `.dockerignore` prevent `.env` secrets, virtual environments, caches, and unmasked data files from entering Git history or container images.

### 15.3 Reliability & Availability Tools
| Tool / Mechanism | Role in TriageU | Reliability / Availability Impact |
| :--- | :--- | :--- |
| **Docker & Docker Hub (`yongen1234/triageu`)** | Reproducible `python:3.11-slim` container image tagged `:1.0` and `:latest` | Eliminates environment drift across developer/server machines and enables rapid container restart or horizontal scaling. |
| **SQLite 3 ACID Transactions & Foreign Keys** | `PRAGMA foreign_keys = ON` and atomic commits in `database.py` | Prevents partial ticket writes or orphaned predictions during concurrent submissions or unexpected shutdowns. |
| **Local Rule-Based Fallback (`triage_engine.py`)** | Zero-external-dependency deterministic classification & priority engine | Ensures 100% triage continuity if external LLM APIs hit free-tier quotas or experience outages (`Risk R2`). |
| **SQL SLA Compliance Monitoring (`sql/elt_queries.sql`)** | Query 4 tracks average and max routing latency per priority tier | Checks routing latency against the $\le 5$-minute (`300 s`) SLA target for `P1_URGENT` outages (simulated values in the prototype). |

### 15.4 Quality Management Tools
| Tool / Process | Version / Standard | Purpose & Measured Outcome |
| :--- | :---: | :--- |
| **`pylint`** | 4.1.5 | Enforces Python coding standards and detects design issues (**8.28 / 10**, 0 errors, 0 warnings; raw log in `reports/testing/pylint.txt`). |
| **`flake8`** | 7.4.1 | Checks PEP 8 style compliance, unused imports, and undefined names (`--max-line-length=120`; raw log in `reports/testing/flake8.txt`). |
| **`bandit`** | 1.9.4 | Automated security vulnerability scanner (0 High, 0 Medium, 1 Low false positive `B105`; raw log in `reports/testing/bandit.txt`). |
| **`radon` (`cc` & `mi`)** | 6.0.1 | Measures McCabe cyclomatic complexity (Average **A / 4.5**) and Maintainability Index (all 7 modules rated **A**). |
| **GitHub PR Reviews & Definition of Done** | `docs/METHODOLOGY.md` | Enforces independent peer verification of code accuracy, documentation completeness, and lab/project standards before merging. |

### 15.5 Software Testing Tools
| Testing Tool | Version | Scope & Verification Evidence |
| :--- | :---: | :--- |
| **`pytest`** | 9.2.0 | Automated unit and end-to-end integration test runner across `tests/test_triageu.py` (**6/6 tests passing**; raw log in `reports/testing/pytest.txt`). |
| **`pytest-cov`** | 7.1.0 | Statement and branch code coverage measurement (**100% statement coverage [197/197]** and **99% combined coverage** across 44 branches). |
| **Bilingual Synthetic Benchmark Suite** | `src/triageu/synthetic_data.py` | 30 labeled EN (14), FR (10), and MIXED (6) tickets validating FERPA PII masking (31 tokens), impact-first outage priority (`R9`), and $\ge 85\%$ accuracy (`R3`/`R14`). |
| **Manual Browser Container Check** | Docker / `localhost:8081` | Manual browser check of `GET /` on the Docker Hub container (`localhost:8081`) verifying the live dashboard and ticket queue render cleanly. |
