# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

---

## 10. Risk Analysis Portfolio

### 10.1 Risk Breakdown Structure (RBS)
The Risk Breakdown Structure organizes all 14 project risks (`R1`–`R14`) into five Level-1 risk domains (`1.0 Technical & AI`, `2.0 Security & Data`, `3.0 Schedule & Scope`, `4.0 Infrastructure & Budget`, and `5.0 Organizational`).

![TriageU Risk Breakdown Structure](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/04_risk_breakdown_structure.png)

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

![TriageU Risk Severity Matrix](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/05_risk_severity_matrix.png)

---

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
![TriageU PERT and Monte Carlo Schedule Simulation](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/08_monte_carlo_schedule.png)

- **Key Schedule Findings:**
  - Because pessimistic tails ($P$) on AI prompt tuning (`Act E`: up to 9d) and integration testing (`Act J`: up to 14d) are right-skewed, the **unmitigated PERT mean duration is 62.44 working days** ($\sigma = 2.52\text{ days}$), with **P50 = 62.36 days**, **P80 = 64.54 days**, **P85 = 65.06 days**, and **P95 = 66.72 days**.
  - The AI/Data branch (`C -> E -> F -> H`) dominates the critical path in **87.0% of all simulated trials**, while the Technical/UI branch (`D -> G -> I`) becomes critical in only **13.0% of trials**.
  - **Actionable Schedule Control:** To raise on-time 60-day (12-week) completion probability from 16.9% to **>85%**, the team utilizes the **+2 to +5 days of buffer** built into Risk `R6` mitigation (trimming non-essential dashboard visual polish in Week 8 and shifting TL capacity to assist with Week 9–10 integration testing `Activity J`, which has the highest tornado sensitivity correlation at $r = +0.526$).

### 14.4 Cost & Reserve Adequacy Simulation Results (10,000 Trials)
![TriageU Monte Carlo Production Cost and Tornado Simulation](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/09_monte_carlo_cost_tornado.png)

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