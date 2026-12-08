"""Deterministic, profession-neutral resume/JD comparison utilities."""
import re
from collections import Counter
from typing import Any, Dict, List

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "of", "on", "or", "that", "the", "their", "to",
    "with", "will", "you", "your", "we", "our", "this", "they", "who", "looking",
    "seeking", "role", "candidate", "work", "working", "ability", "skills",
}
SECTION_NAMES = ("summary", "skills", "experience", "projects", "education", "achievements")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9+#./-]*")


def _tokens(text: str) -> List[str]:
    return [t.lower().strip(".,;:()[]{}") for t in WORD_RE.findall(text or "")]


def _flatten(value: Any) -> str:
    if isinstance(value, dict):
        return " ".join(_flatten(v) for v in value.values())
    if isinstance(value, (list, tuple, set)):
        return " ".join(_flatten(v) for v in value)
    return str(value or "")


def extract_terms(job_description: str, limit: int = 40) -> List[str]:
    """Return deterministic terms salient in the supplied JD."""
    words = [w for w in _tokens(job_description) if len(w) > 2 and w not in STOP_WORDS and not w.isdigit()]
    counts = Counter(words)
    # Preserve useful capitalization/acronym spelling from the source while matching case-insensitively.
    display = {w.lower(): w for w in WORD_RE.findall(job_description or "")}
    ranked = sorted(counts, key=lambda w: (-counts[w], -len(w), w))
    return [display.get(word, word) for word in ranked[:limit]]


def analyze(job_description: str, resume: Dict[str, Any]) -> Dict[str, Any]:
    jd = job_description or ""
    resume_text = _flatten(resume)
    terms = extract_terms(jd)
    resume_words = set(_tokens(resume_text))
    matched = [term for term in terms if term.lower() in resume_words]
    missing = [term for term in terms if term.lower() not in resume_words]
    keyword_score = round((len(matched) / len(terms) * 100) if terms else 0)

    present_sections = [name for name in SECTION_NAMES if resume.get(name)]
    structure_warnings = []
    if not resume.get("name"): structure_warnings.append("Missing candidate name")
    if not resume.get("contact_info"): structure_warnings.append("Missing contact information")
    if not resume.get("summary"): structure_warnings.append("Missing summary")
    if not any(resume.get(k) for k in ("experience", "projects")): structure_warnings.append("No experience or project history")
    if len(present_sections) < 3: structure_warnings.append("Resume has limited section structure")

    content_warnings = []
    if len(_tokens(resume.get("summary", ""))) < 10: content_warnings.append("Summary is very short")
    if not re.search(r"\d", resume_text): content_warnings.append("Add measurable outcomes where possible")
    if not re.search(r"\b(?:built|created|designed|developed|led|improved|managed|implemented|delivered|increased|reduced)\b", resume_text, re.I):
        content_warnings.append("Use action-oriented accomplishment statements")

    structure_score = max(0, 100 - len(structure_warnings) * 15)
    content_score = max(0, 100 - len(content_warnings) * 15)
    score = round(keyword_score * 0.6 + structure_score * 0.2 + content_score * 0.2)
    return {
        "score": score,
        "breakdown": {"keyword_match": keyword_score, "structure": structure_score, "content": content_score},
        "jd_terms": terms,
        "matched_keywords": matched,
        "missing_keywords": missing,
        "structure_warnings": structure_warnings,
        "content_warnings": content_warnings,
        "strengths": [f"Matches {len(matched)} of {len(terms)} extracted JD terms"],
        "improvements": content_warnings + [f"Address missing JD terms: {', '.join(missing[:5])}"] if missing else content_warnings,
    }
