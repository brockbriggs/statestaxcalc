# Design loop (identical in every repo — edit the copy in the SEO Master project, not here)

Goal: a visitor gets their answer and the next step as fast as possible, on a phone, with no thinking.
SEO brings them in; design decides whether they use the tool and take the money step.

Files:
- `docs/DESIGN.md` — this site only: how to serve locally, audit log (scorecards by date), benchmarks, plan (rules, page anatomy, components).
- `BACKLOG.md` → `## Design` section — design tasks, ranked. Separate from `## Agent`.
- `docs/design/shots/<YYYY-MM-DD>/` — screenshots (JPEG). Delete folders older than 30 days at each refill; git history keeps them.
- `scripts/shots.py` — takes the screenshots and runs quick checks. `python3 scripts/shots.py --help`.

## The cycle

1. AUDIT → 2. RESEARCH → 3. PLAN → 4. TASKS → 5. BUILD (nightly) → back to 1 when the trigger fires.

### Trigger (checked by every Monday refill)
Run stages 1–4 when ANY is true: `docs/DESIGN.md` has no audit yet; the `## Design` section has 0 unchecked items;
the newest audit in `docs/DESIGN.md` is 28+ days old. Otherwise skip to stage 4 (top up tasks from the existing plan).

### 1. Audit
- Serve the site locally exactly as `docs/DESIGN.md` → "Serve locally" says, then:
  `pip install --break-system-packages -q playwright` and
  `python3 scripts/shots.py --base <url> --out docs/design/shots/<today> --label audit <routes...>`
  Routes = the "Audit pages" list in `docs/DESIGN.md` (one per page template, plus the top 3 pages by GSC clicks if known).
- Open every `*-phone-top.jpg` and `*-desktop-top.jpg` with the Read tool and look at them. The JSON lines flag
  sideways scrolling, a missing H1 or call to action on the first phone screen, and page weight.
- Score each line 0 (bad), 1 (partly), 2 (good) for the site as a whole:

| # | Line | 2 means |
|---|---|---|
| 1 | Answer first | The main number, result or action is on the first phone screen of every audited page |
| 2 | Next step | One clear button tied to how the site earns money, on the first screen and right after the result |
| 3 | Fewest steps | Inputs prefilled with a typical case; result shows without a submit click; ≤ 4 fields before the first result |
| 4 | Show, don't tell | A drawing, chart, preview or photo wherever it explains faster than text |
| 5 | Scannable | No paragraphs packed with numbers; headings state the answer; phone tables hide no columns |
| 6 | Trust | Sources, dates and who is behind it are visible; no claim the site can't back up |
| 7 | One look | One set of colors, fonts and spacing; phone header is one row; ≤ 6 nav items |
| 8 | Fast and self-contained | No CSS/JS from outside CDNs; HTML + CSS + JS under 300 KB per page |

- Append to `docs/DESIGN.md` → "Audit log": date, the 8 scores, total /16, and the top 5 problems, each with the page and the screenshot path.
  Compare with the previous audit: name any line that did not improve after its tasks shipped, and why.

### 2. Research (what good looks like)
- Unattended runs cannot screenshot other sites (the network blocks them). Instead:
  Ahrefs `serp-overview` for the 2 head keywords in `docs/DESIGN.md` → "Benchmarks" (organic only, top 8, ≤ 300 units),
  then WebSearch each keyword and WebFetch the top 3 non-forum results that appear there.
  Note for each: what is on its first screen, how many inputs before a result, the main button, any visual.
- Add new patterns to "Benchmarks" (site, why it matters, what to take). Don't rewrite entries from earlier audits.
- Visual benchmarks (screenshots of competitors) come from an interactive chat: Brock says "design research <site>".

### 3. Plan
- Update "Plan" in `docs/DESIGN.md`: rules, page anatomy (top to bottom, per template), components.
- Change colors or fonts only here, at audit time, and only to fix a scored problem. Never mid-cycle.

### 4. Tasks (every Monday refill, audit or not)
- The `## Design` section must hold at least 6 unchecked, unblocked items when the refill ends.
- Rank by: pages affected (a shared template beats one page) × points it can win on the scorecard × closeness to the money step.
- Each item: `- [ ] P1 Design: <change> — <template/file> — fixes line <#> — Done when: <what the screenshots must show>`.
- If the plan has fewer than 6 tasks left, run the audit now even if the trigger hasn't fired.
- The last item of every cycle is `Re-audit` (it triggers stage 1).

### 5. Build (every nightly run)
- Do ONE unblocked `## Design` item first, then `## Agent` items. It counts toward the run's task limit.
- Before you change anything: shots of the affected pages with `--label before`. After: same routes with `--label after`.
- Design only: never change a number, a formula, a source or the meaning of content in a design task.
  The repo's normal checks must still pass.
- Keep shots small: phone-top and desktop-top for the PR; phone-full only when the task changes layout below the first screen.
- Commit the shots. PR body, for each design task: a before/after table of the phone-top images, linked as
  `https://github.com/brockbriggs/<repo>/blob/<branch>/<path>?raw=true`, plus one line on what got better and which scorecard line it fixes.
- Check the item off with the screenshot paths as evidence. If the after-shot doesn't meet "Done when", it isn't done: fix it or leave it unchecked with a note.
