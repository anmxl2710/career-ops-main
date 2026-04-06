from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Iterable

from .paths import REPORTS_DIR


def _next_report_number() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    nums = []
    for p in REPORTS_DIR.glob("*.md"):
        m = re.match(r"^(\d{3})-", p.name)
        if m:
            nums.append(int(m.group(1)))
    return (max(nums) + 1) if nums else 1


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return s or "job"


def save_fit_report(
    *,
    company: str,
    role: str,
    url: str,
    score: float,
    strengths: Iterable[str],
    gaps: Iterable[str],
    recommendation: str,
) -> Path:
    n = _next_report_number()
    num = f"{n:03d}"
    today = date.today().isoformat()
    slug = _slugify(company)
    path = REPORTS_DIR / f"{num}-{slug}-{today}.md"
    content = "\n".join(
        [
            f"# {role} @ {company}",
            "",
            f"**Score:** {score}/5",
            f"**URL:** {url}",
            "**PDF:** pending",
            "",
            "## Strengths",
            *[f"- {x}" for x in strengths],
            "",
            "## Gaps",
            *[f"- {x}" for x in gaps],
            "",
            "## Recommendation",
            recommendation,
            "",
        ]
    )
    path.write_text(content, encoding="utf-8")
    return path
