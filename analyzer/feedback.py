"""Module 4: Rule-Based Smart Feedback & Recommendation Engine."""

from typing import Dict, List


def generate_feedback(
    contact: Dict[str, object],
    sections: Dict[str, bool],
    score_data: Dict[str, object],
    ats_data: Dict[str, object],
) -> List[Dict[str, str]]:
    """Generate prioritized, actionable improvement suggestions."""
    suggestions: List[Dict[str, str]] = []

    def add(priority: str, category: str, title: str, detail: str) -> None:
        suggestions.append({
            "priority": priority,
            "category": category,
            "title": title,
            "detail": detail,
        })

    # Contact checks
    if not contact.get("email"):
        add("High", "Contact", "Add a professional email address",
            "Recruiters and ATS parsers expect a plain-text email at the top of the page.")
    if not contact.get("phone"):
        add("Medium", "Contact", "Include a reachable phone number",
            "Add your phone number in standard international format (e.g., +91 XXXXX XXXXX).")
    if not (contact.get("github") or contact.get("portfolio")):
        add("High", "Contact", "Link your GitHub or technical portfolio",
            "Adding a public GitHub URL lets reviewers inspect your real code and READMEs.")

    # Section / formatting checks
    if not sections.get("skills"):
        add("High", "Formatting", "Add a dedicated Technical Skills section",
            "Group languages, frameworks, libraries, and tools clearly so ATS parsers index them.")
    if not sections.get("projects"):
        add("High", "Projects", "Add a Projects section with technical deliverables",
            "Include 2-4 concrete projects with stack tags, what you built, and measurable outcomes.")
    if not sections.get("education"):
        add("High", "Education", "Include an Education section",
            "State your degree/program, institution, graduation/expected dates, and relevant coursework.")
    if not sections.get("summary"):
        add("Low", "Formatting", "Consider a concise 2-3 line Summary/Profile",
            "A brief summary focused on your target track helps human reviewers scan fit quickly.")
    if not sections.get("certifications"):
        add("Medium", "Certifications", "Include verified certifications or training",
            "Listing relevant technical certificates adds credibility for entry-level candidates.")
    if not sections.get("experience"):
        add("Medium", "Experience", "Highlight internships, freelance, or applied work",
            "If you lack formal roles, document internships, open-source contributions, or audit/ops work.")

    if not score_data.get("has_bullets"):
        add("Medium", "Formatting", "Use concise bullet points instead of dense paragraphs",
            "Bullet points starting with strong action verbs improve ATS parsing and readability.")

    # Length & impact checks
    word_count = int(score_data.get("word_count", 0))
    if word_count < 220:
        add("Medium", "Completeness", "Expand project and coursework descriptions",
            f"Your resume has {word_count} words. Aim for 300-750 words for a strong single-page CV.")
    elif word_count > 1050:
        add("Medium", "Completeness", "Trim content to improve readability",
            f"Your resume has {word_count} words. Condense filler so key achievements stand out on 1 page.")

    if int(score_data.get("quantified_metrics_count", 0)) < 2:
        add("Medium", "Impact", "Add quantified outcomes where truthful",
            "Use real numbers (dataset size, number of features, branches audited, modules built) without overclaiming.")

    if int(score_data.get("action_verb_count", 0)) < 4:
        add("Low", "Writing", "Start bullets with stronger technical action verbs",
            "Prefer verbs like Built, Implemented, Analyzed, Evaluated, Automated, or Deployed.")

    # ATS Role keyword checks
    missing_req = ats_data.get("missing_required", [])
    missing_pref = ats_data.get("missing_preferred", [])
    role_name = ats_data.get("mode", "your target role")

    if missing_req:
        top_missing = ", ".join(missing_req[:6])
        add("High", "ATS Keywords", f"Address missing core keywords for {role_name}",
            f"Only add skills you genuinely know or have practiced. Missing core terms: {top_missing}.")
    if missing_pref and len(missing_req) <= 3:
        top_pref = ", ".join(missing_pref[:5])
        add("Low", "ATS Keywords", "Consider strengthening secondary role keywords",
            f"Optional skills that appear frequently in {role_name} descriptions: {top_pref}.")

    # Sort High -> Medium -> Low
    order = {"High": 0, "Medium": 1, "Low": 2}
    suggestions.sort(key=lambda item: order.get(item["priority"], 3))

    if not suggestions:
        add("Low", "Quality", "Strong baseline alignment",
            "Your resume covers core structure, skills, and role keywords. Proofread links and verify accuracy before submitting.")

    return suggestions
