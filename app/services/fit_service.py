from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

import requests
from bs4 import BeautifulSoup

from .storage import load_profile, read_cv


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


@dataclass
class FitResult:
    score: float
    strengths: List[str]
    gaps: List[str]
    recommendation: str
    jd_title: str


def fetch_job_page_text(url: str) -> tuple[str, str]:
    res = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=25)
    res.raise_for_status()
    soup = BeautifulSoup(res.text, "html.parser")
    title = (soup.title.string or "").strip() if soup.title else "Job listing"
    text = soup.get_text(" ", strip=True)
    return title, text


def _extract_keywords(text: str) -> List[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9\+\#]{2,}", text.lower())
    stop = {"with", "from", "that", "this", "will", "have", "your", "years", "experience"}
    freq = {}
    for w in words:
        if w in stop:
            continue
        freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
    return [k for k, _ in ranked[:80]]


def evaluate_url_fit(url: str) -> FitResult:
    profile = load_profile()
    cv = read_cv().lower()
    roles = profile.get("target_roles", {}).get("primary", [])

    jd_title, jd_text = fetch_job_page_text(url)
    jd_text_l = jd_text.lower()
    jd_keywords = _extract_keywords(jd_text)

    role_hits = sum(1 for r in roles if any(token in jd_title.lower() for token in r.lower().split()))
    keyword_hits = sum(1 for k in jd_keywords[:30] if k in cv)

    # score from 1.0 to 5.0
    raw = 1.0 + min(2.0, role_hits * 0.7) + min(2.0, keyword_hits / 10.0)
    score = round(max(1.0, min(5.0, raw)), 1)

    strengths: List[str] = []
    gaps: List[str] = []
    for k in jd_keywords[:12]:
        if k in cv and len(strengths) < 5:
            strengths.append(f"Resume already reflects `{k}`.")
        elif k not in cv and len(gaps) < 5:
            gaps.append(f"JD emphasizes `{k}` but resume has weak/no mention.")

    recommendation = "Apply" if score >= 4.0 else "Do not apply unless strategic reason."
    return FitResult(
        score=score,
        strengths=strengths or ["General match found across core keywords."],
        gaps=gaps or ["No major gap detected in quick keyword scan."],
        recommendation=recommendation,
        jd_title=jd_title,
    )
