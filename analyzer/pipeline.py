"""End-to-end analysis orchestrator linking Modules 1 through 4."""

from typing import Dict, Optional

from .feedback import generate_feedback
from .nlp_matcher import match_keywords
from .parser import detect_sections, extract_contact_info
from .scorer import score_resume


def analyze_resume_text(
    text: str,
    target_role: str,
    filename: str = "pasted_resume.txt",
    custom_jd: Optional[str] = None,
) -> Dict[str, object]:
    """Run complete resume parsing, scoring, ATS matching, and feedback generation."""
    contact = extract_contact_info(text)
    sections = detect_sections(text)
    score_data = score_resume(text, contact, sections)
    ats_data = match_keywords(text, target_role, custom_jd=custom_jd)
    feedback = generate_feedback(contact, sections, score_data, ats_data)

    return {
        "filename": filename,
        "target_role": ats_data["mode"],
        "resume_score": score_data["total_score"],
        "ats_score": ats_data["ats_score"],
        "grade": score_data["grade"],
        "word_count": score_data["word_count"],
        "contact": contact,
        "sections": sections,
        "score_details": score_data,
        "ats_details": ats_data,
        "feedback": feedback,
        "excerpt": text[:600].strip(),
    }
