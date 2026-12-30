"""Module 1: Resume Upload Parsing & Section Extraction."""

import os
import re
from typing import Dict, List


ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}

SECTION_PATTERNS = {
    "summary": [
        r"\b(summary|objective|profile|about me|research profile|career objective)\b"
    ],
    "education": [
        r"\b(education|academic background|academics|qualifications|coursework)\b"
    ],
    "skills": [
        r"\b(skills|technical skills|core competencies|tech stack|technologies|tools)\b"
    ],
    "projects": [
        r"\b(projects|academic projects|key projects|personal projects|ai/ml.*projects|programming projects)\b"
    ],
    "experience": [
        r"\b(experience|work experience|internships?|employment|professional experience|roles)\b"
    ],
    "certifications": [
        r"\b(certifications?|certificates?|training|technical training|courses|licenses)\b"
    ],
    "achievements": [
        r"\b(achievements?|awards?|honors?|publications?|competitions?)\b"
    ],
}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_pdf(filepath: str) -> str:
    """Extract text from PDF using pypdf."""
    from pypdf import PdfReader

    reader = PdfReader(filepath)
    pages_text: List[str] = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages_text.append(page_text)
    return "\n".join(pages_text)


def extract_text_from_docx(filepath: str) -> str:
    """Extract paragraph and table text from DOCX using python-docx."""
    from docx import Document

    doc = Document(filepath)
    parts: List[str] = []
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            parts.append(paragraph.text)
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)
    return "\n".join(parts)


def extract_text(filepath: str) -> str:
    """Dispatch text extraction based on file extension."""
    ext = os.path.splitext(filepath)[1].lower().lstrip(".")
    if ext == "pdf":
        text = extract_text_from_pdf(filepath)
    elif ext == "docx":
        text = extract_text_from_docx(filepath)
    elif ext == "txt":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    else:
        raise ValueError(f"Unsupported file type: .{ext}. Please upload PDF, DOCX, or TXT.")

    text = clean_raw_text(text)
    if not text.strip():
        raise ValueError(
            "No readable text could be extracted. If your PDF is a scanned image, "
            "convert it to a text-based PDF or DOCX before uploading."
        )
    return text


def clean_raw_text(text: str) -> str:
    """Normalize line endings and collapse excessive blank lines."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_contact_info(text: str) -> Dict[str, object]:
    """Detect email, phone number, GitHub, LinkedIn, and portfolio URLs."""
    email_match = re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", text)
    phone_match = re.search(
        r"(?:\+?\d{1,3}[\s\-.]?)?(?:\(?\d{3,5}\)?[\s\-.]?)?\d{3,5}[\s\-.]?\d{4,5}",
        text,
    )
    # Guard against matching standalone years like 2026-2027 as phone numbers
    phone_value = None
    if phone_match:
        digits = re.sub(r"\D", "", phone_match.group(0))
        if 10 <= len(digits) <= 13:
            phone_value = phone_match.group(0).strip()

    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_\-]+", text, re.I)
    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_\-]+", text, re.I)

    # Generic portfolio/personal links excluding common email/github/linkedin
    urls = re.findall(r"https?://[^\s)\],>]+", text)
    portfolio_urls = [
        u for u in urls
        if "github.com" not in u.lower() and "linkedin.com" not in u.lower()
    ]

    return {
        "email": email_match.group(0) if email_match else None,
        "phone": phone_value,
        "github": github_match.group(0) if github_match else None,
        "linkedin": linkedin_match.group(0) if linkedin_match else None,
        "portfolio": portfolio_urls[0] if portfolio_urls else None,
    }


def detect_sections(text: str) -> Dict[str, bool]:
    """Detect standard resume sections by checking line headers and fallback regex."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    header_candidates = [
        re.sub(r"[^A-Za-z0-9 /&\-]", "", line).strip().lower()
        for line in lines
        if len(line.split()) <= 6
    ]

    detected: Dict[str, bool] = {}
    for section, patterns in SECTION_PATTERNS.items():
        found = False
        for candidate in header_candidates:
            if any(re.search(pat, candidate, re.I) for pat in patterns):
                found = True
                break
        if not found:
            # Conservative fallback: only check uppercase-style headings or exact phrase + colon
            for line in lines:
                if any(
                    re.search(rf"^\s*[^\w]*{pat.strip('^$')}\s*[:\-]?", line, re.I)
                    for pat in patterns
                ):
                    if len(line.split()) <= 7:
                        found = True
                        break
        detected[section] = found
    return detected
