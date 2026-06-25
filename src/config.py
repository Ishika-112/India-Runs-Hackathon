"""
config.py
All scoring parameters in one place.
Change weights, skill lists, and penalties here — no need to touch scorer.py.
"""

# ── Scoring Weights (must sum to 1.0) ────────────────────────────────
WEIGHTS = {
    "skills":      0.30,   # NLP/AI skill depth & match
    "experience":  0.25,   # Years + title seniority
    "trajectory":  0.25,   # Product-company + AI-role history
    "platform":    0.20,   # Redrob behavioral signals
}

# ── Required Skills (from JD — "things you absolutely need") ─────────
REQUIRED_SKILLS = [
    # Embeddings & retrieval
    "embeddings", "sentence-transformers", "bge", "e5", "openai embeddings",
    "dense retrieval", "hybrid search", "semantic search", "information retrieval",
    # Vector databases
    "vector database", "pinecone", "weaviate", "qdrant", "milvus",
    "faiss", "opensearch", "elasticsearch", "chroma",
    # LLMs & NLP
    "nlp", "llm", "large language model", "transformers", "huggingface",
    "bert", "gpt", "rag", "retrieval augmented",
    # Fine-tuning
    "fine-tuning", "fine-tune", "lora", "qlora", "peft", "rlhf",
    # Ranking & evaluation
    "ranking", "reranking", "learning to rank", "ndcg", "mrr", "map",
    "bm25", "a/b test", "offline evaluation", "online evaluation",
    # MLOps & production
    "mlops", "production ml", "model deployment", "inference",
    # Python
    "python",
]

# ── Nice-to-Have Skills ───────────────────────────────────────────────
NICE_TO_HAVE_SKILLS = [
    "xgboost", "learning to rank", "distributed systems", "kafka",
    "spark", "hr tech", "recruiting", "marketplace", "inference optimization",
    "open source", "github", "research", "paper", "publication",
]

# ── Key Skills With Proficiency Weighting ────────────────────────────
# These give extra score when listed at 'advanced' or 'intermediate' level
KEY_SKILLS_WEIGHTED = [
    "nlp", "milvus", "pinecone", "faiss", "fine-tuning llms",
    "qdrant", "weaviate", "elasticsearch", "huggingface", "transformers",
    "sentence-transformers", "information retrieval", "rag", "lora", "peft",
    "semantic search", "dense retrieval", "hybrid search", "reranking",
]

PROFICIENCY_WEIGHTS = {
    "advanced":     3.0,
    "intermediate": 1.5,
    "beginner":     0.5,
}

# ── JD Experience Range ───────────────────────────────────────────────
EXP_YEARS_MIN = 5
EXP_YEARS_MAX = 9

# ── AI/ML Job Titles (bonus for matching current title) ──────────────
AI_ML_TITLES = [
    "ml engineer", "ai engineer", "data scientist", "research scientist",
    "nlp engineer", "senior ai", "senior ml", "ai specialist",
    "applied scientist", "machine learning", "deep learning engineer",
    "applied ml", "staff ml", "lead ai", "principal ml", "founding engineer",
    "senior data scientist", "ai researcher", "search engineer",
]

# ── Hard Disqualifier: Non-Technical Titles ───────────────────────────
RED_FLAG_TITLES = [
    "marketing manager", "hr manager", "content writer", "operations manager",
    "sales manager", "graphic designer", "project manager", "business analyst",
    "mechanical engineer", "civil engineer", "accountant", "graphic designer",
    "customer success", "recruiter", "talent acquisition", "finance manager",
    "supply chain", "teacher", "professor", "doctor", "lawyer",
]

# ── Hard Disqualifier: Consulting-Only Firms ──────────────────────────
CONSULTING_FIRMS = [
    "tcs", "tata consultancy", "infosys", "wipro", "accenture",
    "cognizant", "capgemini", "hcl technologies", "tech mahindra",
    "mphasis", "hexaware", "mindtree",
]

# ── CV/Speech Terms (penalty if no NLP exposure alongside) ───────────
CV_SPEECH_TERMS = [
    "computer vision", "image classification", "robotics",
    "object detection", "speech recognition", "tts", "text-to-speech",
]

NLP_IR_TERMS = [
    "nlp", "embeddings", "retrieval", "ranking", "llm", "transformer",
    "semantic", "rag", "vector", "information retrieval", "bert",
]

# ── India / Preferred Locations ───────────────────────────────────────
INDIA_LOCATIONS = [
    "pune", "noida", "hyderabad", "mumbai", "delhi", "bangalore",
    "bengaluru", "chennai", "india", "gurugram", "gurgaon", "kolkata",
    "ahmedabad", "jaipur", "kochi", "chandigarh",
]

# ── Platform Signal Thresholds ────────────────────────────────────────
ACTIVE_RECENT_DATE    = "2026-04-01"   # very recently active
ACTIVE_MODERATE_DATE  = "2026-01-01"   # moderately active
ACTIVE_OLD_DATE       = "2025-06-01"   # somewhat stale

NOTICE_IDEAL_DAYS     = 30   # JD says "we'd love sub-30-day notice"
NOTICE_ACCEPTABLE_DAYS = 60

RR_HIGH    = 0.60   # good recruiter response rate
RR_MID     = 0.40
RR_LOW     = 0.20

GITHUB_HIGH = 50
GITHUB_MID  = 20

# ── Production Keywords (lack of = penalty for experienced candidates) 
PRODUCTION_TERMS = [
    "production", "deployed", "shipped", "users", "real-world",
    "at scale", "prod", "serving", "inference", "live system",
]

# ── Output Settings ───────────────────────────────────────────────────
OUTPUT_DIR        = "outputs"
XLSX_FILENAME     = "Redrob_Ranked_Candidates_FINAL.xlsx"
CSV_FILENAME      = "ranked_candidates_submission.csv"
TOP_N_DETAILED    = 100   # top N shown in detailed sheet
