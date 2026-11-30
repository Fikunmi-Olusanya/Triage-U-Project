# SEG 4105 — Lab 8 Report: Git Collaboration, Documentation & Dockerization
## Project: TriageU (Term Project Phase 2)

- **GitHub Repository URL:** https://github.com/Fikunmi-Olusanya/Triage-U-Project
- **Git Clone URL:** `https://github.com/Fikunmi-Olusanya/Triage-U-Project.git`
- **Group Members & Lab 8 Role Split:**
  - **Person A (Fikunmi Olusanya — PM):** Part 1 (Steps 1–2: GitHub Repo Creation, `git init`, `.gitignore`, Initial Commit & Push, Collaborator Invites, Final Report Compilation)
  - **Person B (Tyler Desmarais — TL):** Part 2 (Steps 3–5: `feature/add-documentation` branch with `README.md`, PR #1 & Merge, Issue #1 Creation, Peer PR Reviews)
  - **Person C (Jean-Marc N'Guessan — DL):** Part 3 (Steps 6–10: `docs/architecture-and-methodology` branch, `COMPONENTS.md` & `ARCHITECTURE.md` with Mermaid diagram, PR with `Closes #1`)
  - **Person D (Joshua Fong Suk Koon — QL):** Part 4 (Steps 11–12: `METHODOLOGY.md` pushed to C's docs branch, `feature/docker` branch with `.dockerignore` & `Dockerfile`, Docker Hub build/test/tag/push, Dockerfile PR)

---

# Part 1: Repository Setup & Initial Push (Person A — Fikunmi Olusanya)

## Step 1: Create the GitHub Repository (`Triage-U-Project`)
1. Logged into GitHub (`Fikunmi-Olusanya`) and navigated to `https://github.com/new`.
2. Created a new public repository named **`Triage-U-Project`** (*"TriageU: AI-Assisted Ticket Triage for a University IT Help Desk (SEG 4105)"*) without auto-generating a `README.md` or `.gitignore` on GitHub so the local Phase 2 repository could be pushed cleanly as the root commit.

### Verification Screenshot 1 — Empty GitHub Repository Page (Before Push)
![GitHub Repository Created Before Push](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/01_github_repo_created_before_push.png)

---

## Step 2: Initialize Local Git Repository, Add `.gitignore`, Commit, and Push to `main`

### 2.1 `.gitignore` Configuration
Created `.gitignore` in the local project root (`C:\Users\Olufi\.gemini\antigravity\scratch\TriageU_Phase2\.gitignore`) to exclude Python bytecode caches (`__pycache__/`), test caches (`.pytest_cache/`), virtual environments (`.venv/`), and `.env` secrets:

```gitignore
# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Pytest & Coverage caches
.pytest_cache/
.coverage
htmlcov/
.mypy_cache/

# Virtual environments
.venv/
venv/
ENV/
env/

# Environment variables & secrets (FERPA / Risk R1 protection)
.env
*.key
*.pem

# OS & Editor metadata
.DS_Store
Thumbs.db
.vscode/
.idea/
```

### 2.2 Git Commands Executed
```powershell
cd C:\Users\Olufi\.gemini\antigravity\scratch\TriageU_Phase2
git init
git branch -M main
git status --short
git add .
git commit -m "Initial commit: TriageU Phase 2 project setup and .gitignore"
git remote add origin https://github.com/Fikunmi-Olusanya/Triage-U-Project.git
git remote -v
git push -u origin main
git status -sb
git log --oneline -n 1
```

### Verification Screenshot 2 — Terminal Git Commands & Push Output
![Git Init Commit and Push Terminal Output](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/02_git_commands_terminal_screenshot.png)

---

## Step 3: Verify Populated GitHub Repository After Push & Add Collaborators
1. Refreshed `https://github.com/Fikunmi-Olusanya/Triage-U-Project` to confirm commit `5fc8fef` (*"Initial commit: TriageU Phase 2 project setup and .gitignore"*) and all 58 project files (`src/triageu/`, `tests/`, `sql/`, `data/`, `diagrams/`, `deliverables/`, `app.py`, `requirements.txt`, `.gitignore`) are live on the `main` branch.
2. Navigated to **Settings → Collaborators** (`https://github.com/Fikunmi-Olusanya/Triage-U-Project/settings/access`) and invited Persons B, C, and D so they can clone and push their feature branches in parallel.

### Verification Screenshot 3 — GitHub Repository Page After Push (`main` branch, Commit `5fc8fef`)
![GitHub Repository Page After Push](/C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/03_github_repo_after_push.png)

---

# Part 2–4: Ready-to-Run Instructions & Pre-Written Files for Persons B, C, and D

> [!TIP]
> All the files your teammates need (`README.md`, `COMPONENTS.md`, `ARCHITECTURE.md`, `METHODOLOGY.md`, `.dockerignore`, and `Dockerfile`) are already pre-written and saved on your laptop inside:
> `C:\Users\Olufi\.gemini\antigravity\scratch\TriageU_Phase2\lab8_teammate_files\`
> You can send those 6 files to your teammates on Discord/Teams so they only need to run the commands below and take their screenshots!

---

## Instructions for Person B (Part 2, Steps 3–5: Collaboration Workflow)
1. **Clone the repository and create the `feature/add-documentation` branch:**
   ```bash
   git clone https://github.com/Fikunmi-Olusanya/Triage-U-Project.git
   cd Triage-U-Project
   git checkout -b feature/add-documentation
   ```
2. **Copy the pre-written `README.md` into the repo root, commit, and push:**
   ```bash
   git add README.md
   git commit -m "docs: add project README with setup and Phase 2 overview"
   git push -u origin feature/add-documentation
   ```
   *(Take a screenshot of the terminal output!)*
3. **Open Pull Request #1 on GitHub** (`feature/add-documentation` $\rightarrow$ `main`), merge it, and **take a screenshot of the Merged PR badge**.
4. **Pull the updated `main` branch locally:**
   ```bash
   git checkout main
   git pull origin main
   ```
   *(Take a screenshot of the `git pull` terminal output!)*
5. **Create Issue #1 on GitHub** (`https://github.com/Fikunmi-Olusanya/Triage-U-Project/issues/new`):
   - **Title:** `Add system architecture, components, and development methodology documentation`
   - **Description:** `Document TriageU's COMPONENTS.md, ARCHITECTURE.md (with Mermaid diagram), and METHODOLOGY.md for Phase 2.`
   - *(Tell Person C once Issue #1 is created so Person C's PR can reference `Closes #1`!)*
6. **Review and approve Person C's and Person D's Pull Requests** on GitHub.

---

## Instructions for Person C (Part 3, Steps 6–10: Architecture & Components Documentation)
1. **Clone the repository and create the `docs/architecture-and-methodology` branch:**
   ```bash
   git clone https://github.com/Fikunmi-Olusanya/Triage-U-Project.git
   cd Triage-U-Project
   git checkout -b docs/architecture-and-methodology
   ```
2. **Place the pre-written `COMPONENTS.md` and `ARCHITECTURE.md` (which includes the Mermaid diagram) in the root folder, commit, and push:**
   ```bash
   git add COMPONENTS.md ARCHITECTURE.md
   git commit -m "docs: add COMPONENTS.md and ARCHITECTURE.md with Mermaid diagram"
   git push -u origin docs/architecture-and-methodology
   ```
   *(Take a screenshot of your terminal output!)*
3. **Wait for Person D to push `METHODOLOGY.md` to your `docs/architecture-and-methodology` branch** and for **Person B to create Issue #1**.
4. **Open a Pull Request on GitHub** (`docs/architecture-and-methodology` $\rightarrow$ `main`) with **`Closes #1`** in the PR description, have Person B review/approve it, and merge it!
   *(Take screenshots of the Merged PR with `Closes #1` and the automatically Closed Issue #1!)*

---

## Instructions for Person D (Part 4, Steps 11–12: `METHODOLOGY.md` + Docker Hub)
1. **Part A — Push `METHODOLOGY.md` to Person C's `docs/architecture-and-methodology` branch:**
   ```bash
   git clone https://github.com/Fikunmi-Olusanya/Triage-U-Project.git
   cd Triage-U-Project
   git fetch origin
   git checkout -b docs/architecture-and-methodology origin/docs/architecture-and-methodology
   # Copy pre-written METHODOLOGY.md into the folder
   git add METHODOLOGY.md
   git commit -m "docs: add Agile-Scrum hybrid METHODOLOGY.md"
   git push origin docs/architecture-and-methodology
   ```
   *(Take a screenshot of pushing `METHODOLOGY.md` to the shared docs branch!)*
2. **Part B — Create `feature/docker` branch, add `.dockerignore` and `Dockerfile`, build, test, tag, and push to Docker Hub:**
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feature/docker
   # Copy pre-written .dockerignore and Dockerfile into the folder
   docker build -t <your-dockerhub-username>/triageu:1.0.0 -t <your-dockerhub-username>/triageu:latest .
   docker run -d -p 5000:5000 --name triageu-test <your-dockerhub-username>/triageu:1.0.0
   curl http://localhost:5000
   docker stop triageu-test && docker rm triageu-test
   docker push <your-dockerhub-username>/triageu:1.0.0
   docker push <your-dockerhub-username>/triageu:latest
   ```
   *(Take screenshots of `docker build`, `docker run` / verification test, `docker push`, and the Docker Hub page showing both `1.0.0` and `latest` tags!)*
3. **Part C — Commit `.dockerignore` and `Dockerfile` and open a PR into `main`:**
   ```bash
   git add .dockerignore Dockerfile
   git commit -m "feat(docker): add Dockerfile and .dockerignore for TriageU containerization"
   git push -u origin feature/docker
   ```
   *(Open the PR on GitHub, have Person B approve it, merge it into `main`, and screenshot the merged PR!)*
