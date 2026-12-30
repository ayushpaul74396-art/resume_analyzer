"""Module 3: ATS Keyword Checker using spaCy/NLTK with TF-IDF & Safe Fallback."""

import json
import os
import re
from typing import Dict, List, Optional, Tuple

ROLES_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "roles.json")

# Built-in fallback stopwords so the analyzer works offline without NLTK downloads
FALLBACK_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
    "will", "with", "you", "your", "our", "we", "they", "their", "this", "these",
    "those", "or", "but", "not", "can", "should", "must", "have", "had", "been",
    "into", "over", "under", "using", "use", "used", "work", "working", "role",
    "experience", "strong", "knowledge", "understanding", "ability", "skills",
    "skill", "years", "year", "team", "good", "excellent", "well", "including",
    "etc", "such", "all", "any", "more", "most", "other", "new", "help", "like",
    "responsibilities", "requirements", "preferred", "required", "plus", "job",
    "candidate", "looking", "seeking", "position", "company", "build", "building",
    "develop", "developing", "across", "within", "through", "about", "who", "what",
}

# Lightweight synonym map for realistic ATS matching
SKILL_SYNONYMS = {
    "scikit-learn": ["sklearn", "scikit learn"],
    "machine learning": ["ml", "supervised learning", "unsupervised learning"],
    "nlp": ["natural language processing", "text mining"],
    "data preprocessing": ["data cleaning", "preprocessing", "missing-value", "feature scaling"],
    "exploratory data analysis": ["eda", "data exploration"],
    "data visualization": ["matplotlib", "seaborn", "plotly", "charts", "visualization"],
    "rest api": ["rest apis", "restful api", "restful apis", "api"],
    "ci/cd": ["cicd", "github actions", "continuous integration", "continuous deployment"],
    "postgresql": ["postgres", "neon postgresql"],
    "next.js": ["nextjs", "next.js 14"],
    "tailwind css": ["tailwind", "tailwindcss"],
    "node.js": ["nodejs"],
    "javascript": ["js"],
    "typescript": ["ts"],
    "cloud computing": ["cloud", "aws", "azure", "gcp"],
    "database": ["sql", "postgresql", "mysql", "sqlite", "prisma"],
    "evaluation": ["eval", "evals", "benchmark", "metrics", "validation"],
    "github": ["git/github"],
    "git": ["git/github", "version control"],
    "responsive design": ["responsive web", "responsive ui", "bootstrap", "tailwind"],
}

# Attempt optional spaCy and NLTK initialization cleanly
_SPACY_NLP = None
_NLTK_STOPWORDS = None
_NLP_BACKEND = "Built-in Regex + TF-IDF Tokenizer"

try:
    import spacy
    try:
        _SPACY_NLP = spacy.load("en_core_web_sm")
        _NLP_BACKEND = "spaCy (en_core_web_sm) + TF-IDF"
    except OSError:
        _SPACY_NLP = spacy.blank("en")
        _NLP_BACKEND = "spaCy (blank English) + TF-IDF"
except Exception:
    pass

try:
    import nltk
    from nltk.corpus import stopwords
    _NLTK_STOPWORDS = set(stopwords.words("english"))
    if "spaCy" not in _NLP_BACKEND:
        _NLP_BACKEND = "NLTK + TF-IDF"
    else:
        _NLP_BACKEND = _NLP_BACKEND + " + NLTK Stopwords"
except Exception:
    _NLTK_STOPWORDS = None


def get_nlp_status() -> str:
    return _NLP_BACKEND


def load_roles() -> Dict[str, Dict[str, object]]:
    with open(ROLES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _active_stopwords() -> set:
    if _NLTK_STOPWORDS:
        return _NLTK_STOPWORDS | FALLBACK_STOPWORDS
    return FALLBACK_STOPWORDS


def tokenize_clean(text: str) -> List[str]:
    """Tokenize text via spaCy if available, otherwise regex; strip stopwords."""
    sw = _active_stopwords()
    if _SPACY_NLP is not None:
        doc = _SPACY_NLP(text.lower())
        tokens = []
        for tok in doc:
            t = tok.text.strip()
            if len(t) > 1 and t not in sw and re.search(r"[a-z0-9]", t):
                lemma = tok.lemma_.strip() if tok.lemma_ else t
                tokens.append(lemma if lemma not in sw else t)
        return tokens
    raw = re.findall(r"[a-z0-9][a-z0-9+#./\-]*", text.lower())
    return [tok for tok in raw if len(tok) > 1 and tok not in sw]


def _term_present(term: str, lower_text: str) -> bool:
    """Check if a skill or any recognized synonym appears with safe boundaries."""
    candidates = [term.lower()] + [s.lower() for s in SKILL_SYNONYMS.get(term.lower(), [])]
    for cand in candidates:
        pattern = rf"(?<![a-z0-9]){re.escape(cand)}(?![a-z0-9])"
        if re.search(pattern, lower_text):
            return True
    return False


def _compute_tfidf_similarity(resume_text: str, reference_text: str) -> float:
    """Compute TF-IDF cosine similarity between resume and role/JD text."""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        matrix = vectorizer.fit_transform([resume_text, reference_text])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        return max(0.0, min(1.0, sim))
    except Exception:
        # Pure-Python Jaccard fallback
        r_set = set(tokenize_clean(resume_text))
        j_set = set(tokenize_clean(reference_text))
        if not j_set:
            return 0.0
        return len(r_set & j_set) / len(r_set | j_set)


def _literal_term_present(term: str, lower_text: str) -> bool:
    """Check exact literal phrase match (used when extracting skills directly from a custom JD)."""
    pattern = rf"(?<![a-z0-9]){re.escape(term.lower())}(?![a-z0-9])"
    return bool(re.search(pattern, lower_text))


def _extract_jd_keywords(jd_text: str, max_terms: int = 20) -> List[str]:
    """Extract key technical/domain phrases from a custom job description."""
    lower = jd_text.lower()
    roles = load_roles()
    vocab = set()
    for info in roles.values():
        vocab.update(info["required_skills"])
        vocab.update(info["preferred_skills"])

    # Match literal skills present in the JD (avoid injecting unmentioned parent synonyms)
    found_known = sorted(skill for skill in vocab if _literal_term_present(skill, lower))

    # Build a set of individual sub-words already covered by multi-word/hyphenated matched skills
    covered_parts = set()
    for skill in found_known:
        covered_parts.add(skill)
        for part in re.split(r"[\s\-/]+", skill):
            if part:
                covered_parts.add(part)

    # Add high-signal frequent tokens not already covered by matched skill phrases
    tokens = tokenize_clean(jd_text)
    freq: Dict[str, int] = {}
    for tok in tokens:
        if len(tok) >= 3 and not tok.isdigit() and tok not in covered_parts:
            freq[tok] = freq.get(tok, 0) + 1
    top_tokens = [
        word for word, _ in sorted(freq.items(), key=lambda x: (-x[1], x[0]))
    ]

    combined = found_known + top_tokens[: max(0, max_terms - len(found_known))]
    return combined[:max_terms]


def match_keywords(
    resume_text: str,
    target_role: str,
    custom_jd: Optional[str] = None,
) -> Dict[str, object]:
    """Compare resume against a target role profile or pasted job description."""
    roles = load_roles()
    lower = resume_text.lower()

    if custom_jd and custom_jd.strip():
        extracted = _extract_jd_keywords(custom_jd)
        required = extracted[:12]
        preferred = extracted[12:]
        reference_text = custom_jd
        mode = "Custom Job Description"
    else:
        if target_role not in roles:
            target_role = next(iter(roles.keys()))
        role_info = roles[target_role]
        required = list(role_info["required_skills"])
        preferred = list(role_info["preferred_skills"])
        reference_text = f"{target_role} {role_info['description']} " + " ".join(required + preferred)
        mode = target_role

    matched_req = [k for k in required if _term_present(k, lower)]
    missing_req = [k for k in required if not _term_present(k, lower)]

    matched_pref = [k for k in preferred if _term_present(k, lower)]
    missing_pref = [k for k in preferred if not _term_present(k, lower)]

    req_ratio = (len(matched_req) / len(required)) if required else 0.0
    pref_ratio = (len(matched_pref) / len(preferred)) if preferred else 0.0
    tfidf_sim = _compute_tfidf_similarity(resume_text, reference_text)

    # Weighted ATS compatibility score (0-100):
    # 60% required skills + 20% preferred skills + 20% TF-IDF semantic/lexical overlap (scaled)
    scaled_sim = min(1.0, tfidf_sim * 2.2)
    ats_score = round((req_ratio * 60) + (pref_ratio * 20) + (scaled_sim * 20))
    ats_score = max(0, min(100, ats_score))

    return {
        "mode": mode,
        "target_role": target_role,
        "ats_score": int(ats_score),
        "required_match_pct": round(req_ratio * 100),
        "preferred_match_pct": round(pref_ratio * 100),
        "tfidf_similarity_pct": round(tfidf_sim * 100, 1),
        "matched_required": matched_req,
        "missing_required": missing_req,
        "matched_preferred": matched_pref,
        "missing_preferred": missing_pref,
        "nlp_backend": get_nlp_status(),
    }
