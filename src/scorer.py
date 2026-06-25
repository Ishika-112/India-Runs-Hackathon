"""
scorer.py
Core multi-signal scoring engine for the Redrob AI Candidate Ranking System.

Scoring Dimensions:
  1. Skills & NLP Depth       (30 pts) — semantic skill match + proficiency
  2. Experience Depth         (25 pts) — years + title seniority
  3. Career Trajectory        (25 pts) — product-co months + AI role history
  4. Redrob Platform Signals  (20 pts) — activity, notice, response rate, GitHub

Plus a penalty system for hard disqualifiers defined in the JD.
"""

from src.config import (
    REQUIRED_SKILLS, NICE_TO_HAVE_SKILLS, KEY_SKILLS_WEIGHTED,
    PROFICIENCY_WEIGHTS, EXP_YEARS_MIN, EXP_YEARS_MAX,
    AI_ML_TITLES, RED_FLAG_TITLES, CONSULTING_FIRMS,
    CV_SPEECH_TERMS, NLP_IR_TERMS, INDIA_LOCATIONS,
    ACTIVE_RECENT_DATE, ACTIVE_MODERATE_DATE, ACTIVE_OLD_DATE,
    NOTICE_IDEAL_DAYS, NOTICE_ACCEPTABLE_DAYS,
    RR_HIGH, RR_MID, RR_LOW, GITHUB_HIGH, GITHUB_MID,
    PRODUCTION_TERMS,
)


def score_candidate(candidate: dict) -> dict:
    """
    Score a single candidate dict (from candidates.jsonl).

    Returns dict with:
        score           (float, 0–100, normalised to 0–1 in output)
        skills_score    (float, 0–30)
        experience_score(float, 0–25)
        trajectory_score(float, 0–25)
        platform_score  (float, 0–20)
        penalties       (float, negative)
        reasoning       (str)
    """

    profile  = candidate.get("profile", {})
    career   = candidate.get("career_history", [])
    skills_l = candidate.get("skills", [])
    education= candidate.get("education", [])
    signals  = candidate.get("redrob_signals", {})

    # ── Extract key fields ────────────────────────────────────────────
    years_exp       = float(profile.get("years_of_experience") or 0)
    current_title   = str(profile.get("current_title") or "").lower()
    current_company = str(profile.get("current_company") or "").lower()
    summary         = str(profile.get("summary") or "").lower()
    headline        = str(profile.get("headline") or "").lower()
    country         = str(profile.get("country") or "").lower()
    location        = str(profile.get("location") or "").lower()
    willing_reloc   = bool(signals.get("willing_to_relocate", False))

    skill_names = [str(s.get("name", "")).lower() for s in skills_l]
    skill_text  = " ".join(skill_names)
    all_text    = skill_text + " " + summary + " " + headline
    career_text = " ".join(
        str(j.get("description", "") or "") + " " + str(j.get("title", "") or "")
        for j in career
    ).lower()
    full_text   = all_text + " " + career_text

    reasoning_parts = []
    penalties = 0.0

    # ════════════════════════════════════════════════════════════════
    # HARD DISQUALIFIERS — Penalty System
    # ════════════════════════════════════════════════════════════════

    # 1. Non-technical current title
    for rf in RED_FLAG_TITLES:
        if rf in current_title:
            penalties += 35
            reasoning_parts.append(f"Non-technical title: {current_title} (−35)")
            break

    # 2. Entire career at consulting/services firms
    all_companies = [str(j.get("company", "")).lower() for j in career]
    consulting_count = sum(
        1 for co in all_companies
        if any(cf in co for cf in CONSULTING_FIRMS)
    )
    if all_companies and consulting_count == len(all_companies):
        penalties += 30
        reasoning_parts.append("Entire career at consulting firms (−30)")
    elif any(cf in current_company for cf in CONSULTING_FIRMS):
        penalties += 10
        reasoning_parts.append(f"Current employer is consulting firm (−10)")

    # 3. CV/speech only with no NLP/IR exposure
    has_cv_speech = any(t in full_text for t in CV_SPEECH_TERMS)
    has_nlp_ir    = any(t in full_text for t in NLP_IR_TERMS)
    if has_cv_speech and not has_nlp_ir:
        penalties += 20
        reasoning_parts.append("CV/speech only, no NLP/IR exposure (−20)")

    # 4. Outside India, not willing to relocate
    in_india = (country == "india") or any(c in location for c in INDIA_LOCATIONS)
    if not in_india and not willing_reloc:
        penalties += 20
        reasoning_parts.append(f"Outside India, not relocating: {location} (−20)")
    elif not in_india and willing_reloc:
        penalties += 8
        reasoning_parts.append(f"Outside India but willing to relocate (−8)")

    # 5. No production deployment evidence (experienced candidate, pure researcher)
    has_production = any(t in career_text for t in PRODUCTION_TERMS)
    if not has_production and years_exp >= 4:
        penalties += 10
        reasoning_parts.append("No production deployment evidence (−10)")

    # ════════════════════════════════════════════════════════════════
    # DIMENSION 1 — Skills & NLP Depth (0–30 pts)
    # ════════════════════════════════════════════════════════════════

    # Required skill hits (in any text field)
    req_hits = sum(1 for s in REQUIRED_SKILLS if s in full_text)

    # Proficiency-weighted score for key skills
    proficiency_score = sum(
        PROFICIENCY_WEIGHTS.get(str(s.get("proficiency", "")).lower(), 0)
        for s in skills_l
        if str(s.get("name", "")).lower() in KEY_SKILLS_WEIGHTED
    )

    # Skill assessment scores (only relevant ones)
    assessments = signals.get("skill_assessment_scores") or {}
    rel_keys = ["NLP", "Fine-tuning LLMs", "Machine Learning", "Deep Learning",
                "Python", "MLOps", "Information Retrieval"]
    asmnt_vals = [v for k, v in assessments.items() if k in rel_keys]
    asmnt_bonus = (sum(asmnt_vals) / len(asmnt_vals) / 100 * 5) if asmnt_vals else 0

    # Nice-to-have bonus
    nth_hits = sum(1 for s in NICE_TO_HAVE_SKILLS if s in full_text)

    skills_dim = min(30,
        req_hits * 1.4 +
        proficiency_score * 0.8 +
        asmnt_bonus +
        nth_hits * 0.5
    )

    # ════════════════════════════════════════════════════════════════
    # DIMENSION 2 — Experience Depth (0–25 pts)
    # ════════════════════════════════════════════════════════════════

    # Years vs JD range
    if EXP_YEARS_MIN <= years_exp <= EXP_YEARS_MAX:
        yr_score = 18
    elif EXP_YEARS_MIN - 1 <= years_exp < EXP_YEARS_MIN:
        yr_score = 14
    elif EXP_YEARS_MAX < years_exp <= EXP_YEARS_MAX + 3:
        yr_score = 16
    elif years_exp >= EXP_YEARS_MAX + 3:
        yr_score = 12     # over-qualified risk
    elif years_exp >= 3:
        yr_score = 8
    else:
        yr_score = max(0, years_exp * 2)

    # AI/ML title match bonus
    title_bonus = 7 if any(t in current_title for t in AI_ML_TITLES) else 0

    experience_dim = min(25, yr_score + title_bonus)

    # ════════════════════════════════════════════════════════════════
    # DIMENSION 3 — Career Trajectory (0–25 pts)
    # ════════════════════════════════════════════════════════════════

    product_co_months = 0
    ai_role_months    = 0

    for job in career:
        co       = str(job.get("company", "") or "").lower()
        industry = str(job.get("industry", "") or "").lower()
        title_j  = str(job.get("title", "") or "").lower()
        dur      = int(job.get("duration_months") or 0)

        is_consulting = any(cf in co for cf in CONSULTING_FIRMS)

        # Product company = not consulting + tech/saas/fintech/startup industry
        is_product = (
            not is_consulting and
            any(g in industry for g in [
                "tech", "saas", "fintech", "ai", "software",
                "internet", "startup", "e-commerce", "edtech", "healthtech"
            ])
        )
        if is_product:
            product_co_months += dur

        # AI/ML role
        if any(t in title_j for t in [
            "ml", "ai engineer", "data scientist", "nlp",
            "machine learning", "deep learning", "ai researcher",
            "applied scientist", "search engineer"
        ]):
            ai_role_months += dur

    product_yrs = product_co_months / 12
    ai_yrs      = ai_role_months / 12

    trajectory_dim = min(25,
        min(15, product_yrs * 3.5) +   # up to 15 pts for product-co time
        min(10, ai_yrs * 2.5)           # up to 10 pts for AI-role time
    )

    # ════════════════════════════════════════════════════════════════
    # DIMENSION 4 — Redrob Platform Signals (0–20 pts)
    # ════════════════════════════════════════════════════════════════

    platform_dim = 0.0

    # Recency of activity
    last_active = str(signals.get("last_active_date") or "")
    if last_active >= ACTIVE_RECENT_DATE:
        platform_dim += 6
    elif last_active >= ACTIVE_MODERATE_DATE:
        platform_dim += 4
    elif last_active >= ACTIVE_OLD_DATE:
        platform_dim += 2

    # Open to work
    if signals.get("open_to_work_flag"):
        platform_dim += 3

    # Notice period (JD strongly prefers <30 days)
    notice = int(signals.get("notice_period_days") or 90)
    if notice <= NOTICE_IDEAL_DAYS:
        platform_dim += 5
    elif notice <= NOTICE_ACCEPTABLE_DAYS:
        platform_dim += 2.5

    # Recruiter response rate
    rr = float(signals.get("recruiter_response_rate") or 0)
    if rr >= RR_HIGH:
        platform_dim += 4
    elif rr >= RR_MID:
        platform_dim += 2.5
    elif rr >= RR_LOW:
        platform_dim += 1

    # GitHub activity
    gh = signals.get("github_activity_score")
    try:
        gh = float(gh)
        if gh >= GITHUB_HIGH:
            platform_dim += 2
        elif gh >= GITHUB_MID:
            platform_dim += 1
    except (TypeError, ValueError):
        pass

    platform_dim = min(20, platform_dim)

    # ════════════════════════════════════════════════════════════════
    # FINAL SCORE
    # ════════════════════════════════════════════════════════════════

    raw_score = (
        skills_dim +
        experience_dim +
        trajectory_dim +
        platform_dim -
        penalties
    )
    final_score = round(max(0.0, min(100.0, raw_score)), 3)

    # Reasoning summary
    if not reasoning_parts:
        reasoning_parts.append("No major disqualifiers")
    reasoning = (
        "; ".join(reasoning_parts) +
        f" | Skills:{skills_dim:.1f}/30"
        f" Exp:{experience_dim:.1f}/25"
        f" Traj:{trajectory_dim:.1f}/25"
        f" Platform:{platform_dim:.1f}/20"
        f" Penalties:-{penalties:.0f}"
    )

    return {
        "score":            final_score,
        "skills_score":     round(skills_dim, 2),
        "experience_score": round(experience_dim, 2),
        "trajectory_score": round(trajectory_dim, 2),
        "platform_score":   round(platform_dim, 2),
        "penalties":        penalties,
        "reasoning":        reasoning,
    }
