from __future__ import annotations

import re
from dataclasses import dataclass
from io import BytesIO
from typing import List

from pypdf import PdfReader

from .storage import read_cv, write_cv


@dataclass
class ResumeOptimizationResult:
    optimized_markdown: str
    suggestions: List[str]


def extract_text_from_uploaded_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    chunks: List[str] = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    return "\n".join(chunks).strip()


def normalize_resume_to_markdown(raw_text: str) -> str:
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    if not lines:
        return ""
    name = lines[0]
    body = "\n".join(f"- {ln}" for ln in lines[1:])
    return f"# {name}\n\n## Raw Imported Content\n\n{body}\n"


def keyword_hits(text: str, keywords: List[str]) -> int:
    t = text.lower()
    return sum(1 for k in keywords if k.lower() in t)


def optimize_resume(cv_markdown: str, target_roles: List[str]) -> ResumeOptimizationResult:
    role_keywords = []
    for role in target_roles:
        role_keywords.extend(re.findall(r"[A-Za-z]+", role))
    role_keywords = [k for k in role_keywords if len(k) > 2]

    hits = keyword_hits(cv_markdown, role_keywords)
    suggestions = [
        "Use impact-first bullets: action + metric + business result.",
        "Add role-specific keyword variants (for ATS match).",
        "Keep summary to 2-3 lines with target role alignment.",
        "Prioritize projects/experience with measurable outcomes.",
    ]
    if hits < 8:
        suggestions.insert(0, "Increase target-role keyword coverage in Summary and Skills.")

    optimized = cv_markdown
    if "## Summary" not in optimized:
        optimized += "\n## Summary\n\nEntry-level candidate with practical AI/full-stack project impact.\n"
    if "## Skills" not in optimized:
        optimized += "\n## Skills\n\n- Python\n- SQL\n- Machine Learning\n- Data Analysis\n"

    return ResumeOptimizationResult(optimized_markdown=optimized, suggestions=suggestions)


def load_current_cv() -> str:
    return read_cv()


def save_cv(markdown: str) -> None:
    write_cv(markdown)
