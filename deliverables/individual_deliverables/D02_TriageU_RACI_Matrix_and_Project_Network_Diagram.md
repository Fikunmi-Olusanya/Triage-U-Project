# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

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
![TriageU Project Network Diagram and Critical Path](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/03_network_diagram_cpm.png)

- **Critical Path Sequence:** $\mathbf{A \rightarrow B \rightarrow C \rightarrow E \rightarrow F \rightarrow H \rightarrow J \rightarrow K \rightarrow L}$ (**60 working days / 12 weeks**, Total Float = **0 days**).
- **Near-Critical Technical Branch:** $\mathbf{D \rightarrow G \rightarrow I}$ requires **18 working days** inside the 20-day development window (Weeks 5–8), giving Tyler Desmarais (TL) **2 working days of Total Float** to assist Jean-Marc N'Guessan (DL) if LLM integration requires extra support.

---