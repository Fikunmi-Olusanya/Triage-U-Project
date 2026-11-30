# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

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