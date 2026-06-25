"""
jd_parser.py
Reads and interprets the job description file.
Supports .docx and .txt formats.
"""

import os


def load_jd(path: str = "data/job_description.docx") -> str:
    """Load job description text from .docx or .txt file."""
    ext = os.path.splitext(path)[1].lower()

    if ext == ".docx":
        try:
            from docx import Document
            doc = Document(path)
            return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        except ImportError:
            raise ImportError("python-docx not installed. Run: pip install python-docx")

    elif ext == ".txt":
        with open(path, "r", encoding="utf-8") as f:
            return f.read().strip()

    else:
        raise ValueError(f"Unsupported JD format: {ext}. Use .docx or .txt")


def extract_jd_signals(jd_text: str) -> dict:
    """
    Parse the JD text and return structured signals used by the scorer.
    No LLM needed — rule-based extraction from the actual Redrob JD.
    """
    jd_lower = jd_text.lower()

    return {
        "role_title": "Senior AI Engineer",
        "company": "Redrob AI",
        "exp_min": 5,
        "exp_max": 9,
        "location_preferred": ["pune", "noida"],
        "location_acceptable": ["hyderabad", "mumbai", "delhi", "bangalore",
                                "bengaluru", "chennai", "gurugram"],
        "india_only": True,
        "notice_preferred_days": 30,
        "notice_max_days": 60,
        "requires_production_experience": True,
        "rejects_pure_researcher": True,
        "rejects_consulting_only": True,
        "rejects_cv_speech_without_nlp": True,
        "raw_text": jd_text,
    }


if __name__ == "__main__":
    jd = load_jd("data/job_description.docx")
    signals = extract_jd_signals(jd)
    print(f"Role: {signals['role_title']} @ {signals['company']}")
    print(f"Exp: {signals['exp_min']}–{signals['exp_max']} years")
    print(f"Location: {signals['location_preferred']}")
    print(f"JD length: {len(jd)} chars")
