# Writing for Brock (and how to ask him things)

Brock owns this site but does not operate it. Assume he has read nothing: not the code, BACKLOG, STATE, earlier runs or earlier questions. He doesn't know file names, function names, task IDs (T4b, P1, C3), tool names, or jargon (cohort, parity, noindex, hub, drip, MAGI, WSGI, env var). Every item must make sense to a smart outsider in 2 minutes without opening anything else. If you must use a term, define it in the same sentence.

## Ask less
Decide yourself anything technical, design, SEO, copy or researchable, including when Brock answered "you decide" or "do the research". Log those as one plain line under "Decided (FYI)" in DECISIONS.md with how to reverse it. Ask Brock only for: money and pricing, accounts and signups he must own (Stripe, affiliate programs, Google), legal/brand/reputation risk, things that can't be undone, or his personal preference.

## Brock's inbox = GitHub issues labeled `brock`
Every question or to-do for Brock is one GitHub issue in this repo with the label `brock`. Never put questions or to-dos in a file: files go stale across branches. He answers from the GitHub app with a comment ("B", "done", "approved", or free text), or by closing the issue.

- **Create:** first look for an open `brock` issue on the same topic and update it instead of opening a duplicate. `gh api repos/brockbriggs/<repo>/issues -f title="..." -f body="..." -f 'labels[]=brock'`. Create the label once if it's missing: `gh api repos/brockbriggs/<repo>/labels -f name=brock -f color=d93f0b`.
- **Title:** starts with `Decide:`, `To do:` or `Waiting:`. Add "(~N min)" for to-dos. Plain English.
- **Read at the start of every run:** all `brock` issues, open and recently closed, with their comments: `gh api "repos/brockbriggs/<repo>/issues?labels=brock&state=all&per_page=50"` and `gh api repos/brockbriggs/<repo>/issues/<n>/comments`. Comments you (the agent) wrote start with "🤖"; every other comment is Brock's.
- **Act on any answer the same run**, then comment "🤖 Done: <what you did, PR link>", close the issue if it's still open, and add one line to "Closed" in DECISIONS.md.
- **"done", "already did this", or Brock closing the issue means DONE.** Closing a `Decide:` issue without a comment means "go with your recommendation". Never reopen or re-ask it. If one detail is truly missing, comment one line asking only for that detail.
- **The PR body links every open `brock` issue** under "## Brock: what you need to do".

### Decide: issue body
**What's going on:** 2–4 sentences: the situation, why it came up, what's at stake (traffic, money, risk, time).
**Decision needed:** one sentence, answerable with a letter.
**Options:**
- A) <option> — what happens: <impact on traffic, revenue, cost, Brock's time, risk>
- B) ...
**Recommendation:** <letter> — one line why.
**If no answer:** what the agent does meanwhile and when it will act anyway.
**To answer:** comment the letter, or close this issue to accept the recommendation.

### To do: issue body (any step only Brock can do: PythonAnywhere, Stripe, Cloudflare, Google Search Console, affiliate signups, DNS)
**Why:** what this unlocks and what happens if it's skipped.
**Steps:** numbered, starting from opening the website. Exact URL, exact button and menu names as they appear on screen, one action per step. Every command goes in its own code block, ready to paste. Say what he should see when it worked.
**If something looks wrong:** what an error looks like and what to paste back as a comment.
**Or:** "Open a Claude chat and say: <exact sentence>" when Claude can do it in Brock's browser.
**When finished:** comment "done" (plus any output asked for) or just close this issue.

PythonAnywhere steps always start: 1. Go to https://www.pythonanywhere.com and log in (username Brockhb93). 2. Click "Consoles" (top right). 3. Under "Start a new console", click "Bash". A black terminal opens. Paste each command below, press Enter, wait for the prompt ($) to come back before the next one. Never write "run X on PA" without these steps. If you don't know a detail (which virtualenv, which file), make the first step find it, then use it.

### Waiting: issue body
For things Brock is waiting on from someone else (affiliate approvals, emails). Say what arrives, roughly when, and what to comment when it does.

## Before saying something is broken or "coming soon"
Check the live site and production endpoints (e.g. the /health URL); a local build without production env vars is not evidence.

## PR body
Starts with "## Brock: what you need to do": either "Nothing." (plus "This merges itself when checks pass." on auto-merge sites, or "Review and merge." otherwise) or a list of links to open `brock` issues. Technical detail below that.

## DECISIONS.md layout
"Decided (FYI)" (one line each: date, what, how to reverse), then "Closed" (one line each: date, issue title, outcome). No questions or to-dos in this file.
