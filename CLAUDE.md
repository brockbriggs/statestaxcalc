# statestaxcalc.com (tax-calcs)
Tax calculators for new federal deductions (overtime, tips, seniors) and gig/1099 workers. Current truth: STATE.md. Tasks: BACKLOG.md.

## Goal
5,000 organic clicks Jan–Apr 2027; display ads or tax-software affiliate live by 2027-01-15. New calculators must ship (merged + deployed) by 2027-01-05. Kill if < 500 clicks total by 2027-04-15.

## Monetization mandate (Brock, 2026-12-18; master: SEO Master project playbooks/monetization-mandate.md)
Work toward revenue, not page count. Pages are not the constraint; authority (links) and a way to get paid are. Portfolio goal: a couple hundred dollars a month. Every run and every refill asks first: "what is the shortest path to this site's first dollar, and what is blocking it?" and takes work in this order:
1. A working way to pay or be paid (checkout, lead form, listing offer, affiliate link that is approved and live).
2. Conversion of traffic the site already has.
3. Links and partnerships (drafted outreach, see below).
4. New pages, only where Search Console shows impressions to win.
A site with no traffic and no money path gets items 1 and 3, not more pages or design.
Agents may on their own: build offer, pricing, checkout and lead-capture code (payment and auth code goes on an `agent/major-<date>` PR that Brock merges), on-site experiments, email capture, prospect lists, drafted emails, affiliate research (programs that auto-approve or accept new sites).
Always through Brock (one Inbox item, one tap): sending any email; anything that spends money, signs or accepts terms, creates an account, or touches Stripe, DNS, hosting or production data; price changes on a live checkout (agent proposes the next ladder step, Brock applies it).
Outreach (OFF for this repo): never email or contact anyone until Brock says otherwise. Prospect lists and drafts as text in `data/outreach/` are fine; nothing is sent and no Gmail drafts are created.

Email draft format (Brock, 2026-12-28; every Gmail draft, every run; if outreach is OFF here, it applies the day it is turned on, and to draft text saved in the repo): a draft must be ready to send with no edits.
- Subject: only words the recipient should read. No square brackets, prospect names used as labels, "contact form at ...", status or notes to Brock.
- Nothing internal in the body either. If the prospect publishes no address, leave "To" empty and write where it goes (form or page URL) next to the draft's subject in `data/outreach/` and in the Inbox batch list.
- Always pass the message to create_draft / update_draft as `htmlBody` (simple `<div>` and `<br>`). Never pass only `body`: the Gmail connector then prints every web address as a long `https://www.google.com/url?q=...` string that the recipient sees.
- Show a short address (`example.com/page`) or plain words as the link text (`<a href="https://...">our price table</a>`). Never show a long address or a tracking address.
- Use as few links as the email needs, ideally one. Even in `htmlBody` the connector sends clicks through a Google "Redirect Notice" page. A stricter rule in this repo (such as no links at all) wins.
- Check every draft after saving it: get_draft with FULL_CONTENT; the subject has no `[` or `]`, and with the HTML tags removed the text has no `google.com/url`. Fix it before listing it in the Inbox.

Repo specifics: YMYL: tax figures stay sourced and dated; monetization never changes a calculation. Work: which ads or affiliate (payroll, tax software) programs accept a new site, email capture on calculators that already get traffic, and links to the overtime/tips/senior/paycheck pages. Deadline: ship the rest of the calculators by 2027-01-05.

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
4d. Dead ends (Brock, 2026-12-29): an item you tried or skipped and did not finish never stays open as it was. In the same commit, finish it, split off the part that can be done now, or add `blocked: <what would change the answer> (tried YYYY-MM-DD)` to its line. Two failed tries from the same source means block it; reopen only for a new source, a passed date or Brock's answer. A date block names the date. Why: the nightly and the Monday refill count every line without the word "blocked" as ready work, so exhausted items left open make the refill skip the week. Before writing STATE.md, if items are open but you judged none workable, block each with its reason. The refill does the reverse first: it reopens items whose date passed or whose answer arrived. Do not use the word "blocked" in the text of a ready item.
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
