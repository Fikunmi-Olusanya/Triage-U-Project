# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk
## SEG 4105 — Term Project Phase 2 Complete Deliverable & Prototype Package

**Group Members:**
- **Fikunmi Olusanya** — Project Manager (PM)
- **Tyler Desmarais** — Technical Lead (TL)
- **Jean-Marc N'Guessan** — Data and AI Lead (DL)
- **Joshua Fong Suk Koon** — Quality and Documentation Lead (QL)

---

## 1. Where to Find the Phase 2 Reports & Documents (No Coding Needed)

All written deliverables, tables, and embedded diagrams are already exported as **PDF (`.pdf`)**, **Word (`.docx`)**, and **Markdown (`.md`)** inside the `deliverables/` folder:

1. **Master Combined Phase 2 Report (All 15 Sections in 1 Document):**
   - `deliverables/TriageU_Phase2_Master_Specifications.pdf` (35 pages)
   - `deliverables/TriageU_Phase2_Master_Specifications.docx` (Editable Word document)
2. **Individual Deliverable Files (Separated like Phase 1):**
   - Located in `deliverables/individual_deliverables/`:
     - `D01_TriageU_Scope_Methodology_and_Project_Charter.pdf` / `.docx`
     - `D02_TriageU_RACI_Matrix_and_Project_Network_Diagram.pdf` / `.docx`
     - `D03_TriageU_Data_Flow_Diagrams_Context_and_Level0.pdf` / `.docx`
     - `D04_TriageU_Lessons_Learned_and_Communication_Plan.pdf` / `.docx`
     - `D05_TriageU_Budget_Estimate_and_Reserves_Report.pdf` / `.docx`
     - `D06_TriageU_Risk_Analysis_Portfolio_and_Monte_Carlo.pdf` / `.docx`
     - `D07_TriageU_Testing_Reports_Static_and_Dynamic_Analysis.pdf` / `.docx`
     - `D08_TriageU_ETL_ERD_Data_Dictionary_and_ELT_Pipeline.pdf` / `.docx`
     - `D09_TriageU_Modeling_and_Versioning_Tools.pdf` / `.docx`
3. **High-Resolution Diagrams & Charts (`.png`):**
   - Located in `diagrams/` (`01_context_dfd.png` through `09_monte_carlo_cost_tornado.png`).

---

## 2. How Group Members Can Run the Code & Web App on Their Laptops

### Option A: One-Click Windows Launcher
If you are on Windows with Python 3.10+ installed, simply double-click:
```text
start_triageu.bat
```
It will automatically install any missing packages, launch the Flask web server, and open **`http://127.0.0.1:5000`** in your browser!

### Option B: Run from Terminal (Windows, Mac, or Linux)
Open a terminal inside this project folder and run:

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Start the Interactive Web App (`http://127.0.0.1:5000`):**
   ```bash
   python app.py
   ```
3. **Run the Step-by-Step Terminal Verification Demo:**
   ```bash
   python demo_cli.py
   ```
4. **Run the Automated Static & Dynamic Code Analysis (`pytest` + Coverage + AST Security Scan):**
   ```bash
   python run_code_analysis.py
   ```
5. **Re-run the 10,000-Trial PERT & Monte Carlo Simulation and Regenerate All 9 Diagrams:**
   ```bash
   python run_simulation_and_diagrams.py
   ```

---

## Documentation

- [System Components](docs/COMPONENTS.md): components, dependencies, and external interfaces
- [System Architecture](docs/ARCHITECTURE.md): architectural style, diagram, data flow, and key decisions
- [Development Methodology](docs/METHODOLOGY.md): SDLC, branching strategy, Definition of Done, and QA strategy
