from __future__ import annotations

from dataclasses import dataclass
from typing import List

from playwright.sync_api import sync_playwright

from .paths import DATA_DIR
from .storage import load_profile


@dataclass
class ApplyRunResult:
    steps: List[str]
    paused_before_submit: bool


def _candidate_defaults(profile: dict) -> dict:
    cand = profile.get("candidate", {})
    return {
        "name": cand.get("full_name", ""),
        "email": cand.get("email", ""),
        "phone": cand.get("phone", ""),
        "location": cand.get("location", ""),
        "linkedin": cand.get("linkedin", ""),
        "github": cand.get("github", ""),
    }


def run_apply_assistant(job_url: str, headless: bool = False) -> ApplyRunResult:
    profile = load_profile()
    defaults = _candidate_defaults(profile)
    steps: List[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(job_url, wait_until="domcontentloaded", timeout=60000)
        steps.append("Opened job URL.")

        fill_rules = [
            ("input[name*=name i], input[id*=name i]", defaults["name"]),
            ("input[type=email], input[name*=email i], input[id*=email i]", defaults["email"]),
            ("input[type=tel], input[name*=phone i], input[id*=phone i]", defaults["phone"]),
            ("input[name*=location i], input[id*=location i]", defaults["location"]),
            ("input[name*=linkedin i], input[id*=linkedin i]", defaults["linkedin"]),
            ("input[name*=github i], input[id*=github i]", defaults["github"]),
        ]

        for selector, value in fill_rules:
            if not value:
                continue
            loc = page.locator(selector).first
            if loc.count() > 0:
                try:
                    loc.fill(value)
                    steps.append(f"Filled field for selector: {selector}")
                except Exception:
                    continue

        # Safety guard: never submit automatically.
        submit_candidates = page.locator("button:has-text('Submit'), input[type=submit]")
        if submit_candidates.count() > 0:
            steps.append("Detected submit control and paused before submitting.")
        else:
            steps.append("No explicit submit control detected yet; paused for review.")

        page.bring_to_front()
        steps.append("Review the open browser manually, then submit yourself if correct.")
        browser.close()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    log_file = DATA_DIR / "apply-log.md"
    with log_file.open("a", encoding="utf-8") as f:
        f.write(f"\n## Apply run: {job_url}\n")
        for s in steps:
            f.write(f"- {s}\n")

    return ApplyRunResult(steps=steps, paused_before_submit=True)
