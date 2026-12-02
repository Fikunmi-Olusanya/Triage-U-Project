# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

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
