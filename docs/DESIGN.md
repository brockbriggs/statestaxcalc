# DESIGN — statestaxcalc.com
How the loop works: docs/DESIGN_LOOP.md. This file: how to serve, audit log, benchmarks, plan.
YMYL: a design task never changes a tax number, rule or source. Tests must pass.

## Serve locally
`python3 -c "from app import app; app.run(port=8773)" &` → base `http://localhost:8773`.
CSS/JS are self-hosted in static/vendor/ since 2026-12-08, so no --route flags are needed.

## Audit pages
`/` `/no-tax-on-overtime-calculator` `/no-tax-on-tips-calculator` `/senior-tax-deduction-calculator` `/tax-calculator/idaho` `/compare/idaho-vs-utah` `/all-calculators`

## Audit log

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
1. Result first on phone: a result card directly under the H1, filled with the worked example, updating as inputs change.
2. No Calculate buttons: recalculate on input; the server-rendered default result is complete (every line has a number).
3. Two hero numbers per calculator (what you keep, what the new law saves), then 3 summary stats, then the step table.
4. A breakdown bar (take-home / federal / state / FICA) on state and paycheck-style pages.
5. Keep the dark look and green accent; remove claims the site can't support.

### Calculator page, top to bottom
1. Header (as today). 2. H1 + one line. 3. Result card (hero numbers + stats), sticky mini-bar on phone while editing inputs.
4. Inputs (prefilled). 5. "How we got these numbers" steps with IRS sources. 6. When you get the money. 7. Related calculators.

### Components
result_card, stat_row with progress bar (deduction used of cap), breakdown_bar, sticky mini-result (phone).
