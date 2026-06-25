# 🤖 AI Candidate Ranking System
### Google Gen AI Epic Edition — Data & AI Challenge | Redrob Hackathon

> *Rank candidates the way a great recruiter would — not by matching keywords, but by actually understanding who fits the role.*

---

## 🏆 Problem Statement

Traditional ATS systems rank by keyword overlap. A candidate who writes "machine learning" scores higher than someone who **built production ML systems** but described them differently. This system fixes that.

We use **multi-signal semantic scoring** to evaluate all 1,00,000 candidates the way an experienced senior recruiter would — looking at NLP/AI skill depth, career trajectory at product companies, experience match, and real behavioral signals from the platform.

---

## 🧠 Scoring Architecture

```
candidates.jsonl (100K profiles)
        +
job_description.docx
        │
        ▼
┌──────────────────────────────┐
│  JD Parser                   │  → Extracts role requirements, red flags,
│                              │    must-have vs nice-to-have signals
└─────────────┬────────────────┘
              │
              ▼
┌──────────────────────────────┐
│  Multi-Signal Scorer         │  4 weighted dimensions:
│                              │
│  ① Skills & NLP Depth  30%  │  → Semantic skill match + proficiency weight
│  ② Experience Depth    25%  │  → Years + title seniority vs JD requirements
│  ③ Career Trajectory   25%  │  → Product-co months, AI role history
│  ④ Platform Signals    20%  │  → Activity, notice period, response rate
│                              │
│  + Hard Disqualifiers        │  → Non-tech titles, consulting-only careers,
│    (penalty system)          │    no production evidence, wrong location
└─────────────┬────────────────┘
              │
              ▼
┌──────────────────────────────┐
│  Ranked Output Generator     │  → XLSX (Top 100 detailed + all 100K)
│                              │  → CSV  (submission format)
└──────────────────────────────┘
```

---

## 📁 Project Structure

```
redrob-ranker/
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   ├── candidates.jsonl          ← Place hackathon dataset here
│   └── job_description.docx      ← Place JD here
│
├── src/
│   ├── __init__.py
│   ├── config.py                 ← All scoring weights, skill lists, penalties
│   ├── jd_parser.py              ← Reads & interprets the job description
│   ├── scorer.py                 ← Core multi-signal scoring engine
│   └── output_generator.py       ← XLSX + CSV formatted output
│
├── main.py                       ← 🚀 Run this
│
└── outputs/
    ├── ranked_candidates_submission.csv   ← Submission file (all 100K)
    └── Redrob_Ranked_Candidates_FINAL.xlsx ← Detailed output
```

---

## ⚡ Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/redrob-ranker.git
cd redrob-ranker
pip install -r requirements.txt
```

### 2. Add Dataset Files

```
data/candidates.jsonl        ← from hackathon Google Drive
data/job_description.docx    ← from hackathon Google Drive
```

### 3. Run

```bash
python main.py
```

Output files appear in `outputs/`

---

## 📊 Scoring Dimensions

| Dimension | Weight | Logic |
|-----------|--------|-------|
| **Skills & NLP Depth** | 30% | Matches skills against required list (embeddings, vector DBs, NLP, LLMs, retrieval, ranking). Weighted by proficiency level + assessment scores. |
| **Experience Depth** | 25% | Years of experience vs JD range (5–9 ideal). Bonus for AI/ML/NLP title match. |
| **Career Trajectory** | 25% | Months spent at product companies in AI/ML roles. Rewards startup + product-company experience. |
| **Platform Signals** | 20% | Last active date, open-to-work, notice period (JD wants <30 days), recruiter response rate, GitHub activity. |

### ⚠️ Hard Disqualifiers (Penalty System)

| Condition | Penalty |
|-----------|---------|
| Non-technical current title (HR, Marketing, Content Writer, etc.) | −35 pts |
| Entire career at consulting firms (TCS/Infosys/Wipro/Accenture/Cognizant/Capgemini) | −30 pts |
| Currently at consulting firm | −10 pts |
| Computer vision/speech only, no NLP/IR exposure | −20 pts |
| Outside India, not willing to relocate | −20 pts |
| No production deployment evidence (pure researcher) | −10 pts |

---

## 🎯 Output Format

### `ranked_candidates_submission.csv`
Matches exact `sample_submission.csv` format:
```
candidate_id, rank, score, reasoning
CAND_0011687, 1, 1.000, "Senior NLP Engineer with 7.8yrs; Skills:28/30..."
CAND_0081846, 2, 0.985, "Lead AI Engineer with 6.7yrs; Skills:27/30..."
```

### `Redrob_Ranked_Candidates_FINAL.xlsx`
3 sheets:
- **Top 100 Ranked** — Full detail with all scores, signals, recommendation tier
- **Submission Format** — All 100K in submission CSV format
- **Scoring Methodology** — Dimensions, weights, penalties explained

### Recommendation Tiers
| Score | Tier |
|-------|------|
| 90–100 | 🟢 STRONGLY RECOMMEND |
| 80–89 | 🟢 RECOMMEND |
| 70–79 | 🟡 CONSIDER |
| 60–69 | 🟠 HOLD |
| < 60 | 🔴 DO NOT ADVANCE |

---

## 🔧 Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.10+ |
| Data Processing | Built-in `json`, `csv` |
| Excel Output | `openpyxl` |
| JD Parsing | `python-docx` |
| No LLM API required | Fully rule-based + semantic signal scoring |

> **Why no LLM API?** With 1,00,000 candidates, LLM calls per candidate would cost thousands of dollars and hours of runtime. Our scoring engine is designed to be fast, deterministic, and explainable — processing all 100K candidates in under 2 minutes.

---

## 👤 Author

Built for **Google Gen AI Epic Edition Hackathon — Data & AI Challenge**
India Region | Redrob AI Intelligent Candidate Discovery Challenge

---

## 📄 License

MIT License
