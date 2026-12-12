# statestaxcalc.com (tax-calcs)
Tax calculators for new federal deductions (overtime, tips, seniors) and gig/1099 workers. Current truth: STATE.md. Tasks: BACKLOG.md.

## Goal
5,000 organic clicks Jan–Apr 2027; display ads or tax-software affiliate live by 2027-01-15. New calculators must ship (merged + deployed) by 2027-01-05. Kill if < 500 clicks total by 2027-04-15.

## Audience
W-2 hourly workers, tipped workers, seniors and gig drivers trying to estimate what the 2025–2026 law changes mean for their refund or tax bill. Not tax experts; want a number and to trust it.

## Voice
Plain English, numbers first, math shown step by step with the IRS/statute source next to each rule. No advice language ("you should"); estimates, not tax advice.

## Run / test
- `pip install -r requirements.txt pytest`
- `python -m pytest -q tests` — must pass before every commit.
- `python app.py` — local dev server.

## Deploy (Brock only)
PythonAnywhere user `Brockhb93`, WSGI `wsgi.py`. An hourly PA task (at :17) pulls main and reloads, so a merge is live within the hour (verified 2026-12-04). Brock has nothing to run after merging.

## Rules
- Tax math lives in `taxcalc.py`; every number lives in `data/rules_2026.json` with a primary source URL (IRS, SSA, U.S. Code, state revenue dept). No unsourced numbers. YMYL: if a source can't be found, don't ship the number.
- Every calculator page shows its math and cites its sources.
- Server-render a worked example on every calculator page so Google sees numbers; JS only recalculates.
- `data/states.json` brackets are UNVERIFIED and partly stale (e.g. Idaho). Do not trust a state until it carries a source + verified date.
- State tax is currently applied to federal AGI with no state deductions (known gap, backlog T8).

## Talking to Brock
Brock owns this site but doesn't operate it; write for a smart outsider who has read nothing. Questions and to-dos for him are GitHub issues labeled `brock`, never a file. Before writing an issue, a PR body or any step Brock must do, read docs/WRITING_FOR_BROCK.md and follow it exactly.

## Decision authority (unattended runs)
Make reasonable decisions yourself. Never stop to ask. Anything that truly needs Brock becomes a `brock` issue (docs/WRITING_FOR_BROCK.md) saying what you did meanwhile; then keep going. When in doubt, pick the option easiest to reverse.
Never: push to main, force-push, merge PRs, deploy, touch DNS/Cloudflare/PythonAnywhere/Stripe/paid accounts or production env vars, delete content without a redirect plan. Merging to main IS a deploy here; only Brock merges.

## Run protocol
Files: STATE.md (current truth, <= 60 lines, overwrite each run), BACKLOG.md (tasks; Agent section is yours), DECISIONS.md (Decided FYI + Closed log). Brock's inbox: ONE issue per site titled `Inbox: <site>` (label `brock`), edited in place; see docs/WRITING_FOR_BROCK.md "Single inbox".
Brock merges PRs here by hand. GitHub runs the same checks on every PR (.github/workflows/checks.yml).
1. Push access: if a push 403s, call add_repo(owner=brockbriggs, repo=statestaxcalc, access=push), then retry once.
2. Branch: at most one open agent PR to main. If an open PR has a head branch starting with `agent/`, check it out and continue it. If not, create `agent/<YYYY-MM-DD>` from origin/main (add -b, -c if that name exists).
3. Read STATE.md, BACKLOG.md, every `brock` issue (open + recently closed) with its comments, and every comment on the open agent PR (`gh api repos/brockbriggs/statestaxcalc/issues/<n>/comments` and `.../pulls/<n>/comments`). Act on Brock's answers first (then comment "🤖 Done: ..." and close), then requested changes, then new tasks.
4. Take the top unchecked Agent item whose `blocked:` note is clear. If it's blocked on Brock, make sure one `brock` issue covers it.
4a. Design: take ONE unblocked `## Design` item in BACKLOG.md first, following docs/DESIGN_LOOP.md stage 5 (before/after screenshots with scripts/shots.py, shots in the PR body). It counts toward the run's task limit.
5. Verify with this repo's checks before committing. A task is done only with evidence: passing check, file path, or URL.
6. One commit per task. Check the item off in BACKLOG.md in that same commit, with evidence.
7. Stop when: the run's task count is reached or no unblocked Agent items remain (never invent work), or the open PR already holds 40+ unreviewed tasks (open Inbox items and a large PR never stop a run).
8. End: overwrite STATE.md, push the branch, create or update the PR (`gh api repos/brockbriggs/statestaxcalc/pulls -f head=<branch> -f base=main ...`; update with `-X PATCH .../pulls/<n> -f body=...`). PR body = "## Brock: what you need to do" first (links to open `brock` issues, or "Nothing."), then per task: what changed, why, how to verify; then "Brock issues opened/closed"; then "Ahrefs units used".

## Quality + cost rules
- Quality over volume: one strong page beats five thin ones. No thin, duplicate, keyword-stuffed or fabricated content. Every number needs a source.
- Tie every task to the goal metric in STATE.md. If a task won't move it, deprioritize it and note why.
- Ahrefs: <= 3,000 units per nightly run, <= 10,000 per weekly refill. Lite plan caps 100 rows/call. Never use the regex filter (silently ignored, still billed); pass exact keywords to keywords-explorer-overview. Use one seed + simple filters.
- Research fan-out goes to subagents; bring back conclusions only.
- Web sources in unattended runs: WebFetch of a URL you typed yourself needs a human approval that nobody answers overnight. Always WebSearch first (e.g. `site:irs.gov schedule 1-A overtime`), then WebFetch a URL that appeared in those results. The shell (curl/pip to non-registry hosts) is blocked by the proxy; don't retry it.

## Search log (required)
docs/SEARCH_LOG.md is the record of every demand/SERP/Ahrefs/GSC pull this repo has made. Before ANY keyword or SERP research (nightly, refill or interactive): read it, skip seeds already in the Ledger (60-day rule), and source new work from angles it lists as not done. After any pull: save the raw result under data/raw/ and add a Ledger row in the same commit, including dead ends. A refill that re-pulls a logged seed without a reason in DECISIONS.md is a defect.
