# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

---

## 15. Project-Specific Deliverable 4: Tools and Resources (Modeling & Versioning Tools)

### 15.1 Modeling Tools Portfolio
To ensure traceability across process architecture, relational schema design, schedule networks, and quantitative risk modeling, TriageU standardizes on the following open-source modeling toolchain:

| Modeling Domain | Tool / Library Selected | Version | Artifacts Produced | Selection Rationale |
| :--- | :--- | :---: | :--- | :--- |
| **Data Flow & Process Modeling** | **Draw.io (diagrams.net) & Python Pillow Graphics Engine** | v24.7 / Pillow 12.2.0 | Context DFD (`01_context_dfd.png`), Level-0 DFD (`02_level0_dfd.png`), Hybrid ELT Pipeline (`07_elt_data_pipeline.png`) | Enforces Gane-Sarson / Yourdon DFD notation with version-controlled reproducible generation scripts. |
| **Database & Schema Modeling** | **Mermaid ERD / Crow's Foot Relational Modeler & SQLite 3** | SQLite 3.45+ | Schema-on-Write ERD (`06_etl_erd_diagram.png`), DDL Schema (`database.py`), ELT Scripts (`elt_queries.sql`) | Zero-cost relational enforcement (`FOREIGN KEY`, `CHECK` constraints) plus native `JSON1` support for Schema-on-Read. |
| **Schedule & Network Modeling** | **Precedence Diagramming Method (PDM) Engine & NetworkX** | NetworkX 3.6.1 | Activity-on-Node Critical Path Diagram (`03_network_diagram_cpm.png`), RBS Tree (`04_risk_breakdown_structure.png`) | Automates ES/EF/LS/LF forward and backward pass verification with zero manual arithmetic errors. |
| **Stochastic Risk Simulation** | **Open-Source Python Scientific Stack (`numpy`)** | NumPy 2.4.4 | 10,000-Trial Beta-PERT Schedule & Cost Simulations (`08_monte_carlo_schedule.png`, `09_monte_carlo_cost_tornado.png`) | Open-source alternative to Oracle CrystalBall / Primavera Risk Analysis; 100% reproducible via fixed PRNG seed (`4105`). |

### 15.2 Versioning Tools & Collaborative Git Workflow
All source code, SQL scripts, synthetic datasets, and documentation deliverables are managed under **Git** and hosted on **GitHub** in compliance with our zero-PII constraint (`Risk R1`).

1. **Repository Structure & Branching Strategy (GitHub Flow / Trunk-Based Hybrid):**
   - `main`: Protected production branch containing verified milestone releases (`v0.1-phase1`, `v1.0-phase2`). Direct pushes are disabled; merges require passing `pytest` + static analysis checks and sign-off from the Accountable (`A`) role.
   - `develop`: Integration branch where sprint features (`Activities C–I`) converge for Week 9–10 integration testing.
   - `feature/<wbs-id>-<short-slug>`: Short-lived task branches mapped to RACI task numbers (e.g., `feature/T18-ferpa-pii-masker`, `feature/T13-bilingual-categorization`, `feature/T29-elt-json-queries`).
2. **Commit Message Convention (Conventional Commits):**
   - Format: `<type>(<scope>): <concise description> [Task #]`
   - Examples:
     - `feat(pii): add Unicode regex masking for uOttawa 9-digit student IDs [T18]`
     - `feat(triage): cap sentiment tie-breaker at +10 pts below impact score [T14]`
     - `test(elt): verify >=85% EN/FR categorization accuracy in SQLite [T19]`
3. **Pull Request & Privacy Gate Governance:**
   - Every Pull Request runs `python run_code_analysis.py` to enforce **0 security alerts**, **100% type & docstring coverage**, and **6/6 passing `pytest` tests** before merging.
   - `.gitignore` blocks any local `.env` API keys or unmasked `.csv` files from ever being committed.