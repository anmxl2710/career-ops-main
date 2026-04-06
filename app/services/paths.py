from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data"
CONFIG_FILE = REPO_ROOT / "config" / "profile.yml"
CV_FILE = REPO_ROOT / "cv.md"
PORTALS_FILE = REPO_ROOT / "portals.yml"
PIPELINE_FILE = DATA_DIR / "pipeline.md"
APPLICATIONS_FILE = DATA_DIR / "applications.md"
SCAN_HISTORY_FILE = DATA_DIR / "scan-history.tsv"
REPORTS_DIR = REPO_ROOT / "reports"
OUTPUT_DIR = REPO_ROOT / "output"
