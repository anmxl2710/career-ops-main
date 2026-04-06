from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Iterable, List, Dict

import yaml

from .paths import (
    CONFIG_FILE,
    CV_FILE,
    PORTALS_FILE,
    PIPELINE_FILE,
    SCAN_HISTORY_FILE,
)


def ensure_file(path: Path, default_content: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(default_content, encoding="utf-8")


def load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def save_yaml(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def load_profile() -> dict:
    return load_yaml(CONFIG_FILE)


def load_portals() -> dict:
    return load_yaml(PORTALS_FILE)


def read_cv() -> str:
    if not CV_FILE.exists():
        return ""
    return CV_FILE.read_text(encoding="utf-8")


def write_cv(content: str) -> None:
    CV_FILE.write_text(content, encoding="utf-8")


def read_pipeline_lines() -> List[str]:
    if not PIPELINE_FILE.exists():
        return []
    return PIPELINE_FILE.read_text(encoding="utf-8").splitlines()


def ensure_pipeline_file() -> None:
    ensure_file(PIPELINE_FILE, "# Pipeline Inbox\n\n## Pending\n")


def parse_pipeline_urls(lines: Iterable[str]) -> set[str]:
    urls: set[str] = set()
    for line in lines:
        line = line.strip()
        if not line.startswith("- [ ]"):
            continue
        # format: - [ ] URL | company | title
        parts = line.replace("- [ ]", "", 1).strip().split("|")
        if parts:
            urls.add(parts[0].strip())
    return urls


def append_pipeline_jobs(jobs: List[Dict[str, str]]) -> int:
    ensure_pipeline_file()
    lines = read_pipeline_lines()
    existing = parse_pipeline_urls(lines)
    new_lines: List[str] = []
    added = 0

    for job in jobs:
        url = job["url"].strip()
        if not url or url in existing:
            continue
        company = job.get("company", "Unknown").strip()
        title = job.get("title", "Unknown role").strip()
        new_lines.append(f"- [ ] {url} | {company} | {title}")
        existing.add(url)
        added += 1

    if added > 0:
        text = "\n".join(lines).rstrip() + "\n" + "\n".join(new_lines) + "\n"
        PIPELINE_FILE.write_text(text, encoding="utf-8")
    return added


def ensure_scan_history() -> None:
    ensure_file(SCAN_HISTORY_FILE, "url\tfirst_seen\tportal\ttitle\tcompany\tstatus\n")


def append_scan_history(job: Dict[str, str], portal: str, status: str) -> None:
    ensure_scan_history()
    today = date.today().isoformat()
    line = (
        f'{job.get("url","")}\t{today}\t{portal}\t{job.get("title","")}\t'
        f'{job.get("company","")}\t{status}\n'
    )
    with SCAN_HISTORY_FILE.open("a", encoding="utf-8") as f:
        f.write(line)
