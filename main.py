"""
main.py
Entry point for the Redrob AI Candidate Ranking System.

Usage:
    python main.py
    python main.py --candidates data/candidates.jsonl --jd data/job_description.docx
"""

import argparse
import json
import sys
import os
from tqdm import tqdm

from src.jd_parser import load_jd, extract_jd_signals
from src.scorer import score_candidate
from src.output_generator import generate_outputs


def main():
    parser = argparse.ArgumentParser(
        description="Redrob AI Candidate Ranking System — Google Gen AI Epic Edition"
    )
    parser.add_argument("--candidates", default="data/candidates.jsonl",
                        help="Path to candidates JSONL file")
    parser.add_argument("--jd", default="data/job_description.docx",
                        help="Path to job description (.docx or .txt)")
    args = parser.parse_args()

    # Validate files
    for path, label in [(args.candidates, "Candidates JSONL"), (args.jd, "Job Description")]:
        if not os.path.exists(path):
            print(f"❌ ERROR: {label} not found: {path}")
            sys.exit(1)

    print("=" * 65)
    print("  🤖 Redrob AI Candidate Ranking System")
    print("  Google Gen AI Epic Edition — Data & AI Challenge")
    print("=" * 65)

    # ── Load & parse JD ──────────────────────────────────────────────
    print(f"\n📄 Loading JD: {args.jd}")
    jd_text = load_jd(args.jd)
    jd_signals = extract_jd_signals(jd_text)
    print(f"   Role: {jd_signals['role_title']} @ {jd_signals['company']}")
    print(f"   Exp:  {jd_signals['exp_min']}–{jd_signals['exp_max']} years")

    # ── Count candidates ──────────────────────────────────────────────
    print(f"\n👥 Counting candidates...")
    total = sum(1 for _ in open(args.candidates, encoding="utf-8"))
    print(f"   {total:,} candidates to score")

    # ── Score all candidates ──────────────────────────────────────────
    print(f"\n⚙️  Scoring all {total:,} candidates...")
    results = []

    with open(args.candidates, encoding="utf-8") as f:
        for line in tqdm(f, total=total, desc="Scoring"):
            candidate = json.loads(line)
            scores = score_candidate(candidate)

            profile  = candidate.get("profile", {})
            signals  = candidate.get("redrob_signals", {})
            skills_l = candidate.get("skills", [])
            edu      = candidate.get("education", [])

            results.append({
                "candidate_id":    candidate["candidate_id"],
                "score":           scores["score"],
                "skills_score":    scores["skills_score"],
                "experience_score":scores["experience_score"],
                "trajectory_score":scores["trajectory_score"],
                "platform_score":  scores["platform_score"],
                "penalties":       scores["penalties"],
                "reasoning":       scores["reasoning"],
                # Profile fields
                "name":            profile.get("anonymized_name", ""),
                "current_title":   profile.get("current_title", ""),
                "current_company": profile.get("current_company", ""),
                "years_exp":       profile.get("years_of_experience", 0),
                "location":        profile.get("location", ""),
                "country":         profile.get("country", ""),
                # Platform signals
                "notice_days":     signals.get("notice_period_days", -1),
                "open_to_work":    signals.get("open_to_work_flag", False),
                "last_active":     signals.get("last_active_date", ""),
                "recruiter_response_rate": signals.get("recruiter_response_rate", 0),
                "github_activity_score":   signals.get("github_activity_score", -1),
                "willing_to_relocate":     signals.get("willing_to_relocate", False),
                # Display fields
                "skills_top": ", ".join([s["name"] for s in skills_l[:8]]),
                "education":  "; ".join([
                    f"{e.get('degree','')} {e.get('field_of_study','')} ({e.get('tier','')})".strip()
                    for e in edu
                ]),
            })

    # ── Sort by score ─────────────────────────────────────────────────
    results.sort(key=lambda x: x["score"], reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1

    # ── Score distribution summary ────────────────────────────────────
    print(f"\n📊 Score Distribution:")
    from collections import Counter
    buckets = Counter(int(r["score"] // 10) * 10 for r in results)
    for k in sorted(buckets.keys(), reverse=True):
        bar = "█" * (buckets[k] // 500 + 1)
        print(f"   {k:3d}–{k+9}: {buckets[k]:6,}  {bar}")

    # ── Generate outputs ──────────────────────────────────────────────
    print()
    generate_outputs(results)

    # ── Print top 10 ─────────────────────────────────────────────────
    print("\n" + "=" * 65)
    print("  🏆 TOP 10 CANDIDATES")
    print("=" * 65)
    print(f"  {'#':<4} {'Name':<22} {'Title':<28} {'Score':>6}")
    print("  " + "─" * 60)
    for r in results[:10]:
        print(f"  #{r['rank']:<3} {r['name']:<22} {r['current_title']:<28} {r['score']:>6.1f}")
    print("=" * 65)
    print(f"\n  Strongly Recommend (90+): {sum(1 for r in results if r['score']>=90):,}")
    print(f"  Recommend       (80–89): {sum(1 for r in results if 80<=r['score']<90):,}")
    print(f"  Consider        (70–79): {sum(1 for r in results if 70<=r['score']<80):,}")
    print(f"  Hold            (60–69): {sum(1 for r in results if 60<=r['score']<70):,}")
    print(f"  Do Not Advance   (<60):  {sum(1 for r in results if r['score']<60):,}")
    print()


if __name__ == "__main__":
    main()
