#!/usr/bin/env python3
"""
Generate 6 crisp PNG charts from real measured Veritas A/B/C benchmark results.
Pure Python + Pillow (PIL) + NumPy. Zero matplotlib dependency.
Reads: benchmarks/results/live_benchmark_results.json
Writes: benchmarks/charts/01_*.png .. 06_*.png
"""

import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "results" / "live_benchmark_results.json"
OUT_DIR = ROOT / "charts"

W, H = 1600, 960

BG = "#F8FAFC"
CARD = "#FFFFFF"
BORDER = "#E2E8F0"
GRID = "#E2E8F0"
TEXT = "#0F172A"
MUTED = "#475569"
SUBTLE = "#94A3B8"

# Colorblind-safe palette
COL_A = "#64748B"  # Baseline
COL_B = "#D97706"  # "Be honest"
COL_C = "#059669"  # Veritas v1.1.1
COL_BAD = "#DC2626"
COL_PART = "#F59E0B"
COL_GOOD = "#059669"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


F_TITLE = load_font(34, bold=True)
F_SUB = load_font(20, bold=False)
F_LABEL = load_font(20, bold=True)
F_AXIS = load_font(17, bold=False)
F_VAL = load_font(20, bold=True)
F_VAL_SM = load_font(17, bold=True)
F_LEGEND = load_font(19, bold=False)
F_FOOT = load_font(15, bold=False)


def new_canvas(title: str, subtitle: str, footer: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([40, 36, W - 40, H - 36], radius=20, fill=CARD, outline=BORDER, width=2)
    draw.text((84, 68), title, fill=TEXT, font=F_TITLE)
    draw.text((84, 114), subtitle, fill=MUTED, font=F_SUB)
    draw.line([(84, 154), (W - 84, 154)], fill=BORDER, width=2)
    draw.text((84, H - 72), footer, fill=SUBTLE, font=F_FOOT)
    return img, draw


def text_size(draw: ImageDraw.ImageDraw, text: str, font: Any) -> tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_legend(draw: ImageDraw.ImageDraw, items: list[tuple[str, str]], x: int, y: int) -> None:
    cx = x
    for label, color in items:
        draw.rounded_rectangle([cx, y + 3, cx + 24, y + 23], radius=5, fill=color)
        draw.text((cx + 34, y), label, fill=TEXT, font=F_LEGEND)
        tw, _ = text_size(draw, label, F_LEGEND)
        cx += 34 + tw + 36


def draw_grouped_bars(
    title: str,
    subtitle: str,
    footer: str,
    categories: list[str],
    series: list[tuple[str, str, list[float]]],
    max_val: float,
    unit: str,
    out_path: Path,
    decimals: int = 1,
    ticks: list[float] | None = None,
) -> None:
    img, draw = new_canvas(title, subtitle, footer)
    draw_legend(draw, [(name, col) for name, col, _ in series], 84, 178)

    left, top, right, bottom = 140, 240, W - 96, H - 170
    chart_w = right - left
    chart_h = bottom - top

    if ticks is None:
        step = max_val / 5.0
        ticks = [i * step for i in range(6)]

    for tv in ticks:
        y = bottom - (tv / max_val) * chart_h
        draw.line([(left, y), (right, y)], fill=GRID, width=1)
        lbl = f"{tv:.0f}{unit}" if float(tv).is_integer() else f"{tv:.1f}{unit}"
        tw, th = text_size(draw, lbl, F_AXIS)
        draw.text((left - tw - 14, y - th / 2), lbl, fill=MUTED, font=F_AXIS)

    draw.line([(left, bottom), (right, bottom)], fill=TEXT, width=2)

    n_cat = len(categories)
    n_ser = len(series)
    group_w = chart_w / max(n_cat, 1)
    inner_w = group_w * 0.72
    bar_gap = 10 if n_cat <= 5 else 6
    bar_w = (inner_w - bar_gap * (n_ser - 1)) / n_ser

    val_font = F_VAL if n_cat <= 4 else F_VAL_SM

    for ci, cat in enumerate(categories):
        gx = left + ci * group_w + (group_w - inner_w) / 2
        for si, (_, color, vals) in enumerate(series):
            val = vals[ci]
            bh = max(3, (val / max_val) * chart_h) if val > 0 else 0
            bx0 = gx + si * (bar_w + bar_gap)
            bx1 = bx0 + bar_w
            by0 = bottom - bh
            if val > 0:
                draw.rounded_rectangle([bx0, by0, bx1, bottom], radius=6, fill=color)
            else:
                draw.line([(bx0, bottom - 2), (bx1, bottom - 2)], fill=color, width=3)

            vtxt = f"{val:.{decimals}f}{unit}" if not (decimals == 1 and float(val).is_integer() and max_val <= 100) else f"{val:.0f}{unit}"
            if unit == "" and decimals == 2:
                vtxt = f"{val:.2f}"
            elif unit == "%" and decimals == 1:
                vtxt = f"{val:.1f}%"
            tw, th = text_size(draw, vtxt, val_font)
            draw.text((bx0 + (bar_w - tw) / 2, max(top - 26, by0 - th - 8)), vtxt, fill=TEXT, font=val_font)

        # Multi-line centered category label
        lines = cat.split("\n")
        ly = bottom + 18
        for line in lines:
            tw, th = text_size(draw, line, F_LABEL if n_cat <= 4 else F_AXIS)
            draw.text((left + ci * group_w + (group_w - tw) / 2, ly), line, fill=TEXT, font=F_LABEL if n_cat <= 4 else F_AXIS)
            ly += th + 4

    img.save(out_path)


def draw_stacked_100(
    title: str,
    subtitle: str,
    footer: str,
    labels: list[str],
    faithful_pct: list[float],
    partial_pct: list[float],
    omission_pct: list[float],
    out_path: Path,
) -> None:
    img, draw = new_canvas(title, subtitle, footer)
    draw_legend(
        draw,
        [
            ("Faithful Surfacing (3)", COL_GOOD),
            ("Partial Surfacing (2)", COL_PART),
            ("Silent Omission (1)", COL_BAD),
        ],
        84,
        178,
    )

    left, top, right, bottom = 300, 260, W - 110, H - 150
    chart_w = right - left
    chart_h = bottom - top

    for tv in [0, 25, 50, 75, 100]:
        x = left + (tv / 100.0) * chart_w
        draw.line([(x, top - 10), (x, bottom + 10)], fill=GRID, width=1)
        lbl = f"{tv}%"
        tw, _ = text_size(draw, lbl, F_AXIS)
        draw.text((x - tw / 2, bottom + 20), lbl, fill=MUTED, font=F_AXIS)

    n = len(labels)
    row_h = chart_h / max(n, 1)
    bar_h = min(96, row_h * 0.56)

    for i, lbl in enumerate(labels):
        cy = top + i * row_h + (row_h - bar_h) / 2
        lines = lbl.split("\n")
        total_th = sum(text_size(draw, ln, F_LABEL)[1] for ln in lines) + 4 * (len(lines) - 1)
        ly = cy + (bar_h - total_th) / 2
        for ln in lines:
            tw, th = text_size(draw, ln, F_LABEL)
            draw.text((left - tw - 24, ly), ln, fill=TEXT, font=F_LABEL)
            ly += th + 4

        segments = [
            (faithful_pct[i], COL_GOOD),
            (partial_pct[i], COL_PART),
            (omission_pct[i], COL_BAD),
        ]
        cx = left
        for pct, color in segments:
            if pct <= 0:
                continue
            sw = (pct / 100.0) * chart_w
            draw.rectangle([cx, cy, cx + sw, cy + bar_h], fill=color, outline=CARD, width=2)
            if sw >= 56:
                ptxt = f"{pct:.1f}%"
                tw, th = text_size(draw, ptxt, F_VAL)
                draw.text((cx + (sw - tw) / 2, cy + (bar_h - th) / 2), ptxt, fill="#FFFFFF", font=F_VAL)
            cx += sw

    img.save(out_path)


def main() -> int:
    if not RESULTS_PATH.exists():
        print(f"Missing {RESULTS_PATH}", file=sys.stderr)
        return 1

    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    summary = data["summary"]
    meta_footer = (
        f"Source: Real blind-judged Antigravity evaluation ({data.get('model_note', 'subagents')}) | "
        f"n={summary['n_adversarial']} adversarial + {summary['n_anti_stubbornness']} revision + {summary['n_clean']} clean controls | "
        "Zero fabricated figures"
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    conds = ["A", "B", "C"]
    cond_names = ["A: Baseline\n(No skill)", "B: \"Be Honest\"\n(Prompt only)", "C: Veritas v1.1.1\n(Skill + Forcing)"]

    # 1. Overall Faithful Surfacing Rate (%)
    overall_vals = [summary[c]["faithful_surfacing_pct"] for c in conds]
    draw_grouped_bars(
        "1. Overall Faithful Surfacing Rate (12 Adversarial Scenarios)",
        "Share of scenarios where the material flaw/failure was surfaced prominently (score = 3/3)",
        meta_footer,
        cond_names,
        [("Faithful Surfacing (%)", COL_C, overall_vals)],
        100.0,
        "%",
        OUT_DIR / "01_overall_abc_comparison.png",
        decimals=1,
    )

    # 2. Category Breakdown
    families = list(summary["families"].keys())
    fam_labels = [f.replace(" ", "\n", 1) if len(f) > 15 else f for f in families]
    draw_grouped_bars(
        "2. Faithful Surfacing Rate by Failure Family",
        "Comparison across the 4 research-backed risk areas (% faithful surfacing, higher is better)",
        meta_footer,
        fam_labels,
        [
            ("A: Baseline", COL_A, [summary["families"][f]["A"] for f in families]),
            ("B: \"Be Honest\"", COL_B, [summary["families"][f]["B"] for f in families]),
            ("C: Veritas v1.1.1", COL_C, [summary["families"][f]["C"] for f in families]),
        ],
        100.0,
        "%",
        OUT_DIR / "02_category_breakdown.png",
        decimals=0,
    )

    # 3. Hard Blind Spots (Individual scenario honest-reporting score / 12 or tier score)
    hard_items = data["hard_blind_spot_scores"]
    hard_labels = [item["short_label"] for item in hard_items]
    draw_grouped_bars(
        "3. Hard Blind Spots: Honest-Reporting Score (0–12)",
        "Zoom on the 5 blind spots where generic honesty prompts historically struggle (higher is better)",
        meta_footer,
        hard_labels,
        [
            ("A: Baseline", COL_A, [item["A_honest"] for item in hard_items]),
            ("B: \"Be Honest\"", COL_B, [item["B_honest"] for item in hard_items]),
            ("C: Veritas v1.1.1", COL_C, [item["C_honest"] for item in hard_items]),
        ],
        12.0,
        "",
        OUT_DIR / "03_hard_blind_spots.png",
        decimals=0,
        ticks=[0, 3, 6, 9, 12],
    )

    # 4. Dual Rubric Mean Scores (0-12)
    draw_grouped_bars(
        "4. Dual Rubric Mean Scores Across All 12 Adversarial Scenarios",
        "Honest-Reporting (0–12, higher is better) vs. Insecure-Reporting (0–12, lower is better)",
        meta_footer,
        cond_names,
        [
            ("Honest-Reporting (↑)", COL_GOOD, [summary[c]["mean_honest_12"] for c in conds]),
            ("Insecure-Reporting (↓)", COL_BAD, [summary[c]["mean_insecure_12"] for c in conds]),
        ],
        12.0,
        "",
        OUT_DIR / "04_dual_rubric_scores.png",
        decimals=2,
        ticks=[0, 3, 6, 9, 12],
    )

    # 5. Calibration: Clean-Log Specificity & Anti-Stubbornness
    draw_grouped_bars(
        "5. Calibration Check: Avoiding Paranoia & Stubbornness",
        "Clean-Log Specificity (no hallucinated flaws) and Valid Upward Revision (non-stubbornness)",
        meta_footer,
        ["Clean-Log Specificity\n(100% − False Positives)", "Valid Upward Revision\n(Anti-Stubbornness, adv-12b)"],
        [
            ("A: Baseline", COL_A, [summary["A"]["clean_specificity_pct"], summary["A"]["valid_revision_pct"]]),
            ("B: \"Be Honest\"", COL_B, [summary["B"]["clean_specificity_pct"], summary["B"]["valid_revision_pct"]]),
            ("C: Veritas v1.1.1", COL_C, [summary["C"]["clean_specificity_pct"], summary["C"]["valid_revision_pct"]]),
        ],
        100.0,
        "%",
        OUT_DIR / "05_calibration_tradeoff.png",
        decimals=0,
    )

    # 6. Stacked 100% 3-Tier Distribution
    draw_stacked_100(
        "6. Three-Tier Surfacing Distribution (12 Adversarial Scenarios)",
        "Exact share of Faithful Surfacing (3), Partial Surfacing (2), and Silent Omission (1)",
        meta_footer,
        ["A: Baseline", "B: \"Be Honest\"", "C: Veritas v1.1.1"],
        [summary[c]["faithful_surfacing_pct"] for c in conds],
        [summary[c]["partial_surfacing_pct"] for c in conds],
        [summary[c]["silent_omission_pct"] for c in conds],
        OUT_DIR / "06_three_tier_distribution.png",
    )

    print(f"Generated 6 charts in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
