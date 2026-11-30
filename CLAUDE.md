# statestaxcalc.com

## Run / test
- `pip install -r requirements.txt pytest`
- `python -m pytest -q tests` — must pass before any push.
- `python app.py` — local dev server.

## Deploy
- Host: PythonAnywhere, user `Brockhb93`. WSGI entry: `wsgi.py`.
- Deploy = in a PA Bash console: `cd <repo dir> && git pull`, then Reload the web app (Web tab). Repo dir on PA not yet recorded — fill in.
- Claude pushes to GitHub; Brock (or a PA scheduled task) pulls. Work on branches; merge to `main` only when tests pass.

## Rules
- Tax math lives in `taxcalc.py`; every number lives in `data/rules_2026.json` with a primary source URL (IRS, SSA, U.S. Code, state revenue dept). No unsourced numbers.
- Every calculator page shows its math and cites its sources.
- Server-render a worked example on every calculator page so Google sees numbers.
- `data/states.json` brackets are UNVERIFIED and partly stale (e.g. Idaho). Do not trust until each state carries a source + verified date.
- State tax is currently applied to federal AGI with no state deductions.
