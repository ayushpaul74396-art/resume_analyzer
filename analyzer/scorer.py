"""Module 2: Rule-Based Resume Score Analyzer (Out of 100)."""

import re
from typing import Dict, List


ACTION_VERBS = {
    "built", "developed", "designed", "implemented", "created", "engineered",
    "architected", "deployed", "analyzed", "evaluated", "automated", "trained",
    "modeled", "optimized", "validated", "tested", "reduced", "improved",
    "conducted", "compiled", "managed", "scoped", "delivered", "integrated",
    "processed", "extracted", "visualized", "documented", "researched", "led",
    "achieved", "launched", "accelerated", "authored", "published",
}

EDU_DEGREE_TERMS = [
    "bachelor", "b.tech", "b.sc", "b.e.", "b.s.", "bs in", "master", "m.tech",
    "m.sc", "ms in", "ph.d", "diploma", "higher secondary", "class xii", "undergraduate",
]

EDU_INSTITUTION_TERMS = [
    "university", "institute", "college", "academy", "polytechnic", "cbse", "icse",
]

TECH_SIGNALS = [
    "python", "sql", "javascript", "typescript", "html", "css", "react", "next.js",
    "flask", "django", "pandas", "numpy", "scikit-learn", "git", "github", "docker",
    "aws", "linux", "excel", "postgresql", "sqlite", "mysql", "nlp", "spacy", "nltk",
    "machine learning", "data analysis", "statistics", "latex", "tailwind",
]


def _status_label(score: float, max_score: float) -> str:
    ratio = score / max_score if max_score else 0
    if ratio >= 0.78:
        return "Strong"
    if ratio >= 0.48:
        return "Needs Work"
    return "Weak"


def score_resume(
    text: str,
    contact: Dict[str, object],
    sections: Dict[str, bool],
) -> Dict[str, object]:
    """Evaluate a resume across the 6 standardized parameters totaling 100 points."""
    lower = text.lower()
    words = re.findall(r"\b[a-zA-Z0-9+#.\-]+\b", text)
    word_count = len(words)

    # 1. Resume Structure & Formatting (20 pts)
    core_sections = ["education", "skills", "projects"]
    bonus_sections = ["summary", "experience", "certifications"]
    struct_score = 0
    struct_score += sum(4 for s in core_sections if sections.get(s))       # max 12
    struct_score += sum(2 for s in bonus_sections if sections.get(s))      # max 6
    has_bullets = bool(re.search(r"(^|\n)\s*[•\-*▪◦]\s+\S+", text))
    if has_bullets:
        struct_score += 2
    struct_score = min(20, struct_score)

    # 2. Skills Section (20 pts)
    skills_score = 0
    if sections.get("skills"):
        skills_score += 8
    matched_signals = [kw for kw in TECH_SIGNALS if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", lower)]
    skills_score += min(12, len(matched_signals) * 1.5)
    skills_score = min(20, round(skills_score))

    # 3. Education Details (15 pts)
    edu_score = 0
    if sections.get("education"):
        edu_score += 4
    if any(term in lower for term in EDU_DEGREE_TERMS):
        edu_score += 4
    if any(term in lower for term in EDU_INSTITUTION_TERMS):
        edu_score += 3
    if "coursework" in lower or "gpa" in lower or "cgpa" in lower or "%" in lower:
        edu_score += 2
    if re.search(r"\b(20\d{2}|19\d{2})\b", text):
        edu_score += 2
    edu_score = min(15, edu_score)

    # 4. Projects Section (20 pts)
    proj_score = 0
    if sections.get("projects"):
        proj_score += 8
    verb_hits = [v for v in ACTION_VERBS if re.search(rf"\b{v}\b", lower)]
    proj_score += min(6, len(verb_hits))
    artifact_hits = 0
    for term in ["pipeline", "dashboard", "application", "prototype", "model", "database", "deployed", "api", "vercel", "render"]:
        if term in lower:
            artifact_hits += 1
    proj_score += min(6, artifact_hits * 1.5)
    proj_score = min(20, round(proj_score))

    # 5. Contact Information (10 pts)
    contact_score = 0
    if contact.get("email"):
        contact_score += 4
    if contact.get("phone"):
        contact_score += 3
    if contact.get("github") or contact.get("linkedin") or contact.get("portfolio"):
        contact_score += 3
    contact_score = min(10, contact_score)

    # 6. Resume Completeness & Impact (15 pts)
    comp_score = 0
    if 250 <= word_count <= 950:
        comp_score += 7
    elif 150 <= word_count < 250 or 950 < word_count <= 1300:
        comp_score += 4
    else:
        comp_score += 1

    quant_matches = re.findall(r"\b\d+(?:\.\d+)?\s*(?:%|\+|months?|years?|hrs?|hours?|projects?|branches?|pages?|users?|ms|gb|rows|x)\b", lower)
    if len(quant_matches) >= 3:
        comp_score += 4
    elif len(quant_matches) >= 1:
        comp_score += 2

    if sections.get("experience") or sections.get("certifications"):
        comp_score += 4
    comp_score = min(15, comp_score)

    breakdown: List[Dict[str, object]] = [
        {"name": "Resume Structure", "score": struct_score, "max": 20, "status": _status_label(struct_score, 20)},
        {"name": "Skills Section", "score": skills_score, "max": 20, "status": _status_label(skills_score, 20)},
        {"name": "Education Details", "score": edu_score, "max": 15, "status": _status_label(edu_score, 15)},
        {"name": "Projects Section", "score": proj_score, "max": 20, "status": _status_label(proj_score, 20)},
        {"name": "Contact Information", "score": contact_score, "max": 10, "status": _status_label(contact_score, 10)},
        {"name": "Resume Completeness", "score": comp_score, "max": 15, "status": _status_label(comp_score, 15)},
    ]

    total = int(sum(item["score"] for item in breakdown))

    if total >= 80:
        grade = "Strong"
    elif total >= 65:
        grade = "Good"
    elif total >= 45:
        grade = "Average"
    else:
        grade = "Needs Revision"

    return {
        "total_score": total,
        "grade": grade,
        "word_count": word_count,
        "has_bullets": has_bullets,
        "action_verb_count": len(verb_hits),
        "quantified_metrics_count": len(quant_matches),
        "detected_tech_count": len(matched_signals),
        "breakdown": breakdown,
    }
