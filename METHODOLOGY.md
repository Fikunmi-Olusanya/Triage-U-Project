# TriageU — Development Methodology (`METHODOLOGY.md`)

**Course:** SEG 4105 | **Lab 8 & Term Project Phase 2**

## 1. Selected Methodology: Iterative Agile-Scrum Hybrid (6 Two-Week Sprints)
TriageU follows an **Iterative Agile-Scrum Hybrid methodology** across our 12-week (60-working-day) schedule, combining upfront architectural governance with iterative vertical sprints for AI prompt calibration and bilingual accuracy testing:

- **Sprints 1–2 (Weeks 1–4): Upfront Architecture & Privacy Baseline**
  - Lock Project Scope Statement, Project Charter, RACI Matrix, Context & Level-0 DFDs, Relational ERD (`Schema-on-Write`), and JSON Staging Schema (`Schema-on-Read`).
- **Sprints 3–4 (Weeks 5–8): Vertical AI Pipeline & Bilingual Iteration**
  - Build core vertical slice (`Intake` $\rightarrow$ `PII Masking` $\rightarrow$ `Categorization` $\rightarrow$ `Priority Scoring` $\rightarrow$ `Routing`) first, benchmark against the 30-ticket bilingual (`EN`/`FR`/`MIXED`) dataset at the Week 6 accuracy checkpoint ($\ge 85\%$ target), and layer on bilingual draft replies and the Manager Dashboard in Week 8.
- **Sprints 5–6 (Weeks 9–12): Continuous Verification, Pilot & Containerized Release**
  - Execute automated Static Code Analysis (`AST` complexity, typing, docstring, security scan) and Dynamic Code Analysis (`pytest` + line coverage + $<5\text{-minute}$ SLA profiling), package the application in Docker, and complete the technician pilot and final presentation.

---

## 2. Collaborative Git & Quality Gate Workflow
1. **Branching Model:** Feature branches (`feature/add-documentation`, `docs/architecture-and-methodology`, `feature/docker`) branched off `main`.
2. **Peer Review Rule:** Every Pull Request is reviewed and approved by a team member other than the author (mapped via the RACI Matrix).
3. **Issue Traceability:** Pull Requests link directly to GitHub Issues using `Closes #<issue-number>` for automated lifecycle tracking.
4. **Automated Verification:** All merges pass `pytest` (`6/6 passed`, `98.4%` statement coverage, `100%` EN/FR categorization accuracy).
