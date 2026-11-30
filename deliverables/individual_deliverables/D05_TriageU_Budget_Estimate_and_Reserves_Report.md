# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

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