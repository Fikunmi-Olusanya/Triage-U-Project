"""Exporter for TriageU Phase 2 Deliverables (DOCX, PDF, Markdown, and ZIP).

Generates:
1. Master Combined Phase 2 Report in DOCX, PDF, and Markdown:
   - TriageU_Phase2_Master_Specifications.docx
   - TriageU_Phase2_Master_Specifications.pdf
   - TriageU_Phase2_Master_Specifications.md
2. Individual Phase 2 Deliverable PDFs & DOCX files (matching Phase 1 structure):
   - D01_TriageU_Project_Scope_Methodology_Charter.pdf / .docx
   - D02_TriageU_RACI_Matrix_and_Network_Diagram.pdf / .docx
   - D03_TriageU_Data_Flow_Diagrams_Context_and_Level0.pdf / .docx
   - D04_TriageU_Lessons_Learned_and_Communication_Plan.pdf / .docx
   - D05_TriageU_Budget_Estimate_and_Reserves_Report.pdf / .docx
   - D06_TriageU_Risk_Analysis_Portfolio_and_Monte_Carlo.pdf / .docx
   - D07_TriageU_Testing_Reports_Static_and_Dynamic_Analysis.pdf / .docx
   - D08_TriageU_ETL_ERD_Data_Dictionary_and_ELT_Pipeline.pdf / .docx
   - D09_TriageU_Modeling_and_Versioning_Tools.pdf / .docx
3. Complete submission archive:
   - SEG_4105_Phase2_TriageU_Deliverables.zip
"""

import re
import shutil
import zipfile
from pathlib import Path
from typing import List, Tuple

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
ARTIFACT_MD = Path(
    "C:/Users/Olufi/.gemini/antigravity/brain/b0389a87-ce4a-4bf1-adf5-a435d6752d4c/TriageU_Phase2_Complete_Specifications.md"
)
DIAG_DIR = ROOT / "diagrams"
OUT_DIR = ROOT / "deliverables"
INDIV_DIR = OUT_DIR / "individual_deliverables"
OUT_DIR.mkdir(parents=True, exist_ok=True)
INDIV_DIR.mkdir(parents=True, exist_ok=True)


def clean_md_text(text: str) -> str:
    """Clean markdown formatting tokens and LaTeX symbols for plain DOCX/PDF rendering."""
    t = text.strip()
    t = t.replace(r"\$", "$")
    t = t.replace(r"\%", "%").replace(r"\~", "~")
    t = t.replace(r"\approx", "≈").replace(r"\in", "in").replace(r"\cdot", "·")
    t = t.replace(r"\qquad", "   ").replace(r"\max", "max").replace(r"\;", " ")
    t = t.replace(r"\ge", ">=").replace(r"\le", "<=").replace(r"\times", "x")
    t = t.replace(r"\rightarrow", "->").replace(r"\leftrightarrow", "<->")
    t = t.replace(r"\mu_{\text{PERT}}", "Mean_PERT").replace(r"\sigma_{\text{PERT}}", "SD_PERT")
    t = t.replace(r"\mu", "mean").replace(r"\sigma^2", "var").replace(r"\sigma", "sd")
    t = re.sub(r"\\mathbf\{([^}]*)\}", r"\1", t)
    t = re.sub(r"\\text\{([^}]*)\}", r"\1", t)
    t = re.sub(r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1 / \2)", t)
    t = t.replace("$$", "").replace("$", "")
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    return t


def parse_markdown_blocks(md_content: str) -> List[Tuple[str, object]]:
    """Parse Markdown into structured blocks: ('h1'|'h2'|'h3'|'h4'|'p'|'bullet'|'code'|'table'|'img', payload)."""
    lines = md_content.splitlines()
    blocks: List[Tuple[str, object]] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Image block
        img_match = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if img_match:
            caption = img_match.group(1)
            raw_path = img_match.group(2)
            fname = Path(raw_path).name
            local_img = DIAG_DIR / fname
            blocks.append(("img", (caption, local_img)))
            i += 1
            continue

        # Code block
        if stripped.startswith("```"):
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            blocks.append(("code", "\n".join(code_lines)))
            continue

        # Table block
        if stripped.startswith("|") and stripped.endswith("|"):
            table_rows: List[List[str]] = []
            while i < n and lines[i].strip().startswith("|"):
                row_str = lines[i].strip().strip("|")
                cells = [clean_md_text(c) for c in row_str.split("|")]
                # Skip separator row like | :--- | :---: |
                if not all(re.match(r"^[:\-]+$", c.replace(" ", "")) for c in cells if c):
                    table_rows.append(cells)
                i += 1
            if table_rows:
                blocks.append(("table", table_rows))
            continue

        # Headings
        if stripped.startswith("# "):
            blocks.append(("h1", clean_md_text(stripped[2:])))
            i += 1
            continue
        if stripped.startswith("## "):
            blocks.append(("h2", clean_md_text(stripped[3:])))
            i += 1
            continue
        if stripped.startswith("### "):
            blocks.append(("h3", clean_md_text(stripped[4:])))
            i += 1
            continue
        if stripped.startswith("#### "):
            blocks.append(("h4", clean_md_text(stripped[5:])))
            i += 1
            continue

        # Alert or blockquote
        if stripped.startswith(">"):
            txt = clean_md_text(stripped.lstrip("> ").replace("[!IMPORTANT]", "IMPORTANT:").replace("[!NOTE]", "NOTE:"))
            if txt:
                blocks.append(("p", txt))
            i += 1
            continue

        # Bullet or numbered list
        if re.match(r"^(\-|\*|\d+\.)\s+", stripped):
            blocks.append(("bullet", clean_md_text(re.sub(r"^(\-|\*|\d+\.)\s+", "", stripped))))
            i += 1
            continue

        # Formula or paragraph
        blocks.append(("p", clean_md_text(stripped)))
        i += 1

    return blocks


def export_to_docx(blocks: List[Tuple[str, object]], out_path: Path, doc_title: str) -> None:
    """Render parsed blocks into a formatted Word (.docx) document."""
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)

    for btype, payload in blocks:
        if btype == "h1":
            h = doc.add_heading(str(payload), level=1)
            for run in h.runs:
                run.font.color.rgb = RGBColor(15, 23, 42)
        elif btype == "h2":
            h = doc.add_heading(str(payload), level=2)
            for run in h.runs:
                run.font.color.rgb = RGBColor(30, 64, 175)
        elif btype == "h3":
            h = doc.add_heading(str(payload), level=3)
            for run in h.runs:
                run.font.color.rgb = RGBColor(15, 23, 42)
        elif btype == "h4":
            h = doc.add_heading(str(payload), level=4)
        elif btype == "p":
            p = doc.add_paragraph(str(payload))
            p.paragraph_format.space_after = Pt(5)
        elif btype == "bullet":
            p = doc.add_paragraph(str(payload), style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
        elif btype == "code":
            p = doc.add_paragraph()
            run = p.add_run(str(payload))
            run.font.name = "Consolas"
            run.font.size = Pt(8.5)
            p.paragraph_format.space_after = Pt(6)
        elif btype == "img":
            caption, img_path = payload  # type: ignore[misc]
            if Path(img_path).exists():
                doc.add_picture(str(img_path), width=Inches(6.6))
                cap_p = doc.add_paragraph(f"Figure: {caption}")
                cap_p.runs[0].italic = True
                cap_p.runs[0].font.size = Pt(9)
        elif btype == "table":
            rows: List[List[str]] = payload  # type: ignore[assignment]
            if not rows:
                continue
            num_cols = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=num_cols)
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for r_idx, r_data in enumerate(rows):
                for c_idx in range(num_cols):
                    val = r_data[c_idx] if c_idx < len(r_data) else ""
                    cell = table.cell(r_idx, c_idx)
                    cell.text = val
                    for p in cell.paragraphs:
                        for run in p.runs:
                            run.font.size = Pt(8.5)
                            if r_idx == 0:
                                run.bold = True
            doc.add_paragraph()

    doc.save(str(out_path))


class TriageUPDF(FPDF):
    """Custom FPDF class with header and footer matching Phase 1 academic styling."""

    def __init__(self, header_title: str) -> None:
        super().__init__(orientation="P", unit="mm", format="Letter")
        self.header_title = header_title
        self.set_auto_page_break(auto=True, margin=16)
        self.add_font("Segoe", "", "C:/Windows/Fonts/segoeui.ttf")
        self.add_font("Segoe", "B", "C:/Windows/Fonts/segoeuib.ttf")
        self.add_font("Consolas", "", "C:/Windows/Fonts/consola.ttf")

    def header(self) -> None:
        self.set_font("Segoe", "B", 8.5)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, f"SEG 4105 | TriageU Phase 2 Specifications — {self.header_title}", align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(203, 213, 225)
        self.line(14, self.get_y(), 202, self.get_y())
        self.ln(3)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Segoe", "", 8.5)
        self.set_text_color(100, 116, 139)
        self.cell(
            0,
            6,
            f"Group: F. Olusanya, T. Desmarais, J.-M. N'Guessan, J. Fong Suk Koon | Page {self.page_no()}",
            align="C",
        )


def export_to_pdf(blocks: List[Tuple[str, object]], out_path: Path, header_title: str) -> None:
    """Render parsed blocks into a formatted PDF document with embedded diagrams and tables."""
    pdf = TriageUPDF(header_title=header_title)
    pdf.set_margins(14, 14, 14)
    pdf.add_page()
    usable_w = 186.0

    for btype, payload in blocks:
        if btype == "h1":
            pdf.ln(3)
            pdf.set_font("Segoe", "B", 15)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(usable_w, 7.5, str(payload), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
        elif btype == "h2":
            pdf.ln(3)
            pdf.set_font("Segoe", "B", 12.5)
            pdf.set_text_color(30, 64, 175)
            pdf.multi_cell(usable_w, 6.5, str(payload), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1.5)
        elif btype == "h3":
            pdf.ln(2)
            pdf.set_font("Segoe", "B", 11)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(usable_w, 6, str(payload), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif btype == "h4":
            pdf.ln(1.5)
            pdf.set_font("Segoe", "B", 10)
            pdf.set_text_color(51, 65, 85)
            pdf.multi_cell(usable_w, 5.5, str(payload), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif btype == "p":
            pdf.set_font("Segoe", "", 9.5)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(usable_w, 5, str(payload), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1.5)
        elif btype == "bullet":
            pdf.set_font("Segoe", "", 9.5)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(usable_w, 5, f"  •  {payload}", new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        elif btype == "code":
            pdf.set_font("Consolas", "", 7.8)
            pdf.set_fill_color(241, 245, 249)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(usable_w, 4.2, str(payload), fill=True, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
        elif btype == "img":
            caption, img_path = payload  # type: ignore[misc]
            if Path(img_path).exists():
                if pdf.get_y() > 175:
                    pdf.add_page()
                pdf.ln(2)
                pdf.image(str(img_path), x=15, w=185)
                pdf.set_font("Segoe", "B", 8.5)
                pdf.set_text_color(71, 85, 105)
                pdf.multi_cell(usable_w, 5, f"Figure: {caption}", align="C", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(2)
        elif btype == "table":
            rows: List[List[str]] = payload  # type: ignore[assignment]
            if not rows:
                continue
            num_cols = max(len(r) for r in rows)
            font_sz = 7.0 if num_cols >= 10 else (7.8 if num_cols >= 7 else 8.5)
            pdf.set_font("Segoe", "", font_sz)
            with pdf.table(
                width=int(usable_w),
                text_align="LEFT",
                line_height=4.3,
                padding=1.2,
                borders_layout="ALL",
            ) as table:
                for r_idx, r_data in enumerate(rows):
                    row = table.row()
                    if r_idx == 0:
                        pdf.set_font("Segoe", "B", font_sz)
                        pdf.set_fill_color(226, 232, 240)
                    else:
                        pdf.set_font("Segoe", "", font_sz)
                        pdf.set_fill_color(255, 255, 255)
                    for c_idx in range(num_cols):
                        val = r_data[c_idx] if c_idx < len(r_data) else ""
                        row.cell(val)
            pdf.ln(2.5)

    pdf.output(str(out_path))


def split_sections_by_number(md_text: str) -> dict[int, str]:
    """Extract numbered H2 sections (## 1. ... through ## 15. ...) from the Master Markdown."""
    pattern = re.compile(r"(^##\s+(\d+)\.\s+.*$)", re.MULTILINE)
    matches = list(pattern.finditer(md_text))
    sections: dict[int, str] = {}
    for idx, m in enumerate(matches):
        sec_num = int(m.group(2))
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(md_text)
        sections[sec_num] = md_text[start:end].strip()
    return sections


def main() -> None:
    """Export Master and Individual Phase 2 Deliverables and build the submission ZIP."""
    md_content = ARTIFACT_MD.read_text(encoding="utf-8")

    # Save Master Markdown in deliverables folder
    master_md_path = OUT_DIR / "TriageU_Phase2_Master_Specifications.md"
    master_md_path.write_text(md_content, encoding="utf-8")

    # Export Master DOCX and PDF
    master_blocks = parse_markdown_blocks(md_content)
    export_to_docx(master_blocks, OUT_DIR / "TriageU_Phase2_Master_Specifications.docx", "Master Phase 2 Specifications")
    export_to_pdf(master_blocks, OUT_DIR / "TriageU_Phase2_Master_Specifications.pdf", "Master Phase 2 Portfolio")

    # Also generate Individual Deliverable Packages matching Phase 1 style
    header_block = (
        "# TriageU: AI-Assisted Ticket Triage for a University IT Help Desk\n"
        "- **Course:** SEG 4105 | **Instructor:** Khalil Abuosba\n"
        "- **Group Members:** Fikunmi Olusanya (PM), Tyler Desmarais (TL), Jean-Marc N'Guessan (DL), Joshua Fong Suk Koon (QL)\n"
        "- **Date:** November 30, 2026\n\n---\n\n"
    )
    sec_map = split_sections_by_number(md_content)

    individual_specs = [
        ("D01_TriageU_Scope_Methodology_and_Project_Charter", "Scope, Methodology & Charter", [1, 2, 3]),
        ("D02_TriageU_RACI_Matrix_and_Project_Network_Diagram", "RACI Matrix & Network Diagram", [4, 5]),
        ("D03_TriageU_Data_Flow_Diagrams_Context_and_Level0", "Context & Level-0 DFDs", [6]),
        ("D04_TriageU_Lessons_Learned_and_Communication_Plan", "Lessons Learned & Comm Plan", [7, 8]),
        ("D05_TriageU_Budget_Estimate_and_Reserves_Report", "Budget Baseline & Reserves", [9]),
        ("D06_TriageU_Risk_Analysis_Portfolio_and_Monte_Carlo", "Risk Portfolio & Monte Carlo", [10, 14]),
        ("D07_TriageU_Testing_Reports_Static_and_Dynamic_Analysis", "Static & Dynamic Code Analysis", [11]),
        ("D08_TriageU_ETL_ERD_Data_Dictionary_and_ELT_Pipeline", "ETL (ERD/Dict) & ELT Pipeline", [12, 13]),
        ("D09_TriageU_Modeling_and_Versioning_Tools", "Modeling & Versioning Tools", [15]),
    ]

    for base_name, short_title, sec_nums in individual_specs:
        combined_md = header_block + "\n\n---\n\n".join(sec_map[s] for s in sec_nums if s in sec_map)
        (INDIV_DIR / f"{base_name}.md").write_text(combined_md, encoding="utf-8")
        blocks = parse_markdown_blocks(combined_md)
        export_to_docx(blocks, INDIV_DIR / f"{base_name}.docx", short_title)
        export_to_pdf(blocks, INDIV_DIR / f"{base_name}.pdf", short_title)

    # Create clean ZIP archive of all Phase 2 deliverables, diagrams, SQL, reports, and prototype source code
    zip_path = ROOT / "SEG_4105_Phase2_TriageU_Deliverables.zip"
    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder_name in ["deliverables", "diagrams", "sql", "reports", "src", "tests", "data"]:
            folder = ROOT / folder_name
            for f in sorted(folder.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    zf.write(f, f.relative_to(ROOT).as_posix())
        for top_script in [
            "README.md",
            "requirements.txt",
            "start_triageu.bat",
            "app.py",
            "demo_cli.py",
            "run_code_analysis.py",
            "run_simulation_and_diagrams.py",
            "export_deliverables.py",
        ]:
            f = ROOT / top_script
            if f.exists():
                zf.write(f, f.name)

    # Also copy the Master PDF and DOCX into the artifact folder for quick access
    shutil.copy2(
        OUT_DIR / "TriageU_Phase2_Master_Specifications.pdf",
        ARTIFACT_MD.parent / "TriageU_Phase2_Master_Specifications.pdf",
    )
    shutil.copy2(
        OUT_DIR / "TriageU_Phase2_Master_Specifications.docx",
        ARTIFACT_MD.parent / "TriageU_Phase2_Master_Specifications.docx",
    )
    print(f"Successfully exported all DOCX, PDF, and ZIP deliverables to: {OUT_DIR}")
    print(f"Submission ZIP created at: {zip_path} ({zip_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
