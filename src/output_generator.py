"""
output_generator.py
Generates the formatted XLSX and CSV output files from ranked results.
"""

import os
import csv
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.config import OUTPUT_DIR, XLSX_FILENAME, CSV_FILENAME, TOP_N_DETAILED


# ── Color Palette ─────────────────────────────────────────────────────
DARK_NAVY  = "0D1B2A"
GOLD       = "C9A84C"
WHITE      = "FFFFFF"
LIGHT_GRAY = "F5F6FA"
GREEN_BG   = "D6F5E3"; GREEN_FG   = "1A7A40"
YELLOW_BG  = "FFF8DC"; YELLOW_FG  = "8A6800"
ORANGE_BG  = "FFF0DC"; ORANGE_FG  = "8A4800"
RED_BG     = "FFE0E0"; RED_FG     = "B00020"

def _fill(c): return PatternFill("solid", start_color=c, fgColor=c)
def _bd():
    s = Side(style="thin", color="CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)
def _fnt(bold=False, size=9, color="000000"):
    return Font(name="Arial", bold=bold, size=size, color=color)
def _aln(h="left", wrap=True):
    return Alignment(horizontal=h, vertical="center", wrap_text=wrap)

def _score_style(v):
    if v >= 90: return _fill("C8F7D0"), _fnt(color="145A2F")
    if v >= 80: return _fill("E0F4E8"), _fnt(color="1A5C38")
    if v >= 70: return _fill("FFF9C4"), _fnt(color="7A6000")
    if v >= 60: return _fill("FFE8CC"), _fnt(color="804000")
    return _fill("FFCCCC"), _fnt(color="8B0000")

def _tier(score):
    if score >= 90: return "STRONGLY RECOMMEND", GREEN_BG, GREEN_FG
    if score >= 80: return "RECOMMEND",          GREEN_BG, GREEN_FG
    if score >= 70: return "CONSIDER",           YELLOW_BG, YELLOW_FG
    if score >= 60: return "HOLD",               ORANGE_BG, ORANGE_FG
    return "DO NOT ADVANCE", RED_BG, RED_FG


def save_csv(results: list[dict], path: str):
    """Save all results in sample_submission.csv exact format."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for r in results:
            score_norm = round(r["score"] / 100, 3)
            reasoning = (
                f"{r['current_title']} with {r['years_exp']}yrs exp; "
                f"Skills:{r['skills_score']:.0f}/30, "
                f"Exp:{r['experience_score']:.0f}/25, "
                f"Traj:{r['trajectory_score']:.0f}/25, "
                f"Platform:{r['platform_score']:.0f}/20; "
                f"Loc:{r.get('location', '')}"
            )
            writer.writerow([r["candidate_id"], r["rank"], score_norm, reasoning])


def _write_top100_sheet(ws, results: list[dict]):
    top = results[:TOP_N_DETAILED]

    ws.merge_cells("A1:S1")
    ws["A1"] = "AI Candidate Ranking | Senior AI Engineer – Founding Team | Redrob AI Hackathon"
    ws["A1"].font = _fnt(bold=True, size=13, color=WHITE)
    ws["A1"].fill = _fill(DARK_NAVY)
    ws["A1"].alignment = _aln("center")
    ws.row_dimensions[1].height = 36

    ws.merge_cells("A2:S2")
    ws["A2"] = ("Skills/NLP Depth (30%)  ·  Experience & Title (25%)  "
                "·  Product-co Career Trajectory (25%)  ·  Redrob Platform Signals (20%)")
    ws["A2"].font = _fnt(size=9, color="444444")
    ws["A2"].fill = _fill("EEF0F8")
    ws["A2"].alignment = _aln("center")
    ws.row_dimensions[2].height = 18
    ws.row_dimensions[3].height = 5

    headers = [
        "Rank", "Candidate ID", "Name", "Current Title", "Company",
        "Exp\n(Yrs)", "Location", "Top Skills", "Education",
        "Notice\n(Days)", "Open To\nWork", "Last Active",
        "Recruiter\nResp%", "GitHub\nScore",
        "Skills\n/30", "Exp\n/25", "Trajectory\n/25", "Platform\n/20",
        "Overall\n/100", "Recommendation"
    ]
    widths = [6, 14, 18, 24, 20, 7, 20, 38, 28, 8, 9, 12, 10, 8, 8, 8, 10, 9, 10, 24]
    center_cols = {1, 2, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19}

    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=4, column=ci, value=h)
        c.font = _fnt(bold=True, size=9, color=WHITE)
        c.fill = _fill(DARK_NAVY)
        c.alignment = _aln("center")
        c.border = _bd()
        ws.column_dimensions[get_column_letter(ci)].width = widths[ci - 1]
    ws.row_dimensions[4].height = 32

    for i, r in enumerate(top):
        row = 5 + i
        bg = LIGHT_GRAY if i % 2 == 0 else WHITE
        tl, tbg, tfg = _tier(r["score"])
        rr = float(r.get("recruiter_response_rate") or 0)
        gh = r.get("github_activity_score", -1)

        vals = [
            r["rank"], r["candidate_id"], r["name"],
            r["current_title"], r["current_company"], r["years_exp"],
            r.get("location", ""), r.get("skills_top", ""), r.get("education", ""),
            r.get("notice_days", ""),
            ("✓" if r.get("open_to_work") else "—"),
            (r.get("last_active", "")[:10] if r.get("last_active") else ""),
            (f"{rr:.0%}" if rr else "—"),
            (f"{gh:.1f}" if gh and float(gh) > 0 else "—"),
            r["skills_score"], r["experience_score"],
            r["trajectory_score"], r["platform_score"],
            r["score"], tl,
        ]

        for ci, val in enumerate(vals, 1):
            cell = ws.cell(row=row, column=ci, value=val)
            cell.border = _bd()
            cell.fill = _fill(bg)
            cell.font = _fnt(size=9)
            cell.alignment = _aln("center" if ci in center_cols else "left")

            # Rank medal
            if ci == 1:
                medals = {1: (GOLD, WHITE), 2: ("A8A9AD", WHITE), 3: ("CD7F32", WHITE)}
                if val in medals:
                    cell.fill = _fill(medals[val][0])
                    cell.font = _fnt(bold=True, size=10, color=medals[val][1])

            # Score cells
            if ci in {15, 16, 17, 18}:
                try:
                    ff, fn = _score_style(float(val))
                    cell.fill = ff
                    cell.font = fn
                except (TypeError, ValueError):
                    pass

            # Overall score
            if ci == 19:
                try:
                    ff, fn = _score_style(float(val))
                    cell.fill = ff
                    cell.font = _fnt(bold=True, size=10, color=fn.color.rgb)
                except (TypeError, ValueError):
                    pass

            # Recommendation badge
            if ci == 20:
                cell.fill = _fill(tbg)
                cell.font = _fnt(bold=True, size=9, color=tfg)
                cell.alignment = _aln("center")

        ws.row_dimensions[row].height = 36

    ws.freeze_panes = "A5"


def _write_submission_sheet(ws, results: list[dict]):
    """Sheet matching exact sample_submission.csv format."""
    for ci, h in enumerate(["candidate_id", "rank", "score", "reasoning"], 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.font = _fnt(bold=True, size=10, color=WHITE)
        c.fill = _fill(DARK_NAVY)
        c.alignment = _aln("center")
        c.border = _bd()

    ws.column_dimensions["A"].width = 16
    ws.column_dimensions["B"].width = 8
    ws.column_dimensions["C"].width = 10
    ws.column_dimensions["D"].width = 90

    for i, r in enumerate(results):
        row = 2 + i
        bg = LIGHT_GRAY if i % 2 == 0 else WHITE
        score_norm = round(r["score"] / 100, 3)
        reason = (
            f"{r['current_title']} with {r['years_exp']}yrs; "
            f"Skills:{r['skills_score']:.0f}/30, Exp:{r['experience_score']:.0f}/25, "
            f"Traj:{r['trajectory_score']:.0f}/25, Platform:{r['platform_score']:.0f}/20; "
            f"Loc:{r.get('location', '')}"
        )
        for ci, val in enumerate([r["candidate_id"], r["rank"], score_norm, reason], 1):
            cell = ws.cell(row=row, column=ci, value=val)
            cell.font = _fnt(size=8)
            cell.fill = _fill(bg)
            cell.alignment = _aln("center" if ci <= 3 else "left")


def _write_methodology_sheet(ws):
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 12
    ws.column_dimensions["C"].width = 70

    ws.merge_cells("A1:C1")
    ws["A1"] = "Scoring Methodology — Senior AI Engineer, Redrob AI"
    ws["A1"].font = _fnt(bold=True, size=12, color=WHITE)
    ws["A1"].fill = _fill(DARK_NAVY)
    ws["A1"].alignment = _aln("center")
    ws.row_dimensions[1].height = 28

    for ci, h in enumerate(["Dimension", "Weight", "What We Measure"], 1):
        c = ws.cell(row=2, column=ci, value=h)
        c.font = _fnt(bold=True, size=9, color=WHITE)
        c.fill = _fill("2C3E6B")
        c.alignment = _aln("center")
        c.border = _bd()

    dims = [
        ("Skills & NLP Depth", "30 pts",
         "Matches skills vs required list (embeddings, vector DBs, NLP, LLMs, retrieval, ranking). "
         "Weighted by proficiency level (advanced 3x, intermediate 1.5x). Skill assessment scores included."),
        ("Experience Depth", "25 pts",
         "Years of experience (JD ideal: 5–9). Bonus for AI/ML/NLP current title. "
         "Penalised for non-technical titles like marketing, HR, content writer."),
        ("Career Trajectory", "25 pts",
         "Months at tech product companies in AI/ML roles vs consulting/services. "
         "Rewards: startup, SaaS, fintech, AI-native companies. Penalises: TCS, Infosys, Wipro, Accenture, etc."),
        ("Redrob Platform Signals", "20 pts",
         "Last active date, open-to-work flag, notice period (JD prefers <30 days), "
         "recruiter response rate, GitHub activity score. Down-weights inactive/unavailable candidates."),
    ]

    for i, (d, w, desc) in enumerate(dims):
        r = 3 + i
        bg = LIGHT_GRAY if i % 2 == 0 else WHITE
        for ci, v in enumerate([d, w, desc], 1):
            c = ws.cell(row=r, column=ci, value=v)
            c.fill = _fill(bg)
            c.border = _bd()
            c.font = _fnt(bold=(ci == 2), size=9, color=DARK_NAVY if ci == 2 else "000000")
            c.alignment = _aln("center" if ci <= 2 else "left")
        ws.row_dimensions[r].height = 42

    ws.row_dimensions[8].height = 16
    ws["A9"] = "⚠ Hard Disqualifiers (Penalty System)"
    ws["A9"].font = _fnt(bold=True, size=11, color=DARK_NAVY)
    ws.row_dimensions[9].height = 22

    for ci, h in enumerate(["Penalty", "Points", "Condition"], 1):
        c = ws.cell(row=10, column=ci, value=h)
        c.font = _fnt(bold=True, size=9, color=WHITE)
        c.fill = _fill("2C3E6B")
        c.alignment = _aln("center")
        c.border = _bd()

    pens = [
        ("Non-technical current title",            "−35 pts", "Marketing, HR, content writer, accountant, ops manager, etc."),
        ("Entire career at consulting firms",       "−30 pts", "All roles at TCS/Infosys/Wipro/Accenture/Cognizant/Capgemini"),
        ("Currently at consulting firm",           "−10 pts", "Current employer is a pure consulting/services firm"),
        ("CV/speech only — no NLP/IR",             "−20 pts", "Computer vision or robotics with zero NLP/retrieval exposure"),
        ("Outside India, not willing to relocate", "−20 pts", "JD requires Pune/Noida; outside-India candidates penalised"),
        ("No production deployment evidence",      "−10 pts", "Pure research background; JD explicitly rejects this"),
    ]

    for i, (p, pts, cond) in enumerate(pens):
        r = 11 + i
        bg = LIGHT_GRAY if i % 2 == 0 else WHITE
        for ci, v in enumerate([p, pts, cond], 1):
            c = ws.cell(row=r, column=ci, value=v)
            c.fill = _fill(bg)
            c.border = _bd()
            c.font = _fnt(bold=(ci == 2), size=9, color=RED_FG if ci == 2 else "000000")
            c.alignment = _aln("center" if ci <= 2 else "left")
        ws.row_dimensions[r].height = 22


def save_xlsx(results: list[dict], path: str):
    """Save formatted XLSX with 3 sheets."""
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = f"Top {TOP_N_DETAILED} Ranked"
    _write_top100_sheet(ws1, results)

    ws2 = wb.create_sheet("Submission Format (All)")
    _write_submission_sheet(ws2, results)

    ws3 = wb.create_sheet("Scoring Methodology")
    _write_methodology_sheet(ws3)

    wb.save(path)


def generate_outputs(results: list[dict]) -> tuple[str, str]:
    """Save XLSX and CSV. Returns (xlsx_path, csv_path)."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    xlsx_path = os.path.join(OUTPUT_DIR, XLSX_FILENAME)
    csv_path  = os.path.join(OUTPUT_DIR, CSV_FILENAME)

    print("💾 Saving CSV...")
    save_csv(results, csv_path)

    print("💾 Saving XLSX...")
    save_xlsx(results, xlsx_path)

    print(f"\n✅ Outputs saved:")
    print(f"   CSV  → {csv_path}  ({len(results):,} rows)")
    print(f"   XLSX → {xlsx_path}")
    return xlsx_path, csv_path
