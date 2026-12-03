# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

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