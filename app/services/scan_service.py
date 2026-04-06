from __future__ import annotations

import re
from typing import Dict, List

import requests
from bs4 import BeautifulSoup

from .storage import append_pipeline_jobs, append_scan_history, load_portals


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def _extract_company_from_url(url: str) -> str:
    clean = re.sub(r"https?://", "", url)
    host = clean.split("/")[0]
    return host.replace("www.", "").split(".")[0].title()


def _title_passes(title: str, positive: List[str], negative: List[str]) -> bool:
    t = title.lower()
    if not any(k.lower() in t for k in positive):
        return False
    if any(k.lower() in t for k in negative):
        return False
    return True


def _duckduckgo_search(query: str, max_results: int = 8) -> List[Dict[str, str]]:
    url = "https://duckduckgo.com/html/"
    res = requests.post(url, data={"q": query}, headers={"User-Agent": USER_AGENT}, timeout=20)
    res.raise_for_status()
    soup = BeautifulSoup(res.text, "html.parser")
    rows: List[Dict[str, str]] = []

    for a in soup.select("a.result__a"):
        href = a.get("href", "").strip()
        title = a.get_text(" ", strip=True)
        if not href or not title:
            continue
        rows.append({"url": href, "title": title, "company": _extract_company_from_url(href)})
        if len(rows) >= max_results:
            break
    return rows


def run_scan() -> Dict[str, object]:
    portals = load_portals()
    filters = portals.get("title_filter", {})
    positive = filters.get("positive", [])
    negative = filters.get("negative", [])
    search_queries = portals.get("search_queries", [])

    found: List[Dict[str, str]] = []
    relevant: List[Dict[str, str]] = []
    executed = 0

    for entry in search_queries:
        if not entry.get("enabled", True):
            continue
        executed += 1
        name = entry.get("name", "Query")
        query = entry.get("query", "")
        try:
            jobs = _duckduckgo_search(query)
        except Exception:
            continue
        for job in jobs:
            found.append(job)
            if _title_passes(job["title"], positive, negative):
                relevant.append(job)
                append_scan_history(job, name, "added_candidate")
            else:
                append_scan_history(job, name, "skipped_title")

    # URL dedup before pipeline append
    dedup: Dict[str, Dict[str, str]] = {}
    for job in relevant:
        dedup[job["url"]] = job
    relevant_unique = list(dedup.values())
    added = append_pipeline_jobs(relevant_unique)
    for job in relevant_unique:
        append_scan_history(job, "scan_run", "added" if added else "skipped_dup")

    return {
        "queries_executed": executed,
        "found_total": len(found),
        "relevant_total": len(relevant_unique),
        "added_to_pipeline": added,
        "jobs": relevant_unique,
    }
