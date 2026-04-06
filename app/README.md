# Career-Ops Interactive App

Local Streamlit app for:
- Resume upload + optimization
- Job discovery using `portals.yml`
- URL fit scoring against your `cv.md` and `config/profile.yml`
- Apply assistant automation (always pauses before submit)

## 1) Install

From repo root:

```bash
cd app
pip install -r requirements.txt
python -m playwright install chromium
```

## 2) Run

```bash
cd app
streamlit run main.py
```

## 3) Pages

- **Resume Optimizer**: upload PDF, normalize, optimize, save `cv.md`
- **Job Finder**: runs scan and appends matches to `data/pipeline.md`
- **URL Fit Check**: evaluates job URL, shows score, can save report to `reports/`
- **Apply Assistant**: opens application page, fills common fields, pauses before submit

## Notes

- Uses your existing personal files:
  - `cv.md`
  - `config/profile.yml`
  - `portals.yml`
- Writes operational outputs to:
  - `data/pipeline.md`
  - `data/scan-history.tsv`
  - `reports/*.md`
  - `data/apply-log.md`
