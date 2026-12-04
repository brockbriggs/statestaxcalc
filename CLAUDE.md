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

## Writing for Brock (QUESTIONS.md, PR body, any step Brock must do)
Brock owns this site but does not operate it. Assume he has read nothing: not the code, BACKLOG, STATE, earlier runs or earlier questions. He doesn't know file names, function names, task IDs (T4b, P1, C3), tool names, or jargon (cohort, parity, noindex, hub, drip, MAGI, WSGI, env var). Every item must make sense to a smart outsider in 2 minutes without opening anything else. If you must use a term, define it in the same sentence.

Ask less. Decide yourself anything technical, design, SEO, copy, or researchable, including when Brock answered "you decide" or "do the research". Log those as one plain line under "Decided (FYI)" with how to reverse it. Ask Brock only for: money and pricing, accounts and signups he must own (Stripe, affiliate programs, Google), legal/brand/reputation risk, things that can't be undone, or his personal preference.

Question format (open items at the top of QUESTIONS.md):
### <YYYY-MM-DD> — <plain-English title>
**What's going on:** 2–4 sentences: the situation, why it came up, what's at stake (traffic, money, risk, time).
**Decision needed:** one sentence, answerable with a letter.
**Options:**
- A) <option> — what happens: <impact on traffic, revenue, cost, Brock's time, risk>
- B) ...
**Recommendation:** <letter> — one line why.
**If no answer:** what the agent does meanwhile and when it will act anyway.
**Brock's answer:**

Brock to-do format (any step only Brock can do: PythonAnywhere, Stripe, Cloudflare, Google Search Console, affiliate signups, DNS):
### TO DO — <plain-English title> (~<minutes> min)
**Why:** what this unlocks and what happens if it's skipped.
**Steps:** numbered, starting from opening the website. Exact URL, exact button and menu names as they appear on screen, one action per step. Every command goes in its own code block, ready to paste. Say what he should see when it worked.
**If something looks wrong:** what an error looks like and what to paste back (into QUESTIONS.md under the item, or into a chat with Claude).
**Or:** "Open a Claude chat and say: <exact sentence>" when Claude can do it in Brock's browser.
PythonAnywhere steps always start: 1. Go to https://www.pythonanywhere.com and log in (username Brockhb93). 2. Click "Consoles" (top right). 3. Under "Start a new console", click "Bash". A black terminal opens. Paste each command below, press Enter, wait for the prompt ($) to come back before the next one. Never write "run X on PA" without these steps. If you don't know a detail (which virtualenv, which file), make the first step find it, then use it.

Before saying something is broken or "coming soon", check the live site and production endpoints (e.g. the /health URL); a local build without production env vars is not evidence.
PR body: start with "## Brock: what you need to do" — either "Nothing. Review and merge." or a list pointing to the TO DO items in QUESTIONS.md. Keep the technical detail below that.
QUESTIONS.md layout: TO DO items, then open questions, then "Decided (FYI)", then "Closed" (one line each: date, title, outcome). Move answered items to Closed after acting on them.

## Decision authority (unattended runs)
Make reasonable decisions yourself. Never stop to ask. Log anything that truly needs Brock in QUESTIONS.md using "Writing for Brock" above, with what you did meanwhile, then keep going. When in doubt, pick the option easiest to reverse.
Never: push to main, force-push, merge PRs, deploy, touch DNS/Cloudflare/PythonAnywhere/Stripe/paid accounts or production env vars, delete content without a redirect plan. Merging to main IS a deploy here; only Brock merges.

## Run protocol
Files: STATE.md (current truth, <= 60 lines, overwrite each run), BACKLOG.md (tasks; Agent section is yours), QUESTIONS.md (things for Brock).
1. Push access: if a push 403s, call add_repo(owner=brockbriggs, repo=<this repo>, access=push), then retry once.
2. Branch: at most one open agent PR to main at a time. If an open PR has a head branch starting with `agent/`, check it out and continue it. If not, create `agent/<YYYY-MM-DD>` from origin/main and open a new PR.
3. Read STATE.md, BACKLOG.md, answered items in QUESTIONS.md, and every comment on the open agent PR (`gh api repos/brockbriggs/<repo>/issues/<n>/comments` and `.../pulls/<n>/comments`). Requested changes come before new tasks.
4. Take the top unchecked Agent item whose `blocked:` note is clear. Skip only if blocked; say why in QUESTIONS.md.
5. Verify with this repo's checks (see Build / Rules above) before committing. A task is done only with evidence: passing check, file path, or URL.
6. One commit per task. Check the item off in BACKLOG.md in that same commit, with evidence.
7. Stop when: the run's task count is reached, no unblocked Agent items remain (never invent work), or the open PR already holds 6+ unreviewed tasks.
8. End: overwrite STATE.md, push the branch, create or update the PR (`gh api repos/brockbriggs/<repo>/pulls -f head=<branch> -f base=main ...`; update with `-X PATCH .../pulls/<n> -f body=...`). PR body = "## Brock: what you need to do" first (see Writing for Brock), then per task: what changed, why, how to verify; then "Questions logged"; then "Ahrefs units used".

## Quality + cost rules
- Quality over volume: one strong page beats five thin ones. No thin, duplicate, keyword-stuffed or fabricated content. Every number needs a source.
- Tie every task to the goal metric in STATE.md. If a task won't move it, deprioritize it and note why.
- Ahrefs: <= 3,000 units per nightly run, <= 10,000 per weekly refill. Lite plan caps 100 rows/call. Never use the regex filter (silently ignored, still billed); pass exact keywords to keywords-explorer-overview. Use one seed + simple filters.
- Research fan-out goes to subagents; bring back conclusions only.
- Web sources in unattended runs: WebFetch of a URL you typed yourself needs a human approval that nobody answers overnight. Always WebSearch first (e.g. `site:irs.gov schedule 1-A overtime`), then WebFetch a URL that appeared in those results. The shell (curl/pip to non-registry hosts) is blocked by the proxy; don't retry it.
