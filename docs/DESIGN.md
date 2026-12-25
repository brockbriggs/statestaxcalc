# DESIGN — statestaxcalc.com
How the loop works: docs/DESIGN_LOOP.md. This file: how to serve, audit log, benchmarks, plan.
YMYL: a design task never changes a tax number, rule or source. Tests must pass.

## Serve locally
`python3 -c "from app import app; app.run(port=8773)" &` → base `http://localhost:8773`.
CSS/JS are self-hosted in static/vendor/ since 2026-12-08, so no --route flags are needed.

## Audit pages
`/` `/no-tax-on-overtime-calculator` `/no-tax-on-tips-calculator` `/senior-tax-deduction-calculator` `/tax-calculator/idaho` `/compare/idaho-vs-utah` `/all-calculators` `/paycheck-calculator/texas` `/doordash-tax-calculator` `/states-that-tax-overtime-and-tips` `/2026-tax-brackets` `/overtime-calculator` `/capital-gains-tax-calculator` `/w4-calculator` (last four added 2026-12-12 g)

## Audit log

### 2026-12-24 b — 13/16 (weekly refill; local build of main @ ec16bdb; GSC-top page set)
Pages (11): the 7 pages with the most Search Console impressions 2026-11-26..12-23 (/tax-calculator/texas 7,829, /florida 6,757, /illinois 973, /2026-tax-brackets 577, /tax-refund-calculator 455, /tax-calculator/oklahoma 320, /w4-calculator 148) + /, /no-tax-on-overtime-calculator, /senior-tax-deduction-calculator, /paycheck-calculator/texas. Run because the Design section had 3 unblocked items (stage 4), not the 28-day trigger. shots.py: no sideways scroll, H1 on every first screen, largest HTML 61 KB (overtime).

| # | Line | Score |
|---|---|---|
| 1 | Answer first | 2 |
| 2 | Next step | 1 |
| 3 | Fewest steps | 1 |
| 4 | Show, don't tell | 2 |
| 5 | Scannable | 1 |
| 6 | Trust | 2 |
| 7 | One look | 2 |
| 8 | Fast and self-contained | 2 |

Score 14 → 13: line 3 to 1. Not a regression in code: the next-step box (12-21) and email box (12-24) were added between the result and the form, and the audit now weighs the pages Google actually sends people to. Texas + Florida = 14,586 of 19,225 impressions, mostly for "tax calculator" (10,441 impr, pos 6.2) — people who came to type their own income.
Top problems:
1. State tax pages on phone: the "Your numbers" form sits about 2.5 screens down, below the result, the 5-row tax table, Compare, the email box and "Add to compare" (line 3). Shot: tax-calculator-texas-audit-phone-full.jpg (form at ~y 1,900 of a 375-wide page).
2. State paycheck pages on phone: same, the "Your pay" form is about 3 screens down (~y 2,250) under the per-check table, next steps and email box (line 3). Shot: paycheck-calculator-texas-audit-phone-full.jpg.
3. No-income-tax state pages (Texas, Florida): the subtitle reads "2026 federal and Texas rules, with the sources shown below." — the one fact searchers want ("Texas has no state income tax, so this is federal tax + FICA") is not said until the table row "$0" (line 5). The paycheck page already says it ("Texas has no state income tax on wages."). Shot: tax-calculator-texas-audit-phone-top.jpg.
4. /2026-tax-brackets: queries are for the tables ("married filing jointly tax brackets 2026" 242 impr at pos 1.0, 1 click), but the phone first screen is a single-filer example and the MFJ table is 4+ screens down; no next-step box at all (shots.py found no call to action), unlike /2027-tax-brackets (lines 2, 5). Shot: 2026-tax-brackets-audit-phone-top.jpg.
5. Still no money step (line 2): FlexOffers (Inbox #29 item 15) and AdSense (item 12) wait on Brock; TaxAct pending.
Did not improve: line 2 (needs an approved offer). Research (stage 2) skipped: Ahrefs API at 89% until 2026-12-29 (the 12-24 interactive Ahrefs UI sweep, data/raw/ahrefs_ui_gap_sweep_2026-12-24.md, covers the SERP: three DR 0–18 exact-match sites on page one of "overtime tax calculator"). Plan unchanged; rule 1 gets a clarification: result first, then the inputs, then next steps.
Shots: docs/design/shots/2026-12-24/*-audit-{phone-top,desktop-top,phone-full}.jpg.

### 2026-12-18 b — 14/16 (weekly refill; local build of main @ 5ac3468; money-first page set)
Pages (11): the 6 pages with the most Search Console impressions 2026-11-20..12-17 (/tax-calculator/illinois, /california, /new-york, /oklahoma, /no-tax-on-overtime-calculator, /senior-tax-deduction-calculator) + /, /w4-calculator, /tax-refund-calculator, /doordash-tax-calculator, /paycheck-calculator/texas. Run because the Design section had 3 unblocked items (stage 4), not the 28-day trigger. shots.py: no sideways scroll, H1 on every first screen, largest HTML 60 KB (overtime).

| # | Line | Score |
|---|---|---|
| 1 | Answer first | 2 |
| 2 | Next step | 1 |
| 3 | Fewest steps | 2 |
| 4 | Show, don't tell | 2 |
| 5 | Scannable | 1 |
| 6 | Trust | 2 |
| 7 | One look | 2 |
| 8 | Fast and self-contained | 2 |

Score 13 → 14: line 3 to 2 (every audited page now recalculates as you type; the last three form-first pages shipped 12-16 b).
Top problems:
1. State pages (Illinois, California, New York, Oklahoma = 2,538 of 3,495 impressions) — the next-step box sits below the 5-row tax table, two phone screens down; nothing to do after the number on the first screen (line 2). Shots: tax-calculator-{illinois,oklahoma}-audit-phone-top.jpg.
2. State and senior pages start ~100 px lower than the calculator pages (extra space above the H1 on phone) and state pages add a second subtitle line ("2026 federal and <State> rules, with the sources shown below.") above the example line (line 5). Shots: tax-calculator-illinois-audit-phone-top.jpg vs no-tax-on-overtime-calculator-audit-phone-top.jpg.
3. Gig pages: the breakdown bar pushed the next-step button below the first phone screen (12-12 trade-off); this is where a gig-app affiliate row will go (line 2). Shot: doordash-tax-calculator-audit-phone-top.jpg.
4. Senior page answers "standard deduction for seniors over 65" (GSC pos 15, and "tax deductions for seniors over 65" pos 9.3) only in a table below the calculator; the first screen shows no standard-deduction number (line 1/5). Shot: senior-tax-deduction-calculator-audit-phone-top.jpg.
5. Still no money step (line 2): TaxAct pending; Keeper/FlyFin/AdSense now asked of Brock (Inbox #29 items 11–12).
Did not improve: line 2 (needs an approved offer). Research (stage 2) skipped: Ahrefs at 88% until 2026-12-29. Plan unchanged.
Shots: docs/design/shots/2026-12-18b/*-audit-{phone-top,desktop-top}.jpg.

### 2026-12-15 c — 13/16 (weekly refill; local build of main @ b308433)
Pages: the 14 audit pages + 7 never or rarely audited calculators: /child-tax-credit-calculator, /gambling-winnings-tax-calculator, /w2-vs-1099-calculator, /tax-refund-calculator, /schedule-1-a, /mileage-deduction-calculator, /social-security-tax-calculator, /bonus-tax-calculator (21 routes after dropping a wrong /eitc-calculator URL — the page is /earned-income-credit-calculator; no sideways scroll, H1 on every first screen, largest HTML 93 KB on the tracker).
Run because the Design section had 3 unblocked items (stage 4: fewer than 6), not because of the 28-day trigger.

| # | Line | Score |
|---|---|---|
| 1 | Answer first | 2 |
| 2 | Next step | 1 |
| 3 | Fewest steps | 1 |
| 4 | Show, don't tell | 2 |
| 5 | Scannable | 1 |
| 6 | Trust | 2 |
| 7 | One look | 2 |
| 8 | Fast and self-contained | 2 |

Score rose 11 → 13: line 1 to 2 (overtime, capital gains, 401(k) withdrawal, quarterly, S corp now result-first; every audited phone-top shows a hero number, gambling's at the bottom edge) and line 4 to 2 (bracket ladder on /2026-tax-brackets, breakdown bars on paycheck/state/compare/gig pages).
Top problems:
1. /child-tax-credit-calculator, /gambling-winnings-tax-calculator and /w2-vs-1099-calculator still form-first with a Calculate/Compare button (line 3) and 7-line intros on gambling and W-2 vs 1099 (line 5). Already tasked (Design item 2026-12-14 refill). Shots: {child-tax-credit-calculator,gambling-winnings-tax-calculator,w2-vs-1099-calculator}-audit-{phone-top,desktop-top}.jpg.
2. 4–5 line intros before the result on /2026-tax-brackets, /mileage-deduction-calculator, /social-security-tax-calculator, /w4-calculator, /tax-refund-calculator (line 5). Shots: *-audit-phone-top.jpg.
3. Social Security, refund and child tax credit results are text-only where one bar would explain the split (taxable vs tax-free benefits; withheld + refundable credits → refund) (line 4).
4. /schedule-1-a opens with a callout and a long table; no outline of the form's parts (plan rule 6) (line 4). Shot: schedule-1-a-audit-phone-top.jpg.
5. Still no money step (line 2): next-step boxes are on every calculator, but the affiliate waits on TaxAct (Inbox #29 item 1).
Did not improve after its task shipped: line 2 (next-step boxes shipped 12-14; needs the affiliate). Line 3 stays 1 only because of the three pages in problem 1.
Shots: docs/design/shots/2026-12-15c/*-audit-{phone-top,desktop-top}.jpg. Research (stage 2) skipped: Ahrefs workspace at 88% (176,526 / 200,000, resets 2026-12-29), so no serp-overview calls. Plan unchanged (rules 1–6 still cover every problem).

### 2026-12-12 g — 11/16 (weekly refill; local build of main @ 61ed05f; scope widened)
Pages: the 10 audit pages + /tax-calculator/illinois + 10 high-volume calculators never audited before: /2026-tax-brackets, /w4-calculator, /tax-refund-calculator, /capital-gains-tax-calculator, /schedule-1-a, /overtime-calculator, /401k-withdrawal-tax-calculator, /quarterly-estimated-tax-calculator, /s-corp-tax-calculator, /child-tax-credit-calculator (21 routes; no sideways scroll, H1 on every first screen, largest HTML 90 KB on the tracker).
Run because the Design section had 1 unblocked item left (stage 4: fewer than 6 tasks), not because of the 28-day trigger. The drop from 15 is the wider page set, not a regression on the 11 pages audited before (those still score as on 12-12 b).

| # | Line | Score |
|---|---|---|
| 1 | Answer first | 1 |
| 2 | Next step | 1 |
| 3 | Fewest steps | 1 |
| 4 | Show, don't tell | 1 |
| 5 | Scannable | 2 |
| 6 | Trust | 2 |
| 7 | One look | 2 |
| 8 | Fast and self-contained | 2 |

Top problems:
1. Five calculators still use the old form-first layout with a Calculate button and a 6–10 line intro, so no number is on the first phone screen: /overtime-calculator ("overtime calculator" 17k/KD2), /capital-gains-tax-calculator (15k/KD5), /401k-withdrawal-tax-calculator (6k/KD6), /quarterly-estimated-tax-calculator, /s-corp-tax-calculator (lines 1, 3, 5). Shots: {overtime-calculator,capital-gains-tax-calculator,401k-withdrawal-tax-calculator,quarterly-estimated-tax-calculator}-audit-phone-top.jpg.
2. 20 calculators have no "What to do with this number" box (W-4, refund, child tax credit, brackets, EITC, SALT, AMT, bonus, gift, Roth, mileage, Social Security, Trump account, ...), so the result is a dead end (line 2). Affiliate still waits on TaxAct.
3. /2026-tax-brackets (186k/KD36) explains brackets in a 4-line sentence; a bar showing taxable income filling each bracket would explain it faster (line 4). Shot: 2026-tax-brackets-audit-phone-top.jpg.
4. W-4, refund, child tax credit and DoorDash result cards open with a 3–4 line example sentence before the number (line 5). Shots: {w4-calculator,tax-refund-calculator,child-tax-credit-calculator,doordash-tax-calculator}-audit-phone-top.jpg.
5. Still no money step anywhere (line 2), unchanged since 12-11 e; needs the affiliate.
Did not improve after its task shipped: line 2 (as 12-12 b). Research (stage 2) skipped: Ahrefs workspace at 88% (176,526 / 200,000 units, resets 2026-12-29), so no serp-overview calls.
Shots: docs/design/shots/2026-12-12g/*-audit-{phone-top,desktop-top}.jpg.

### 2026-12-12 b — 15/16 (re-audit, nightly chain run 2, local build of main @ da61d13)
Pages: the 10 audit pages + /tax-calculator/illinois (top GSC page) (11 routes; no sideways scroll, H1 on every first screen, largest HTML 90 KB on the tracker).

| # | Line | Score |
|---|---|---|
| 1 | Answer first | 2 |
| 2 | Next step | 1 |
| 3 | Fewest steps | 2 |
| 4 | Show, don't tell | 2 |
| 5 | Scannable | 2 |
| 6 | Trust | 2 |
| 7 | One look | 2 |
| 8 | Fast and self-contained | 2 |

Score rose 14 → 15: line 4 to 2 (breakdown bar now on paycheck pages, gig pages, state and compare pages; deduction-used bar on overtime/tips). Problems 2–5 of 12-11 b are closed (shots below).
Top problems:
1. Still no money step (line 2): next-step box has a green button, but it leads to our own pages; affiliate waits on TaxAct (Inbox #29 item 1). Shot: doordash-tax-calculator-audit-phone-top.jpg.
2. Tips page still shows the grey second heading "Tip Tax Calculator" under the H1 that overtime dropped 12-11 g (line 5, line 7). Shot: no-tax-on-tips-calculator-audit-phone-top.jpg.
3. State pages (Idaho, Illinois) put a 4-line example paragraph inside the result card before the number, and center the hero while every other calculator left-aligns it (lines 5, 7). Shots: tax-calculator-{idaho,illinois}-audit-phone-top.jpg.
4. Compare page: the salary box fills the first phone screen and the first take-home number sits at its bottom edge (line 1 partly). Shot: compare-idaho-vs-utah-audit-phone-top.jpg.
5. Texas paycheck intro is 4 phone lines plus a separate year line before the result card (line 5). Shot: paycheck-calculator-texas-audit-phone-top.jpg.
Did not improve after its task shipped: line 2 (button styling shipped 12-11 e; the money step still needs the affiliate).
Shots: docs/design/shots/2026-12-12b/*-audit-{phone-top,desktop-top}.jpg. Research (stage 2) skipped: Ahrefs keyword/SERP calls are off until the 2026-12-29 reset (workspace over 80%).

### 2026-12-11 b — 14/16 (weekly refill; local build of main @ 7ee7a6a)
Pages: the 7 audit pages + /tax-calculator/illinois (top GSC page) + /doordash-tax-calculator, /self-employment-tax-calculator, /states-that-tax-overtime-and-tips, /paycheck-calculator/texas (12 routes; no sideways scroll, H1 on every first screen, largest HTML 78 KB on the tracker).
Run because the Design section had 0 unblocked items (DESIGN_LOOP.md stage 4: plan had fewer than 6 tasks left), not because of the 28-day trigger.

| # | Line | Score |
|---|---|---|
| 1 | Answer first | 2 |
| 2 | Next step | 1 |
| 3 | Fewest steps | 2 |
| 4 | Show, don't tell | 1 |
| 5 | Scannable | 2 |
| 6 | Trust | 2 |
| 7 | One look | 2 |
| 8 | Fast and self-contained | 2 |

Score rose 13 → 14: line 1 back to 2 (gig pages now show the number on the first phone screen; checked DoorDash and self-employment, problem 2 of 12-10 h closed).
Top problems:
1. No money step and no button after the result (line 2): the next-step box is text links; the affiliate is still waiting on TaxAct (Inbox #29 item 1). Shot: doordash-tax-calculator-audit-phone-top.jpg.
2. Paycheck pages (36 of them) have no breakdown bar; only state and compare pages do (line 4). Shot: paycheck-calculator-texas-audit-phone-top.jpg.
3. /compare/idaho-vs-utah H1 is the generic "Compare Tax Burdens"; first screen is the salary box, and Idaho shows "not included" twice (lines 1, 5). Shot: compare-idaho-vs-utah-audit-phone-top.jpg.
4. Tracker page opens with a 7-line intro before the summary table (line 5). Shot: states-that-tax-overtime-and-tips-audit-phone-top.jpg.
5. Overtime page still shows a grey second heading "Overtime Tax Calculator" under the H1 (line 5). Shot: no-tax-on-overtime-calculator-audit-phone-top.jpg.
Did not improve after its task shipped: line 2 (next-step box shipped 12-10 g; needs the affiliate). Line 4 had no task last cycle.
Shots: docs/design/shots/2026-12-11b/*-audit-{phone-top,desktop-top}.jpg. Research (stage 2) skipped: Ahrefs workspace at 88% of the monthly plan (serp-overview off under the 80% rule) and the 12-08 benchmarks are 3 days old. Plan unchanged except rule 4 now names paycheck and gig pages.

### 2026-12-10 h — 13/16 (re-audit, local build of agent/2026-12-10-design)
Pages: the 7 audit pages + /tax-calculator/illinois, /about, /underpayment-penalty-calculator, /paycheck-calculator/new-jersey, /1099-tax-calculator, /blog/california-vs-texas-taxes-2026 (13 routes, no sideways scroll, H1 on every first screen).
| 1 Answer first | 2 Next step | 3 Fewest steps | 4 Show | 5 Scannable | 6 Trust | 7 One look | 8 Fast |
|---|---|---|---|---|---|---|---|
| 2 | 1 | 2 | 2 | 2 | 2 | 2 | 2 |

Score is 13: line 5 rose 1 → 2 (all-calculators grouped with blurbs, underpayment result is a 3-row table, tips/senior/blog intros short) and line 1 fell 2 → 1 on the 1099 page, which still showed an 8-line intro and the whole form before the number. That page was fixed in this same run (see Design item "1099 page"), so line 1 goes back to 2; the audit score above is as found. Line 2 stays 1: no money step until an affiliate is approved (Inbox #29 item 1).
Top problems:
1. No money step (line 2): the "What to do with this number" box exists on every calculator, but nothing earns money. Blocked on TaxAct. Shot: 1099-tax-calculator-after-phone-top.jpg.
2. The gig pages that share the 1099 page's old layout (DoorDash, Uber, self-employment) probably still put the form above the number; not shot this time. Check them next audit.
3. No audited page has a call-to-action-styled button on its first phone screen except the home page (shots.py first_screen_cta); the next-step box links are text links.
4. /all-calculators now has 4 groups but ~40 cards; the last group is long. Fine for now; split if a fifth theme appears.
Shots: docs/design/shots/2026-12-10h/ (*-audit-{phone-top,desktop-top}.jpg). Research (stage 2) not rerun: the 12-08 benchmarks are 2 days old.

### 2026-12-10 — 13/16 (re-audit, nightly d, local build of agent/2026-12-10-c)
Pages: the 7 audit pages + /tax-calculator/illinois (top GSC page) + newest templates (/about, /underpayment-penalty-calculator, /paycheck-calculator/wisconsin, /blog/california-vs-texas-taxes-2026).
| 1 Answer first | 2 Next step | 3 Fewest steps | 4 Show | 5 Scannable | 6 Trust | 7 One look | 8 Fast |
|---|---|---|---|---|---|---|---|
| 2 | 1 | 2 | 2 | 1 | 2 | 2 | 2 |

Up from 11: line 3 (every calculator updates as you type, prefilled example, no submit), line 6 (/about, honest state lines, blog numbers now come from the engine), line 8 (purged CSS, no Bootstrap JS: ~70–80 KB per page). Line 2 stays 1: the new "What to do with this number" box gives a clear next step, but nothing on the site is tied to money until an affiliate is approved (Inbox #29 item 1).
Top problems:
1. No money step (line 2): blocked on the TaxAct approval. The next-step box is only on 4 calculators + state pages; the 1099, self-employment, quarterly, DoorDash/Uber and paycheck pages end with related links. Shot: paycheck-calculator-wisconsin-audit-phone-top.jpg.
2. Tips and senior pages still open with 5–6 line intros, and the tips page shows "Tip Tax Calculator" as a full-size second heading (overtime was shortened 12-10 b; these two were not in that task) (line 5). Shots: no-tax-on-tips-calculator-, senior-tax-deduction-calculator-audit-phone-top.jpg.
3. Blog posts: the dark title block fills the first phone screen, and the first paragraph is a dense rule sentence; the template also sends no meta description (line 5). Shot: blog-california-vs-texas-taxes-2026-audit-phone-top.jpg.
4. /all-calculators is one flat list of ~28 same-looking buttons with no groups or one-line descriptions (line 5). Shot: all-calculators-audit-phone-top.jpg.
5. Underpayment penalty result: the explanation under the number is a 6-line paragraph with four amounts in it (line 5). Shot: underpayment-penalty-calculator-audit-phone-top.jpg.
Did not improve after its task shipped: line 2 — the next-step box shipped (12-10 c) but the score needs a money step; it can't move until the affiliate is live.
Shots: docs/design/shots/2026-12-10d/ (phone-top + desktop-top, 12 routes). Research (stage 2) not rerun: the 12-08 benchmarks are 2 days old.

### 2026-12-09 — 11/16 (re-audit, nightly g, local build of agent/2026-12-09-f)
Pages: the 7 audit pages + /tax-calculator/illinois (top GSC page) + the 3 newest templates (/paycheck-calculator/north-carolina, /schedule-1-a, /trump-account-calculator).
| 1 Answer first | 2 Next step | 3 Fewest steps | 4 Show | 5 Scannable | 6 Trust | 7 One look | 8 Fast |
|---|---|---|---|---|---|---|---|
| 2 | 1 | 1 | 2 | 1 | 1 | 2 | 1 |

Up from 10: line 1 (result card first on every calculator) and line 4 (stat row, breakdown bar, tax table). Line 5 drops 2 → 1: the pages added since 12-08 open with long paragraphs.
Top problems:
1. No step tied to money on any page: nothing after the result but related-calculator links (line 2). The affiliate is waiting on TaxAct (issue #10); until then the best next step is a labeled "what to do with this number" link (W-4, Schedule 1-A guide). Shots: home-audit-phone-top.jpg, tax-calculator-illinois-audit-desktop-top.jpg.
2. Pages weigh ~350 KB: full bootstrap.min.css 228 KB + bootstrap.bundle.min.js 80 KB + ~21 KB HTML + 24 KB own CSS/JS (line 8). Self-hosting fixed the outside hosts but not the size; the site uses a small part of Bootstrap.
3. Overtime, tips, senior, car-loan and Trump-account pages are GET forms: any change needs an "Update" tap, and overtime asks 5 fields (line 3). State pages already update as you type. Shot: no-tax-on-overtime-calculator-audit-phone-top.jpg.
4. Long text before the number: Trump account intro is 10 phone lines; overtime has a second heading ("Overtime Tax Calculator") under the H1 plus a 6-line intro; the NC paycheck example sentence is 5 lines and reads "1 number of allowance"; /schedule-1-a has 19 lines of intro + draft notice before the example (line 5). Shots: trump-account-calculator-, paycheck-calculator-north-carolina-, schedule-1-a-audit-phone-top.jpg.
5. Trust gaps: no page says who runs the site or how numbers are checked; /all-calculators promises "precise 2026 take-home pay" while 16 states are not included; the desktop nav shows "Compare States (0)", which pops an alert when empty (lines 6, 7). Shots: all-calculators-audit-phone-top.jpg, tax-calculator-illinois-audit-desktop-top.jpg.
Did not improve after its task shipped: line 8 — CDN links are gone (task done 12-08) but page weight is still over 300 KB.
Shots: docs/design/shots/2026-12-09g/ (phone-top + desktop-top, 11 routes). Research (stage 2) not rerun: the 12-08 benchmarks are 1 day old.

### 2026-12-08 — 10/16 (first audit, interactive, live site + local build)
| 1 Answer first | 2 Next step | 3 Fewest steps | 4 Show | 5 Scannable | 6 Trust | 7 One look | 8 Fast |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 2 | 1 | 2 | 1 |

Top problems:
1. On a phone the result is below the first screen on every calculator: overtime shows 5 inputs first; the Idaho page shows the form and a big green button (line 1).
2. State pages need a "Calculate 2026 Taxes" click, and the default result shows "Idaho State Tax: Click Calculate" instead of a number (line 3).
3. Home: a zip-code box with a "Compare states" button doesn't say what you'll get, and "Trusted by thousands of movers, retirees & high earners" is a claim the site can't back up (lines 1, 6).
4. No breakdown picture: take-home vs federal vs state vs FICA is a list of numbers (line 4).
5. Bootstrap, Font Awesome and Chart.js load from outside CDNs (line 8).
Shots: docs/design/shots/2026-12-08/

## Benchmarks
2026-12-08 research: Ahrefs SERPs (US) + each page read live. Rows below are from that pass.
Head keywords for research: "no tax on overtime calculator", "[state] income tax calculator".
| Site | Why it matters | What to take |
|---|---|---|
| jupid.com/overtime-tax-calculator | #2 "no tax on overtime calculator", ~8.4k visits/mo | Live results (no button); two hero numbers (take-home overtime, savings); 3 stats (effective rate, bracket, "deduction used $6,250 / $12,500"); a plain line on when the money arrives (refund vs W-4) |
| timesheets.com, turbotax blog | #7, #8 | Explainer around a simple calculator |
| smartasset.com/taxes/income-taxes | #1 "income tax calculator", ~210k visits/mo, DR 84 | A breakdown table: federal / FICA / state / local, each with marginal and effective rate, then take-home pay; advanced options (credits, dependents, pre-tax) folded away. Weak spot: every result reads "$--" until you press Calculate, so our prefilled, live result is an edge |
| turbotax.intuit.com taxcaster | #2 "income tax calculator", ~404k visits/mo | Brand trust; a multi-step flow. Not something to copy; shows how valuable this keyword is |
| nerdwallet.com mortgage calculator | Best-in-class calculator | Inputs left, result right; breakdown chart; summary stats |

Visual check 2026-12-08 (phone, Chrome): jupid (#2 "no tax on overtime calculator") puts its H1, a paragraph and the whole form before any result on a phone, so its answer is 2+ screens down. Result-first on phone beats the #2 page outright.

## Plan

### Rules
1. Result first on phone: a result card directly under the H1, filled with the worked example, updating as inputs change. (2026-12-24 b) On phone the order is: result card → the inputs → next-step box → email box → long tables; the inputs stay within the first two phone screens.
2. No Calculate buttons: recalculate on input; the server-rendered default result is complete (every line has a number).
3. Two hero numbers per calculator (what you keep, what the new law saves), then 3 summary stats, then the step table.
4. A breakdown bar (take-home / federal / state / FICA) on state, compare, paycheck and gig pages.
5. Keep the dark look and green accent; remove claims the site can't support.
6. (2026-12-12 g) Every calculator, old or new, uses .calc-layout + data-live + the next-step box; no page keeps a Calculate button. Guide pages (brackets, Schedule 1-A) get one picture of the rule (bracket ladder, form outline).

### Calculator page, top to bottom
1. Header (as today). 2. H1 + one line. 3. Result card (hero numbers + stats), sticky mini-bar on phone while editing inputs.
4. Inputs (prefilled). 5. "How we got these numbers" steps with IRS sources. 6. When you get the money. 7. Related calculators.

### Components
result_card, stat_row with progress bar (deduction used of cap), breakdown_bar, sticky mini-result (phone).
