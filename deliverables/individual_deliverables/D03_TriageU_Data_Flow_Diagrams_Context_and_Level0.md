# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba
- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)
- **Date:** November 30, 2026

---

## 6. Data Flow Diagrams (Context & Level-0 DFD)

### 6.1 Context Data Flow Diagram (System Boundary)
The Context Diagram establishes the boundary between `Process 0: TriageU Ticket Triage System` and the 5 external entities (`Student / Staff`, `Ticket System`, `External LLM & AI Service`, `IT Technicians`, and `Help Desk Manager`).

![TriageU Context Data Flow Diagram](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/01_context_dfd.png)

### 6.2 Level-0 Data Flow Diagram (Decomposed System View)
The Level-0 DFD decomposes Process 0 into **7 internal processes (`1.0`–`7.0`)** and **4 persistent data stores (`D1`–`D4`)**, illustrating how personal data is isolated into `D2 | Encrypted PII Vault` *before* masked text is transmitted to the external LLM service.

![TriageU Level-0 Data Flow Diagram](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/02_level0_dfd.png)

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