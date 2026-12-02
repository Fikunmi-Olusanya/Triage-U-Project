# TriageU — Development Methodology (`METHODOLOGY.md`)

**Course:** SEG 4105 | **Lab 8 & Term Project Phase 2**

## 1. Software Development Life Cycle (SDLC): Iterative Agile-Scrum Hybrid (6 Two-Week Sprints)
TriageU follows an **Iterative Agile-Scrum Hybrid methodology** across our 12-week (60-working-day) schedule, combining upfront architectural governance with iterative vertical sprints for AI prompt calibration and bilingual accuracy testing:

- **Sprints 1–2 (Weeks 1–4): Upfront Architecture & Privacy Baseline**
  - Lock Project Scope Statement, Project Charter, RACI Matrix, Context & Level-0 DFDs, Relational ERD (`Schema-on-Write`), and JSON Staging Schema (`Schema-on-Read`).
- **Sprints 3–4 (Weeks 5–8): Vertical AI Pipeline & Bilingual Iteration**
  - Build core vertical slice (`Intake` $\rightarrow$ `PII Masking` $\rightarrow$ `Categorization` $\rightarrow$ `Priority Scoring` $\rightarrow$ `Routing`) first, benchmark against the 30-ticket bilingual (`EN`/`FR`/`MIXED`) dataset at the Week 6 accuracy checkpoint ($\ge 85\%$ target), and layer on bilingual draft replies and the Manager Dashboard in Week 8.
- **Sprints 5–6 (Weeks 9–12): Continuous Verification, Pilot & Containerized Release**
  - Execute automated Static Code Analysis (`AST` complexity, typing, docstring, security scan) and Dynamic Code Analysis (`pytest` + line coverage + $<5\text{-minute}$ SLA profiling), package the application in Docker, and complete the technician pilot and final presentation.

---

## 2. Branching Strategy & Quality Gate Workflow
1. **Branching Model:** Feature branches (`feature/add-documentation`, `docs/architecture-and-methodology`, `feature/docker`) branched off `main`.
2. **Peer Review Rule:** Every Pull Request is reviewed and approved by a team member other than the author (mapped via the RACI Matrix).
3. **Issue Traceability:** Pull Requests link directly to GitHub Issues using `Closes #<issue-number>` for automated lifecycle tracking.
4. **Automated Verification:** All merges pass `pytest` (`6/6 passed`, `100%` statement coverage (`99%` with branches), `100%` EN/FR categorization accuracy).
5. **Commit Convention:** New commits use [Conventional Commits](https://www.conventionalcommits.org/), written as `<type>: <description>` or `<type>(<scope>): <description>`:
   - `feat:` adds a feature, such as `feat(docker): add Dockerfile`.
   - `fix:` fixes a bug.
   - `docs:` changes documentation.

---

## 3. Definition of Done

A change is done when every item that applies to it is complete:

- [ ] It meets the requirements in its linked issue or lab task.
- [ ] New or changed behavior has tests, and the full `pytest` suite passes.
- [ ] Code changes have been checked with `python run_code_analysis.py`, with no high-severity security findings.
- [ ] Triage changes keep accuracy at or above 85% for each language group (`EN`, `FR`, and `MIXED`).
- [ ] No secrets or real personal data are committed, and triage still runs on masked text.
- [ ] Relevant documentation is updated, and its links and diagrams work on GitHub.
- [ ] Commits follow the commit convention, and the PR links its issue with `Closes #<issue-number>` when there is one.
- [ ] A team member other than the author has approved the PR, and all requested changes are resolved.
- [ ] The PR is merged into `main`, and its linked issue is closed.

---

## 4. Testing & QA Strategy

| Level | What is checked | Tool or method |
| :--- | :--- | :--- |
| **Unit tests** | PII masking, empty input, and language detection | `pytest` |
| **Triage rule tests** | Outages rank above angry single-user complaints, and out-of-domain tickets go to human review | `pytest` |
| **Integration test** | All 30 synthetic tickets pass through triage and SQLite storage, with at least 85% accuracy per language | `pytest` with a temporary database |
| **Static analysis** | Complexity, type hints, docstrings, line length, and selected security patterns | `run_code_analysis.py` (`ast` and source checks) |
| **Dynamic analysis** | Test results, statement coverage, processing time, and benchmark accuracy | `run_code_analysis.py` |
| **Manual checks** | Web form, dashboard, and documentation display | Browser and GitHub PR review |

- **When checks run:** The author runs the relevant checks locally before requesting a review. The repository does not have an automated CI pipeline yet.
- **How to run them:** `python run_code_analysis.py` runs the tests and both types of analysis. It also recreates `data/triageu.db` and updates `reports/code_analysis_results.json`, so save any local data first.
- **When a check fails:** The author fixes the problem on the same branch, reruns the checks, and requests another review. Bug fixes include a regression test when practical.
- **SLA test limits:** The 5-minute SLA test uses routing times from the synthetic data. Live routing time still needs to be measured during the pilot.
- **Accuracy limits:** Results from the 30 synthetic tickets may not represent real tickets, so accuracy must also be checked during the pilot.
