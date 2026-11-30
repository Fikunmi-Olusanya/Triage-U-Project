"""PERT & Monte Carlo Risk Simulation + High-Resolution Diagram Generator.

Executes 10,000 Monte Carlo trials for TriageU Schedule (12-week / 60-working-day
plan) and Production Budget ($13,000 base / $14,300 baseline / $15,730 total)
using Beta-PERT distributions, saves simulation metrics to JSON, and generates
9 publication-grade PNG diagrams for embedding in DOCX, PDF, and Markdown reports.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DIAG_DIR = ROOT / "diagrams"
REPORTS_DIR = ROOT / "reports"
DIAG_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load Arial/Segoe UI font on Windows with graceful fallback."""
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def draw_rounded_box(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int, int, int],
    fill: str,
    outline: str,
    title: str,
    subtitle: str = "",
    radius: int = 12,
    title_color: str = "#0F172A",
    sub_color: str = "#334155",
    width: int = 2,
    title_size: int = 15,
    sub_size: int = 12,
) -> None:
    """Draw a rounded rectangle with centered multi-line title and subtitle."""
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    x1, y1, x2, y2 = xy
    cx = (x1 + x2) // 2
    cy = (y1 + y2) // 2
    f_title = get_font(title_size, bold=True)
    f_sub = get_font(sub_size, bold=False)

    if subtitle:
        tb = draw.multiline_textbbox((0, 0), title, font=f_title, align="center")
        sb = draw.multiline_textbbox((0, 0), subtitle, font=f_sub, align="center")
        th = tb[3] - tb[1]
        sh = sb[3] - sb[1]
        gap = 6
        total_h = th + gap + sh
        top_y = cy - total_h // 2
        draw.multiline_text((cx, top_y + th // 2), title, fill=title_color, font=f_title, anchor="mm", align="center")
        draw.multiline_text((cx, top_y + th + gap + sh // 2), subtitle, fill=sub_color, font=f_sub, anchor="mm", align="center")
    else:
        draw.multiline_text((cx, cy), title, fill=title_color, font=f_title, anchor="mm", align="center")


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[int, int],
    p2: Tuple[int, int],
    label: str = "",
    color: str = "#334155",
    width: int = 2,
    label_offset: Tuple[int, int] = (0, -12),
) -> None:
    """Draw a directed arrow from p1 to p2 with an optional mid-point text label."""
    draw.line([p1, p2], fill=color, width=width)
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    length = max((dx * dx + dy * dy) ** 0.5, 1.0)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    head_len = 11
    head_w = 5
    b1 = (int(p2[0] - ux * head_len + px * head_w), int(p2[1] - uy * head_len + py * head_w))
    b2 = (int(p2[0] - ux * head_len - px * head_w), int(p2[1] - uy * head_len - py * head_w))
    draw.polygon([p2, b1, b2], fill=color)

    if label:
        mx = (p1[0] + p2[0]) // 2 + label_offset[0]
        my = (p1[1] + p2[1]) // 2 + label_offset[1]
        f_lbl = get_font(12, bold=True)
        bbox = draw.textbbox((mx, my), label, font=f_lbl, anchor="mm")
        pad = 3
        draw.rectangle(
            (bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad),
            fill="#FFFFFF",
        )
        draw.text((mx, my), label, fill="#1E293B", font=f_lbl, anchor="mm")


def sample_beta_pert(
    rng: np.random.Generator, o: float, m: float, p: float, size: int, lambd: float = 4.0
) -> np.ndarray:
    """Sample from a Beta-PERT distribution given Optimistic, Most Likely, Pessimistic."""
    if p <= o:
        return np.full(size, m)
    mean = (o + lambd * m + p) / (lambd + 2.0)
    if abs(mean - m) < 1e-9:
        alpha = (lambd / 2.0) + 1.0
    else:
        alpha = ((mean - o) * (2.0 * m - o - p)) / ((m - mean) * (p - o))
    alpha = max(alpha, 1.01)
    beta = alpha * (p - mean) / max(mean - o, 1e-6)
    beta = max(beta, 1.01)
    samples = rng.beta(alpha, beta, size=size)
    return o + samples * (p - o)


def run_pert_monte_carlo_simulations() -> Dict[str, Any]:
    """Run 10,000-trial PERT & Monte Carlo schedule and cost simulations."""
    rng = np.random.default_rng(4105)
    n_trials = 10000

    # 12-Week Schedule broken into Project Network Diagram Activities (in working days; 12 weeks = 60 days)
    # Schedule path structure:
    # A (Req & Analysis, Wk 1-2: 10d) -> B (System Design, Wk 3-4: 10d)
    # After B, parallel branches in Weeks 5-8 (20d nominal):
    # Branch 1 (AI/Data): C (Dataset & PII Masking, Wk 5) ->E (LLM Categorization, Wk 6) -> F (Priority & Sentiment, Wk 7) -> H (Draft Replies, Wk 8)
    # Branch 2 (Tech/UI): D (Ticket Intake & DB, Wk 5-6) -> G (Routing Logic, Wk 7) -> I (Manager Dashboard, Wk 8)
    # Merge at J (Integration & Testing, Wk 9-10: 10d) -> K (Pilot & User Guide, Wk 11: 5d) -> L (Final Report & Demo, Wk 12: 5d)
    tasks = [
        {"id": "A", "name": "Requirements & Process Analysis", "pred": [], "O": 8.0, "M": 10.0, "P": 13.0},
        {"id": "B", "name": "System Architecture & Data Design", "pred": ["A"], "O": 8.0, "M": 10.0, "P": 14.0},
        {"id": "C", "name": "Bilingual Dataset & PII Masker", "pred": ["B"], "O": 4.0, "M": 5.0, "P": 8.0},
        {"id": "D", "name": "Ticket Intake & SQLite DB Layer", "pred": ["B"], "O": 7.0, "M": 9.0, "P": 12.0},
        {"id": "E", "name": "LLM Categorization & Prompt Tuning", "pred": ["C"], "O": 4.0, "M": 5.0, "P": 9.0},
        {"id": "F", "name": "Impact/Urgency & Sentiment Scoring", "pred": ["E"], "O": 4.0, "M": 5.0, "P": 8.0},
        {"id": "G", "name": "Routing Logic & Technician Queues", "pred": ["D"], "O": 3.0, "M": 5.0, "P": 7.0},
        {"id": "H", "name": "Bilingual Draft Reply Engine", "pred": ["F"], "O": 4.0, "M": 5.0, "P": 8.0},
        {"id": "I", "name": "Manager Analytics Dashboard", "pred": ["G"], "O": 3.0, "M": 5.0, "P": 7.0},
        {"id": "J", "name": "Testing & Accuracy Verification", "pred": ["H", "I"], "O": 7.0, "M": 10.0, "P": 14.0},
        {"id": "K", "name": "Pilot Evaluation & User Guide", "pred": ["J"], "O": 4.0, "M": 5.0, "P": 7.0},
        {"id": "L", "name": "Final Report & Presentation", "pred": ["K"], "O": 4.0, "M": 5.0, "P": 6.0},
    ]

    # Sample task durations across 10,000 trials
    task_samples: Dict[str, np.ndarray] = {}
    pert_table: List[Dict[str, Any]] = []
    for t in tasks:
        o, m, p = t["O"], t["M"], t["P"]
        pert_mean = round((o + 4.0 * m + p) / 6.0, 2)
        pert_sd = round((p - o) / 6.0, 2)
        pert_var = round(pert_sd**2, 3)
        task_samples[t["id"]] = sample_beta_pert(rng, o, m, p, n_trials)
        pert_table.append(
            {
                **t,
                "pert_mean": pert_mean,
                "pert_sd": pert_sd,
                "pert_var": pert_var,
            }
        )

    # Compute Critical Path duration per trial:
    # Branch 1 (AI/Data): C + E + F + H
    # Branch 2 (Tech/UI): D + G + I
    branch_ai = task_samples["C"] + task_samples["E"] + task_samples["F"] + task_samples["H"]
    branch_ui = task_samples["D"] + task_samples["G"] + task_samples["I"]
    total_days = (
        task_samples["A"]
        + task_samples["B"]
        + np.maximum(branch_ai, branch_ui)
        + task_samples["J"]
        + task_samples["K"]
        + task_samples["L"]
    )
    ai_critical_pct = round(100.0 * float(np.mean(branch_ai >= branch_ui)), 1)

    # Cost Monte Carlo Simulation ($13,000 Base Estimate, $14,300 Baseline w/ Contingency, $15,730 Total Budget)
    cost_components = [
        {"name": "Project Team Labor (480 hrs @ $25/hr)", "O": 11200.0, "M": 12000.0, "P": 13600.0},
        {"name": "LLM API Token Usage (EN/FR Prompts)", "O": 380.0, "M": 500.0, "P": 820.0},
        {"name": "Cloud Hosting & Database Infrastructure", "O": 240.0, "M": 300.0, "P": 480.0},
        {"name": "Development Tools & Miscellaneous", "O": 150.0, "M": 200.0, "P": 320.0},
    ]
    cost_samples_map: Dict[str, np.ndarray] = {}
    total_cost = np.zeros(n_trials)
    for c in cost_components:
        s = sample_beta_pert(rng, c["O"], c["M"], c["P"], n_trials)
        cost_samples_map[c["name"]] = s
        total_cost += s

    # Discrete probabilistic risk events (Residual exposure after mitigation)
    risk_shock = (
        rng.binomial(1, 0.20, n_trials) * rng.uniform(250, 550, n_trials)  # R2/R3 LLM tier upgrade or tuning
        + rng.binomial(1, 0.15, n_trials) * rng.uniform(200, 450, n_trials)  # R12 Email integration rework
        + rng.binomial(1, 0.12, n_trials) * rng.uniform(150, 400, n_trials)  # R14 Bilingual validation effort
    )
    cost_samples_map["Residual Risk Events (R2, R3, R12, R14)"] = risk_shock
    total_cost += risk_shock

    # Sensitivity correlation (Spearman/Pearson correlation with Total Cost & Total Schedule)
    schedule_correlations: List[Dict[str, Any]] = []
    for t in tasks:
        corr = float(np.corrcoef(task_samples[t["id"]], total_days)[0, 1])
        schedule_correlations.append({"id": t["id"], "name": t["name"], "correlation": round(corr, 3)})
    schedule_correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)

    cost_correlations: List[Dict[str, Any]] = []
    for cname, cvals in cost_samples_map.items():
        corr = float(np.corrcoef(cvals, total_cost)[0, 1])
        cost_correlations.append({"component": cname, "correlation": round(corr, 3)})
    cost_correlations.sort(key=lambda x: abs(x["correlation"]), reverse=True)

    sim_summary = {
        "trials": n_trials,
        "random_seed": 4105,
        "schedule_days": {
            "nominal_target_days": 60.0,
            "mean_days": round(float(np.mean(total_days)), 2),
            "std_days": round(float(np.std(total_days)), 2),
            "min_days": round(float(np.min(total_days)), 2),
            "p50_days": round(float(np.percentile(total_days, 50)), 2),
            "p80_days": round(float(np.percentile(total_days, 80)), 2),
            "p85_days": round(float(np.percentile(total_days, 85)), 2),
            "p90_days": round(float(np.percentile(total_days, 90)), 2),
            "p95_days": round(float(np.percentile(total_days, 95)), 2),
            "max_days": round(float(np.max(total_days)), 2),
            "prob_within_60_days_pct": round(100.0 * float(np.mean(total_days <= 60.0)), 1),
            "prob_within_65_days_pct": round(100.0 * float(np.mean(total_days <= 65.0)), 1),
            "ai_path_criticality_pct": ai_critical_pct,
        },
        "cost_dollars": {
            "base_estimate": 13000.0,
            "cost_baseline_with_contingency": 14300.0,
            "total_budget_with_management_reserve": 15730.0,
            "mean_cost": round(float(np.mean(total_cost)), 2),
            "std_cost": round(float(np.std(total_cost)), 2),
            "min_cost": round(float(np.min(total_cost)), 2),
            "p50_cost": round(float(np.percentile(total_cost, 50)), 2),
            "p80_cost": round(float(np.percentile(total_cost, 80)), 2),
            "p85_cost": round(float(np.percentile(total_cost, 85)), 2),
            "p90_cost": round(float(np.percentile(total_cost, 90)), 2),
            "p95_cost": round(float(np.percentile(total_cost, 95)), 2),
            "max_cost": round(float(np.max(total_cost)), 2),
            "prob_within_baseline_14300_pct": round(100.0 * float(np.mean(total_cost <= 14300.0)), 1),
            "prob_within_total_budget_15730_pct": round(100.0 * float(np.mean(total_cost <= 15730.0)), 1),
        },
        "pert_tasks": pert_table,
        "schedule_sensitivity": schedule_correlations,
        "cost_sensitivity": cost_correlations,
    }

    (REPORTS_DIR / "monte_carlo_results.json").write_text(
        json.dumps(sim_summary, indent=2), encoding="utf-8"
    )

    # Render Monte Carlo charts
    render_monte_carlo_schedule_chart(total_days, sim_summary, schedule_correlations)
    render_monte_carlo_cost_chart(total_cost, sim_summary, cost_correlations)
    return sim_summary


def render_monte_carlo_schedule_chart(
    total_days: np.ndarray, summary: Dict[str, Any], sens: List[Dict[str, Any]]
) -> None:
    """Render 08_monte_carlo_schedule.png: Histogram + Cumulative S-Curve + Sensitivity."""
    img = Image.new("RGB", (1400, 620), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    # Header bar
    draw.rectangle((0, 0, 1400, 58), fill="#0F172A")
    draw.text(
        (28, 29),
        "TriageU — PERT & Monte Carlo Schedule Simulation (10,000 Trials | 12-Week / 60-Day Target)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    # Left panel: Histogram & S-Curve (x: 70..830, y: 110..530)
    px1, py1, px2, py2 = 80, 110, 820, 520
    draw.text(
        (450, 82),
        "Project Completion Duration Distribution & Cumulative Probability S-Curve",
        fill="#0F172A",
        font=get_font(16, bold=True),
        anchor="mm",
    )
    draw.rectangle((px1, py1, px2, py2), outline="#CBD5E1", width=2, fill="#F8FAFC")

    counts, bin_edges = np.histogram(total_days, bins=28, range=(50.0, 74.0))
    max_count = max(int(np.max(counts)), 1)
    n_bins = len(counts)
    bar_w = (px2 - px1 - 40) / n_bins

    for i, c in enumerate(counts):
        bx1 = int(px1 + 20 + i * bar_w)
        bx2 = int(bx1 + bar_w - 2)
        bh = int((c / max_count) * (py2 - py1 - 40))
        by1 = py2 - bh
        bin_mid = 0.5 * (bin_edges[i] + bin_edges[i + 1])
        fill_col = "#3B82F6" if bin_mid <= 62.5 else "#F59E0B"
        draw.rectangle((bx1, by1, bx2, py2), fill=fill_col, outline="#1D4ED8")

    # Overlay Cumulative S-Curve
    xs = np.linspace(50.0, 74.0, 80)
    cdfs = [float(np.mean(total_days <= x)) for x in xs]
    pts = []
    for x_val, cdf_val in zip(xs, cdfs):
        sx = int(px1 + 20 + ((x_val - 50.0) / 24.0) * (px2 - px1 - 40))
        sy = int(py2 - cdf_val * (py2 - py1 - 30))
        pts.append((sx, sy))
    draw.line(pts, fill="#DC2626", width=3)

    # Vertical percentile markers
    s_info = summary["schedule_days"]
    for label, val, col, y_off in [
        ("Target: 60.0d", 60.0, "#16A34A", 18),
        (f"P50: {s_info['p50_days']}d", s_info["p50_days"], "#0F172A", 38),
        (f"P85: {s_info['p85_days']}d", s_info["p85_days"], "#D97706", 18),
        (f"P95: {s_info['p95_days']}d", s_info["p95_days"], "#DC2626", 38),
    ]:
        vx = int(px1 + 20 + ((val - 50.0) / 24.0) * (px2 - px1 - 40))
        draw.line([(vx, py1 + 10), (vx, py2)], fill=col, width=2)
        draw.text((vx, py1 + y_off), label, fill=col, font=get_font(12, bold=True), anchor="mm")

    # X-axis labels
    for tick in range(50, 75, 4):
        tx = int(px1 + 20 + ((tick - 50.0) / 24.0) * (px2 - px1 - 40))
        draw.text((tx, py2 + 18), f"{tick}d", fill="#334155", font=get_font(12), anchor="mm")
    draw.text((450, py2 + 42), "Project Duration (Working Days | 60 Days = 12 Weeks)", fill="#0F172A", font=get_font(13, bold=True), anchor="mm")

    # Right panel: Tornado Sensitivity Chart (x: 880..1360, y: 110..520)
    rx1, ry1, rx2, ry2 = 880, 110, 1360, 520
    draw.text(
        (1120, 82),
        "Schedule Tornado Sensitivity (Top Critical Tasks)",
        fill="#0F172A",
        font=get_font(16, bold=True),
        anchor="mm",
    )
    draw.rectangle((rx1, ry1, rx2, ry2), outline="#CBD5E1", width=2, fill="#F8FAFC")

    top_tasks = sens[:7]
    for idx, item in enumerate(top_tasks):
        by = ry1 + 35 + idx * 52
        corr = item["correlation"]
        bar_len = int(min(abs(corr) / 0.55, 1.0) * 210)
        draw.text((rx1 + 16, by), f"{item['id']}: {item['name'][:26]}", fill="#0F172A", font=get_font(12, bold=True), anchor="lm")
        draw.rectangle((rx1 + 225, by - 12, rx1 + 225 + bar_len, by + 12), fill="#2563EB", outline="#1E40AF")
        draw.text((rx1 + 232 + bar_len, by), f"r = +{corr:.2f}", fill="#1E293B", font=get_font(12, bold=True), anchor="lm")

    # Summary KPI footer box
    draw.rounded_rectangle((880, 485, 1360, 575), radius=8, fill="#EFF6FF", outline="#93C5FD", width=2)
    draw.text(
        (1120, 530),
        f"Mean: {s_info['mean_days']}d (SD: {s_info['std_days']}d) | P80: {s_info['p80_days']}d | P90: {s_info['p90_days']}d\n"
        f"AI/Data Critical Path Dominance: {s_info['ai_path_criticality_pct']}% of trials",
        fill="#1E3A8A",
        font=get_font(13, bold=True),
        anchor="mm",
        align="center",
    )

    img.save(DIAG_DIR / "08_monte_carlo_schedule.png")


def render_monte_carlo_cost_chart(
    total_cost: np.ndarray, summary: Dict[str, Any], sens: List[Dict[str, Any]]
) -> None:
    """Render 09_monte_carlo_cost_tornado.png: Cost Distribution + Reserve Thresholds + Tornado."""
    img = Image.new("RGB", (1400, 620), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1400, 58), fill="#0F172A")
    draw.text(
        (28, 29),
        "TriageU — Monte Carlo Production Cost & Reserve Simulation (10,000 Trials)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    px1, py1, px2, py2 = 80, 110, 820, 520
    draw.text(
        (450, 82),
        "Simulated Total Production Cost vs. Contingency ($14.3k) & Total Budget ($15.73k)",
        fill="#0F172A",
        font=get_font(16, bold=True),
        anchor="mm",
    )
    draw.rectangle((px1, py1, px2, py2), outline="#CBD5E1", width=2, fill="#F8FAFC")

    min_c, max_c = 12000.0, 15800.0
    counts, bin_edges = np.histogram(total_cost, bins=28, range=(min_c, max_c))
    max_count = max(int(np.max(counts)), 1)
    n_bins = len(counts)
    bar_w = (px2 - px1 - 40) / n_bins

    for i, c in enumerate(counts):
        bx1 = int(px1 + 20 + i * bar_w)
        bx2 = int(bx1 + bar_w - 2)
        bh = int((c / max_count) * (py2 - py1 - 40))
        by1 = py2 - bh
        bin_mid = 0.5 * (bin_edges[i] + bin_edges[i + 1])
        fill_col = "#10B981" if bin_mid <= 14300.0 else "#F59E0B"
        draw.rectangle((bx1, by1, bx2, py2), fill=fill_col, outline="#047857")

    c_info = summary["cost_dollars"]
    for label, val, col, y_off in [
        ("Base: $13,000", 13000.0, "#475569", 20),
        (f"P50: ${c_info['p50_cost']:,.0f}", c_info["p50_cost"], "#0F172A", 38),
        (f"P90: ${c_info['p90_cost']:,.0f}", c_info["p90_cost"], "#D97706", 56),
        ("Baseline: $14,300", 14300.0, "#16A34A", 20),
        ("Total: $15,730", 15730.0, "#DC2626", 38),
    ]:
        vx = int(px1 + 20 + ((val - min_c) / (max_c - min_c)) * (px2 - px1 - 40))
        draw.line([(vx, py1 + 10), (vx, py2)], fill=col, width=2)
        draw.text((vx, py1 + y_off), label, fill=col, font=get_font(12, bold=True), anchor="mm")

    for tick in range(12000, 16000, 750):
        tx = int(px1 + 20 + ((tick - min_c) / (max_c - min_c)) * (px2 - px1 - 40))
        draw.text((tx, py2 + 18), f"${tick:,}", fill="#334155", font=get_font(12), anchor="mm")
    draw.text((450, py2 + 42), "Total Simulated Production Cost ($ CAD)", fill="#0F172A", font=get_font(13, bold=True), anchor="mm")

    # Right panel: Cost Tornado
    rx1, ry1, rx2, ry2 = 880, 110, 1360, 470
    draw.text(
        (1120, 82),
        "Cost Variance Tornado Sensitivity",
        fill="#0F172A",
        font=get_font(16, bold=True),
        anchor="mm",
    )
    draw.rectangle((rx1, ry1, rx2, ry2), outline="#CBD5E1", width=2, fill="#F8FAFC")

    for idx, item in enumerate(sens):
        by = ry1 + 42 + idx * 64
        corr = item["correlation"]
        bar_len = int(min(abs(corr), 1.0) * 195)
        draw.text((rx1 + 16, by - 14), item["component"], fill="#0F172A", font=get_font(12, bold=True), anchor="lm")
        draw.rectangle((rx1 + 16, by + 2, rx1 + 16 + bar_len, by + 22), fill="#0D9488", outline="#115E59")
        draw.text((rx1 + 24 + bar_len, by + 12), f"r = +{corr:.2f}", fill="#0F172A", font=get_font(12, bold=True), anchor="lm")

    draw.rounded_rectangle((880, 485, 1360, 580), radius=8, fill="#ECFDF5", outline="#6EE7B7", width=2)
    draw.text(
        (1120, 532),
        f"Mean Cost: ${c_info['mean_cost']:,.2f} (SD: ${c_info['std_cost']:,.2f})\n"
        f"Prob <= $14,300 Cost Baseline: {c_info['prob_within_baseline_14300_pct']}%\n"
        f"Prob <= $15,730 Total Budget: {c_info['prob_within_total_budget_15730_pct']}%",
        fill="#065F46",
        font=get_font(13, bold=True),
        anchor="mm",
        align="center",
    )

    img.save(DIAG_DIR / "09_monte_carlo_cost_tornado.png")


def render_context_dfd() -> None:
    """Render 01_context_dfd.png: Context Data Flow Diagram (Level 0 Context)."""
    img = Image.new("RGB", (1300, 740), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1300, 56), fill="#0F172A")
    draw.text(
        (28, 28),
        "TriageU — Context Data Flow Diagram (System Boundary & External Entities)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    # Central Process 0: TriageU System
    draw_rounded_box(
        draw,
        (475, 290, 825, 450),
        fill="#EFF6FF",
        outline="#2563EB",
        title="Process 0\nTriageU Ticket Triage System",
        subtitle="Bilingual (EN/FR) PII Masking, LLM Categorization,\nImpact-First Scoring, Routing & Draft Replies",
        radius=18,
        width=3,
        title_size=17,
    )

    # External Entities
    draw_rounded_box(
        draw,
        (70, 100, 340, 210),
        fill="#FEF9C3",
        outline="#CA8A04",
        title="Student / Staff",
        subtitle="(Ticket Submitters - EN/FR)",
        radius=6,
    )
    draw_rounded_box(
        draw,
        (70, 315, 340, 425),
        fill="#FEF9C3",
        outline="#CA8A04",
        title="Ticket System",
        subtitle="(Help Desk Email & Web Form)",
        radius=6,
    )
    draw_rounded_box(
        draw,
        (960, 100, 1230, 210),
        fill="#FEF9C3",
        outline="#CA8A04",
        title="Help Desk Manager",
        subtitle="(Monitors SLA & Accuracy)",
        radius=6,
    )
    draw_rounded_box(
        draw,
        (960, 315, 1230, 425),
        fill="#FEF9C3",
        outline="#CA8A04",
        title="External LLM & AI Service",
        subtitle="(Categorization, Sentiment & Draft API)",
        radius=6,
    )
    draw_rounded_box(
        draw,
        (495, 565, 805, 675),
        fill="#FEF9C3",
        outline="#CA8A04",
        title="IT Technicians",
        subtitle="(Review Queues, Edit & Approve Replies)",
        radius=6,
    )

    # Data Flows
    draw_arrow(draw, (340, 135), (540, 290), "Ticket Request (EN/FR)", label_offset=(-20, -16))
    draw_arrow(draw, (510, 290), (340, 175), "Approved Technician Reply", label_offset=(-30, 18))

    draw_arrow(draw, (340, 345), (475, 345), "New Ticket Payload", label_offset=(0, -14))
    draw_arrow(draw, (475, 395), (340, 395), "Routed Ticket + Queue Tag", label_offset=(0, 16))

    draw_arrow(draw, (960, 140), (760, 290), "Routing & SLA Rules", label_offset=(20, -16))
    draw_arrow(draw, (790, 290), (960, 180), "Dashboard KPIs (Volume, Accuracy)", label_offset=(45, 18))

    draw_arrow(draw, (825, 345), (960, 345), "PII-Masked Ticket Text", label_offset=(0, -14))
    draw_arrow(draw, (960, 395), (825, 395), "Category, Priority, Draft Reply", label_offset=(0, 16))

    draw_arrow(draw, (600, 450), (600, 565), "Prioritized Ticket + Suggested Reply", label_offset=(-115, 0))
    draw_arrow(draw, (700, 565), (700, 450), "Reply Edits & Final Approval", label_offset=(105, 0))

    img.save(DIAG_DIR / "01_context_dfd.png")


def render_level0_dfd() -> None:
    """Render 02_level0_dfd.png: Decomposed Level-0 Data Flow Diagram."""
    img = Image.new("RGB", (1450, 880), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1450, 56), fill="#0F172A")
    draw.text(
        (28, 28),
        "TriageU — Level-0 Data Flow Diagram (Internal Process Decomposition & Data Stores)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    # External entities on borders
    draw_rounded_box(draw, (40, 110, 235, 195), "#FEF9C3", "#CA8A04", "Student / Staff\n& Ticket System", "Email / Web Intake", radius=5)
    draw_rounded_box(draw, (1210, 260, 1410, 350), "#FEF9C3", "#CA8A04", "External LLM API", "Zero-PII AI Inference", radius=5)
    draw_rounded_box(draw, (40, 650, 235, 740), "#FEF9C3", "#CA8A04", "IT Technicians", "Human-in-the-Loop", radius=5)
    draw_rounded_box(draw, (1210, 650, 1410, 740), "#FEF9C3", "#CA8A04", "Help Desk Manager", "Performance Oversight", radius=5)

    # 7 Internal Processes
    draw_rounded_box(draw, (315, 105, 535, 200), "#EFF6FF", "#2563EB", "1.0 Intake &\nParse Ticket", "JSON Staging & Validation")
    draw_rounded_box(draw, (625, 105, 845, 200), "#EFF6FF", "#2563EB", "2.0 Mask Personal\nData (PII Scrubber)", "Names, IDs, Emails, Phones")
    draw_rounded_box(draw, (935, 105, 1155, 200), "#EFF6FF", "#2563EB", "3.0 Detect Language\n& Sentiment", "EN / FR / Mixed + Tie-Breaker")
    draw_rounded_box(draw, (935, 260, 1155, 355), "#EFF6FF", "#2563EB", "4.0 Categorize &\nScore Priority", "Impact x Urgency + Confidence")
    draw_rounded_box(draw, (625, 420, 845, 515), "#EFF6FF", "#2563EB", "5.0 Route Queue &\nGenerate Draft Reply", "Queue Assignment & Template")
    draw_rounded_box(draw, (315, 645, 535, 745), "#EFF6FF", "#2563EB", "6.0 Technician Review\n& Approval", "Edit Draft & Dispatch Reply")
    draw_rounded_box(draw, (935, 645, 1155, 745), "#EFF6FF", "#2563EB", "7.0 Aggregate Manager\nDashboard KPIs", "SLA, Accuracy & Volume")

    # 4 Data Stores
    draw_rounded_box(draw, (305, 280, 545, 345), "#F1F5F9", "#0F172A", "D1 | Tickets & Raw ELT Store", "SQLite Operational Store", radius=3, title_size=13)
    draw_rounded_box(draw, (615, 280, 855, 345), "#FCE7F3", "#BE185D", "D2 | Encrypted PII Vault", "Token <-> Identifier Map", radius=3, title_size=13)
    draw_rounded_box(draw, (305, 440, 545, 505), "#ECFDF5", "#047857", "D3 | Routing Rules & Templates", "Bilingual EN/FR Replies", radius=3, title_size=13)
    draw_rounded_box(draw, (615, 660, 855, 730), "#F3E8FF", "#7E22CE", "D4 | Triage Predictions & KPIs", "SLA & Accuracy Audit DB", radius=3, title_size=13)

    # Arrows
    draw_arrow(draw, (235, 152), (315, 152), "Raw Ticket")
    draw_arrow(draw, (425, 200), (425, 280), "Store Raw Payload", label_offset=(-65, 0))
    draw_arrow(draw, (535, 152), (625, 152), "Parsed Text")
    draw_arrow(draw, (735, 200), (735, 280), "PII Tokens", label_offset=(48, 0))
    draw_arrow(draw, (845, 152), (935, 152), "Masked Text")
    draw_arrow(draw, (1045, 200), (1045, 260), "Lang + Sentiment", label_offset=(68, 0))
    draw_arrow(draw, (1155, 290), (1210, 290), "Masked Prompt", label_offset=(0, -14))
    draw_arrow(draw, (1210, 325), (1155, 325), "Category + Score", label_offset=(0, 15))
    draw_arrow(draw, (935, 330), (845, 455), "Triage Decision", label_offset=(55, 10))
    draw_arrow(draw, (535, 470), (625, 470), "EN/FR Templates")
    draw_arrow(draw, (735, 515), (735, 660), "Log Prediction", label_offset=(58, 0))
    draw_arrow(draw, (625, 495), (440, 645), "Queued Ticket + Draft", label_offset=(-65, -12))
    draw_arrow(draw, (315, 680), (235, 680), "Review UI", label_offset=(0, -14))
    draw_arrow(draw, (235, 715), (315, 715), "Approved Reply", label_offset=(0, 15))
    draw_arrow(draw, (535, 695), (625, 695), "Approval Status")
    draw_arrow(draw, (845, 695), (935, 695), "Audit Records")
    draw_arrow(draw, (1155, 695), (1210, 695), "KPI Dashboard")

    img.save(DIAG_DIR / "02_level0_dfd.png")


def render_network_diagram_cpm() -> None:
    """Render 03_network_diagram_cpm.png: Project Network Diagram (PDM/AON + Critical Path)."""
    img = Image.new("RGB", (1450, 760), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1450, 56), fill="#0F172A")
    draw.text(
        (28, 28),
        "TriageU — Project Network Diagram (Activity-on-Node PDM & Critical Path Analysis)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    # Node helper: draws PDM box with ID, Name, Dur, ES/EF, LS/LF, Slack, Critical highlight
    def draw_pdm_node(
        x: int, y: int, tid: str, name: str, dur: int, es: int, ef: int, ls: int, lf: int, critical: bool
    ) -> Tuple[int, int, int, int]:
        w, h = 185, 118
        x1, y1, x2, y2 = x, y, x + w, y + h
        slack = ls - es
        fill = "#FEF2F2" if critical else "#F8FAFC"
        border = "#DC2626" if critical else "#475569"
        bw = 3 if critical else 2
        draw.rounded_rectangle((x1, y1, x2, y2), radius=8, fill=fill, outline=border, width=bw)
        draw.line([(x1, y1 + 28), (x2, y1 + 28)], fill=border, width=1)
        draw.line([(x1, y2 - 28), (x2, y2 - 28)], fill=border, width=1)

        # Top row: ES | ID (Dur) | EF
        draw.text((x1 + 8, y1 + 14), f"ES:{es}d", fill="#1E293B", font=get_font(11, bold=True), anchor="lm")
        draw.text(((x1 + x2) // 2, y1 + 14), f"{tid} ({dur}d)", fill=border, font=get_font(12, bold=True), anchor="mm")
        draw.text((x2 - 8, y1 + 14), f"EF:{ef}d", fill="#1E293B", font=get_font(11, bold=True), anchor="rm")

        # Middle: Task Name
        draw.multiline_text(((x1 + x2) // 2, (y1 + y2) // 2), name, fill="#0F172A", font=get_font(12, bold=True), anchor="mm", align="center")

        # Bottom row: LS | Float | LF
        draw.text((x1 + 8, y2 - 14), f"LS:{ls}d", fill="#334155", font=get_font(11), anchor="lm")
        draw.text(((x1 + x2) // 2, y2 - 14), f"Float:{slack}d", fill=border, font=get_font(11, bold=True), anchor="mm")
        draw.text((x2 - 8, y2 - 14), f"LF:{lf}d", fill="#334155", font=get_font(11), anchor="rm")
        return (x1, y1, x2, y2)

    # Positions for 12 nodes across 12 weeks (60 working days)
    n_a = draw_pdm_node(35, 300, "A (T9)", "Requirements &\nProcess Analysis", 10, 0, 10, 0, 10, True)
    n_b = draw_pdm_node(250, 300, "B (T10)", "System Design &\nArchitecture", 10, 10, 20, 10, 20, True)

    # Upper Critical Path Branch (AI & Data Lead - 20 days total: 5+5+5+5)
    n_c = draw_pdm_node(470, 145, "C (T11/18)", "Bilingual Dataset\n& PII Masking", 5, 20, 25, 20, 25, True)
    n_e = draw_pdm_node(685, 145, "E (T13)", "LLM Categorization\n& Prompt Tuning", 5, 25, 30, 25, 30, True)
    n_f = draw_pdm_node(900, 145, "F (T14)", "Priority & Sentiment\nTie-Breaker", 5, 30, 35, 30, 35, True)
    n_h = draw_pdm_node(1115, 145, "H (T16)", "Bilingual Draft\nReply Engine", 5, 35, 40, 35, 40, True)

    # Lower Non-Critical Branch (Tech/UI - 18 days total: 8+5+5 -> 2 days float)
    n_d = draw_pdm_node(470, 455, "D (T12)", "Ticket Intake &\nSQLite DB Setup", 8, 20, 28, 22, 30, False)
    n_g = draw_pdm_node(685, 455, "G (T15)", "Routing Logic &\nTechnician Queues", 5, 28, 33, 30, 35, False)
    n_i = draw_pdm_node(900, 455, "I (T17)", "Manager Analytics\nDashboard UI", 5, 33, 38, 35, 40, False)

    # Convergence Phase (Weeks 9-12: 10 + 5 + 5 = 20 days)
    n_j = draw_pdm_node(685, 610, "J (T19)", "Integration Testing &\nAccuracy Benchmark", 10, 40, 50, 40, 50, True)
    n_k = draw_pdm_node(950, 610, "K (T20/21)", "Pilot Evaluation &\nUser Guide", 5, 50, 55, 50, 55, True)
    n_l = draw_pdm_node(1215, 610, "L (T22)", "Final Report &\nDemo Presentation", 5, 55, 60, 55, 60, True)

    # Connect arrows
    draw_arrow(draw, (n_a[2], 359), (n_b[0], 359), color="#DC2626", width=3)
    draw_arrow(draw, (n_b[2], 335), (n_c[0], 204), color="#DC2626", width=3)
    draw_arrow(draw, (n_b[2], 385), (n_d[0], 514), color="#475569", width=2)

    draw_arrow(draw, (n_c[2], 204), (n_e[0], 204), color="#DC2626", width=3)
    draw_arrow(draw, (n_e[2], 204), (n_f[0], 204), color="#DC2626", width=3)
    draw_arrow(draw, (n_f[2], 204), (n_h[0], 204), color="#DC2626", width=3)

    draw_arrow(draw, (n_d[2], 514), (n_g[0], 514), color="#475569", width=2)
    draw_arrow(draw, (n_g[2], 514), (n_i[0], 514), color="#475569", width=2)

    # Connect H and I to J
    draw_arrow(draw, (1207, n_h[3]), (780, n_j[1]), color="#DC2626", width=3)
    draw_arrow(draw, (992, n_i[3]), (760, n_j[1]), color="#475569", width=2)

    draw_arrow(draw, (n_j[2], 669), (n_k[0], 669), color="#DC2626", width=3)
    draw_arrow(draw, (n_k[2], 669), (n_l[0], 669), color="#DC2626", width=3)

    # Legend box
    draw.rounded_rectangle((35, 605, 620, 725), radius=8, fill="#FEF2F2", outline="#DC2626", width=2)
    draw.text(
        (327, 665),
        "CRITICAL PATH (Red Border | Total Duration = 60 Working Days / 12 Weeks | Float = 0d):\n"
        "A (10d) -> B (10d) -> C (5d) -> E (5d) -> F (5d) -> H (5d) -> J (10d) -> K (5d) -> L (5d)\n"
        "Non-Critical Technical/UI Branch (D -> G -> I = 18d) has +2 Working Days of Total Float.",
        fill="#991B1B",
        font=get_font(12, bold=True),
        anchor="mm",
        align="center",
    )

    img.save(DIAG_DIR / "03_network_diagram_cpm.png")


def render_rbs_diagram() -> None:
    """Render 04_risk_breakdown_structure.png: Hierarchical Risk Breakdown Structure."""
    img = Image.new("RGB", (1420, 740), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1420, 56), fill="#0F172A")
    draw.text(
        (28, 28),
        "TriageU — Risk Breakdown Structure (RBS) Mapped to 14 Project Risks (R1–R14)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    # Level 0 Root
    draw_rounded_box(
        draw, (530, 85, 890, 155), "#1E293B", "#0F172A",
        "Level 0: TriageU Project Risk Portfolio", "14 Identified Risks (5 High, 7 Medium, 2 Low)",
        title_color="#FFFFFF", sub_color="#CBD5E1"
    )

    categories = [
        ("1.0 Technical & AI", "5 Risks", "#EFF6FF", "#2563EB", 150, [
            ("R2 (High | Score 6)", "Free-tier LLM API rate caps"),
            ("R3 (High | Score 6)", "Accuracy < 85% target"),
            ("R4 (Med | Score 4)", "Inappropriate draft replies"),
            ("R9 (High | Score 6)", "Missed urgent outage ticket"),
            ("R12 (Med | Score 4)", "Email/ticketing integration delay"),
        ]),
        ("2.0 Security & Data", "3 Risks", "#FEF2F2", "#DC2626", 430, [
            ("R1 (High | Score 6)", "PII exposed to external LLM"),
            ("R5 (High | Score 6)", "Unrealistic synthetic test data"),
            ("R14 (Med | Score 4)", "Bilingual FR/Mixed bias"),
        ]),
        ("3.0 Schedule & Scope", "3 Risks", "#FEF9C3", "#CA8A04", 710, [
            ("R6 (Med | Score 4)", "Weeks 5-8 dev phase overrun"),
            ("R7 (Med | Score 4)", "Team member unavailability"),
            ("R11 (Med | Score 4)", "Scope creep (chat/mobile app)"),
        ]),
        ("4.0 Infra & Budget", "2 Risks", "#ECFDF5", "#059669", 990, [
            ("R10 (Med | Score 4)", "Free cloud demo downtime"),
            ("R13 (Low | Score 2)", "Production cost underestimate"),
        ]),
        ("5.0 Organizational", "1 Risk", "#F3E8FF", "#7C3AED", 1265, [
            ("R8 (Low | Score 2)", "Technician distrust of AI"),
        ]),
    ]

    for title, sub, fill, border, cx, children in categories:
        bx1, by1, bx2, by2 = cx - 120, 210, cx + 120, 280
        draw.line([(710, 155), (cx, 210)], fill="#475569", width=2)
        draw_rounded_box(draw, (bx1, by1, bx2, by2), fill, border, title, sub, title_size=14, sub_size=11)

        for idx, (r_title, r_sub) in enumerate(children):
            cy1 = 315 + idx * 80
            cy2 = cy1 + 65
            draw.line([(cx, by2), (cx, cy1)], fill=border, width=2)
            draw_rounded_box(
                draw, (cx - 118, cy1, cx + 118, cy2), "#FFFFFF", border,
                r_title, r_sub, radius=6, title_size=12, sub_size=11
            )

    img.save(DIAG_DIR / "04_risk_breakdown_structure.png")


def render_risk_severity_matrix() -> None:
    """Render 05_risk_severity_matrix.png: Pre-Mitigation vs Post-Mitigation 3x3 Risk Heat Map."""
    img = Image.new("RGB", (1360, 650), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1360, 56), fill="#0F172A")
    draw.text(
        (28, 28),
        "TriageU — Risk Severity Matrix (Pre-Mitigation Inherent Risk vs. Post-Mitigation Residual Risk)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    def draw_3x3_grid(ox: int, oy: int, title: str, cells: Dict[Tuple[int, int], Tuple[str, str]]) -> None:
        draw.text((ox + 255, oy - 28), title, fill="#0F172A", font=get_font(16, bold=True), anchor="mm")
        cw, ch = 155, 130
        # Impact rows: 3 (top), 2 (mid), 1 (bot); Probability cols: 1 (left), 2 (mid), 3 (right)
        cell_colors = {
            (3, 1): "#FEF08A", (3, 2): "#FCA5A5", (3, 3): "#EF4444",
            (2, 1): "#BBF7D0", (2, 2): "#FEF08A", (2, 3): "#FCA5A5",
            (1, 1): "#DCFCE7", (1, 2): "#BBF7D0", (1, 3): "#FEF08A",
        }
        for r_idx, imp in enumerate([3, 2, 1]):
            ry = oy + r_idx * ch
            draw.text((ox - 12, ry + ch // 2), f"Impact {imp}", fill="#0F172A", font=get_font(13, bold=True), anchor="rm")
            for c_idx, prob in enumerate([1, 2, 3]):
                cx = ox + c_idx * cw
                score = imp * prob
                bg = cell_colors[(imp, prob)]
                draw.rectangle((cx, ry, cx + cw, ry + ch), fill=bg, outline="#1E293B", width=2)
                tier, items = cells.get((imp, prob), ("", "None"))
                draw.text((cx + 10, ry + 16), f"Score {score} ({tier})", fill="#0F172A", font=get_font(11, bold=True), anchor="lm")
                draw.multiline_text((cx + cw // 2, ry + ch // 2 + 10), items, fill="#0F172A", font=get_font(13, bold=True), anchor="mm", align="center")

        for c_idx, prob in enumerate([1, 2, 3]):
            cx = ox + c_idx * cw + cw // 2
            draw.text((cx, oy + 3 * ch + 22), f"Probability {prob}", fill="#0F172A", font=get_font(13, bold=True), anchor="mm")

    pre_cells = {
        (3, 1): ("Medium", "None"),
        (3, 2): ("HIGH", "R1, R3, R9"),
        (3, 3): ("HIGH", "None"),
        (2, 1): ("Low", "R8, R13"),
        (2, 2): ("Medium", "R4, R6, R7,\nR10, R11, R12, R14"),
        (2, 3): ("HIGH", "R2, R5"),
        (1, 1): ("Low", "None"),
        (1, 2): ("Low", "None"),
        (1, 3): ("Medium", "None"),
    }
    post_cells = {
        (3, 1): ("Medium", "R1, R9\n(Strict Controls)"),
        (3, 2): ("HIGH", "None (0 High)"),
        (3, 3): ("HIGH", "None"),
        (2, 1): ("Low", "R3, R4, R6, R7,\nR10, R11, R12, R14"),
        (2, 2): ("Medium", "R2, R5"),
        (2, 3): ("HIGH", "None"),
        (1, 1): ("Low", "R8, R13"),
        (1, 2): ("Low", "None"),
        (1, 3): ("Medium", "None"),
    }

    draw_3x3_grid(120, 125, "Pre-Mitigation (5 High, 7 Medium, 2 Low)", pre_cells)
    draw_arrow(draw, (615, 320), (745, 320), "Mitigation &\nContingency", color="#2563EB", width=4)
    draw_3x3_grid(825, 125, "Post-Mitigation Residual (0 High, 4 Medium, 10 Low)", post_cells)

    img.save(DIAG_DIR / "05_risk_severity_matrix.png")


def render_erd_diagram() -> None:
    """Render 06_etl_erd_diagram.png: Schema-on-Write Relational ERD Diagram."""
    img = Image.new("RGB", (1420, 780), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1420, 56), fill="#0F172A")
    draw.text(
        (28, 28),
        "TriageU — Schema-on-Write (ETL) Entity-Relationship Diagram (ERD)",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    def draw_table(x: int, y: int, name: str, header_col: str, fields: List[Tuple[str, str, str]]) -> Tuple[int, int, int, int]:
        w = 365
        row_h = 26
        h = 38 + len(fields) * row_h + 10
        draw.rounded_rectangle((x, y, x + w, y + h), radius=8, fill="#FFFFFF", outline="#1E293B", width=2)
        draw.rounded_rectangle((x, y, x + w, y + 36), radius=8, fill=header_col, outline="#1E293B", width=2)
        draw.text((x + w // 2, y + 18), name, fill="#FFFFFF", font=get_font(15, bold=True), anchor="mm")
        for idx, (key_tag, col_name, dtype) in enumerate(fields):
            ry = y + 48 + idx * row_h
            tag_col = "#DC2626" if "PK" in key_tag else ("#2563EB" if "FK" in key_tag else "#64748B")
            draw.text((x + 12, ry), key_tag, fill=tag_col, font=get_font(11, bold=True), anchor="lm")
            draw.text((x + 62, ry), col_name, fill="#0F172A", font=get_font(12, bold=True), anchor="lm")
            draw.text((x + w - 12, ry), dtype, fill="#475569", font=get_font(11), anchor="rm")
        return (x, y, x + w, y + h)

    t_sub = draw_table(50, 95, "SUBMITTERS", "#1E40AF", [
        ("PK", "submitter_id", "TEXT NOT NULL"),
        ("", "role_type", "TEXT (STUDENT/FACULTY/STAFF)"),
        ("", "preferred_lang", "TEXT (EN/FR/MIXED)"),
        ("", "department", "TEXT NOT NULL"),
        ("", "created_at", "TEXT (ISO-8601)"),
    ])

    t_tkt = draw_table(525, 85, "TICKETS", "#0F172A", [
        ("PK", "ticket_id", "TEXT NOT NULL"),
        ("FK", "submitter_id", "TEXT -> SUBMITTERS"),
        ("", "channel", "TEXT (EMAIL/WEB_FORM)"),
        ("", "masked_subject_body", "TEXT NOT NULL"),
        ("", "detected_language", "TEXT (EN/FR/MIXED)"),
        ("", "submitted_at", "TEXT (ISO-8601)"),
        ("", "triaged_at", "TEXT (ISO-8601)"),
        ("", "routing_latency_sec", "REAL (>= 0)"),
        ("", "status", "TEXT NOT NULL"),
    ])

    t_pii = draw_table(1005, 95, "PII_VAULT (Encrypted Local)", "#BE185D", [
        ("PK", "vault_id", "INTEGER AUTOINCREMENT"),
        ("FK", "ticket_id", "TEXT -> TICKETS"),
        ("", "token_placeholder", "TEXT ([EMAIL_1], [ID_2])"),
        ("", "raw_pii_value", "TEXT (Restricted Access)"),
        ("", "masked_at", "TEXT (ISO-8601)"),
    ])

    t_que = draw_table(50, 465, "TECHNICIAN_QUEUES", "#047857", [
        ("PK", "queue_id", "TEXT NOT NULL"),
        ("", "queue_name", "TEXT NOT NULL"),
        ("", "sla_target_minutes", "INTEGER (> 0)"),
        ("", "bilingual_capable", "INTEGER (0/1)"),
    ])

    t_prd = draw_table(525, 430, "TRIAGE_PREDICTIONS", "#7E22CE", [
        ("PK", "prediction_id", "INTEGER AUTOINCREMENT"),
        ("FK,UQ", "ticket_id", "TEXT -> TICKETS"),
        ("", "predicted_category", "TEXT NOT NULL"),
        ("", "ground_truth_category", "TEXT NULL"),
        ("", "confidence_score", "REAL (0.0..1.0)"),
        ("", "impact_level", "INTEGER (1..3)"),
        ("", "urgency_level", "INTEGER (1..3)"),
        ("", "sentiment_label", "TEXT (NEG/NEU/POS)"),
        ("", "sentiment_score", "REAL (-1.0..+1.0)"),
        ("", "priority_score", "INTEGER (0..100)"),
        ("", "priority_tier", "TEXT (P1..P4)"),
        ("FK", "assigned_queue", "TEXT -> QUEUES"),
        ("", "needs_human_triage", "INTEGER (0/1)"),
    ])

    t_rep = draw_table(1005, 455, "DRAFT_REPLIES", "#B45309", [
        ("PK", "reply_id", "INTEGER AUTOINCREMENT"),
        ("FK,UQ", "ticket_id", "TEXT -> TICKETS"),
        ("", "reply_language", "TEXT (EN/FR/MIXED)"),
        ("", "draft_text", "TEXT NOT NULL"),
        ("", "technician_approved", "INTEGER (0/1)"),
        ("", "usable_with_minor_edits", "INTEGER (0/1)"),
        ("", "reviewed_by", "TEXT NOT NULL"),
    ])

    # Relationships
    draw_arrow(draw, (t_sub[2], 185), (t_tkt[0], 185), "1 : N", color="#1E40AF", width=3)
    draw_arrow(draw, (t_tkt[2], 185), (t_pii[0], 185), "1 : N", color="#BE185D", width=3)
    draw_arrow(draw, (707, t_tkt[3]), (707, t_prd[1]), "1 : 1", color="#7E22CE", width=3)
    draw_arrow(draw, (t_que[2], 555), (t_prd[0], 555), "1 : N", color="#047857", width=3)
    draw_arrow(draw, (t_tkt[2] - 20, t_tkt[3]), (t_rep[0], 520), "1 : 1", color="#B45309", width=3)

    img.save(DIAG_DIR / "06_etl_erd_diagram.png")


def render_elt_pipeline_diagram() -> None:
    """Render 07_elt_data_pipeline.png: Hybrid Schema-on-Read (ELT) & Schema-on-Write (ETL) Pipeline."""
    img = Image.new("RGB", (1420, 660), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 1420, 56), fill="#0F172A")
    draw.text(
        (28, 28),
        "TriageU — Dual Schema-on-Read (ELT) & Schema-on-Write (ETL) Data Pipeline Architecture",
        fill="#FFFFFF",
        font=get_font(20, bold=True),
        anchor="lm",
    )

    # Stage 1: Sources
    draw_rounded_box(
        draw, (45, 220, 255, 390), "#FEF9C3", "#CA8A04",
        "1. Intake Sources", "uOttawa Help Desk Email\n(IMAP/Exchange)\n&\nBilingual Web Form\n(EN / FR / Mixed JSON)",
    )

    # Top Track: ELT Schema-on-Read
    draw.rounded_rectangle((310, 95, 1080, 290), radius=12, fill="#F0FDF4", outline="#16A34A", width=2)
    draw.text((330, 118), "TRACK A: Schema-on-Read (ELT) — Raw Landing & On-Read JSON Analytics", fill="#15803D", font=get_font(14, bold=True), anchor="lm")

    draw_rounded_box(draw, (335, 145, 565, 265), "#FFFFFF", "#16A34A", "2A. Immediate Load (L)", "raw_ticket_events Table\n(Unmodified JSON Payload\n+ Ingestion Timestamp)")
    draw_rounded_box(draw, (625, 145, 845, 265), "#FFFFFF", "#16A34A", "3A. Transform-on-Read (T)", "SQLite JSON1 Queries\njson_extract($.channel,\n$.role_type, $.department)")
    draw_rounded_box(draw, (895, 145, 1060, 265), "#DCFCE7", "#15803D", "4A. Ad-Hoc Audit", "Drift Detection &\nRaw Channel Metrics")

    # Bottom Track: ETL Schema-on-Write
    draw.rounded_rectangle((310, 335, 1080, 565), radius=12, fill="#EFF6FF", outline="#2563EB", width=2)
    draw.text((330, 358), "TRACK B: Schema-on-Write (ETL) — Validated Relational Triage & FERPA PII Vault", fill="#1D4ED8", font=get_font(14, bold=True), anchor="lm")

    draw_rounded_box(draw, (335, 385, 565, 535), "#FFFFFF", "#2563EB", "2B. PII Masking &\nNormalization (T1)", "Regex/NER Scrubber\nSeparates PII Tokens into\nLocal PII_VAULT")
    draw_rounded_box(draw, (625, 385, 845, 535), "#FFFFFF", "#2563EB", "3B. LLM Categorization\n& Priority Scoring (T2)", "EN/FR Detection, Sentiment\nTie-Breaker, Impact x Urgency,\nBilingual Reply Draft")
    draw_rounded_box(draw, (895, 385, 1060, 535), "#DBEAFE", "#1D4ED8", "4B. Relational Load (L)", "TICKETS, PREDICTIONS,\nDRAFT_REPLIES,\nQUEUES (Strict FK)")

    # Stage 5: Consumers
    draw_rounded_box(
        draw, (1140, 140, 1380, 285), "#F3E8FF", "#7E22CE",
        "5A. Manager Dashboard", "Bilingual Accuracy (>=85%),\n5-Min Urgent SLA Compliance,\nQueue Bottleneck KPIs"
    )
    draw_rounded_box(
        draw, (1140, 385, 1380, 535), "#FEF2F2", "#DC2626",
        "5B. Technician Queue UI", "Human-in-the-Loop Review,\nPII Re-Hydration (Authorized),\n1-Click Reply Approval"
    )

    # Arrows
    draw_arrow(draw, (255, 265), (335, 205), "Extract (E)", color="#16A34A", width=3)
    draw_arrow(draw, (255, 345), (335, 455), "Extract (E)", color="#2563EB", width=3)

    draw_arrow(draw, (565, 205), (625, 205), color="#16A34A", width=2)
    draw_arrow(draw, (845, 205), (895, 205), color="#16A34A", width=2)
    draw_arrow(draw, (1060, 205), (1140, 205), color="#7E22CE", width=3)

    draw_arrow(draw, (565, 460), (625, 460), color="#2563EB", width=2)
    draw_arrow(draw, (845, 460), (895, 460), color="#2563EB", width=2)
    draw_arrow(draw, (1060, 460), (1140, 460), color="#DC2626", width=3)
    draw_arrow(draw, (980, 385), (1140, 245), "SQL Joins", color="#7E22CE", width=2)

    img.save(DIAG_DIR / "07_elt_data_pipeline.png")


if __name__ == "__main__":
    sim = run_pert_monte_carlo_simulations()
    render_context_dfd()
    render_level0_dfd()
    render_network_diagram_cpm()
    render_rbs_diagram()
    render_risk_severity_matrix()
    render_erd_diagram()
    render_elt_pipeline_diagram()
    print("Generated all 9 diagrams and Monte Carlo simulation summary:")
    print(json.dumps(sim["schedule_days"], indent=2))
    print(json.dumps(sim["cost_dollars"], indent=2))
