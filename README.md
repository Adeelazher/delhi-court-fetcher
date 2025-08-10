# Task 1 — Court-Data Fetcher & Mini-Dashboard (Delhi High Court) - DEMO

**Court chosen:** Delhi High Court (https://delhihighcourt.nic.in/)

## What is included
- Flask demo app (app.py) with a simple form to input Case Type, Case Number, Filing Year.
- Parser uses `requests` + `BeautifulSoup` to fetch and attempt parsing publicly-accessible HTML.
- SQLite DB (`data.db`) logs queries and parsed results.
- `raw_responses/` stores raw HTML responses for each query.
- `templates/` contains basic HTML UI.
- `logs.txt` — basic logging produced by the app.

## CAPTCHA strategy
- Delhi High Court sometimes serves dynamic pages and may use anti-bot measures.
- This demo uses a **manual** strategy: the app fetches the page and saves the raw HTML; if a CAPTCHA is present, the user must open the saved raw HTML (download link) and solve the CAPTCHA manually in a browser session, then re-run using Playwright automation with user-provided cookies or use a CAPTCHA solving provider.
- For a hardened build, the README documents how to switch to Playwright (headful) to perform interactive flows and reuse session cookies.

## How to run (local)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=app.py
flask run
```

## Notes & Limitations
- The Delhi High Court site uses dynamic JS; the demo parser contains placeholder selectors (.party, .filing-date) — adjust these after inspecting actual pages.
- For production scraping consider Playwright for navigation and handling JS/CAPTCHA tokens.
- This demo stores raw HTML for auditability.

