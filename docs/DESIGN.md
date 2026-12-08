# DESIGN — statestaxcalc.com
How the loop works: docs/DESIGN_LOOP.md. This file: how to serve, audit log, benchmarks, plan.
YMYL: a design task never changes a tax number, rule or source. Tests must pass.

## Serve locally
`python3 -c "from app import app; app.run(port=8773)" &` → base `http://localhost:8773`.
Until the CDN files are self-hosted (Design task 1), pass these to shots.py after `cd /tmp/vend && npm i bootstrap@5.3.3 @fortawesome/fontawesome-free@6.5.1 chart.js@4.4.1`:
`--route "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css=/tmp/vend/node_modules/bootstrap/dist/css/bootstrap.min.css" --route "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css=/tmp/vend/node_modules/@fortawesome/fontawesome-free/css/all.min.css" --route "https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js=/tmp/vend/node_modules/bootstrap/dist/js/bootstrap.bundle.min.js" --route "https://cdn.jsdelivr.net/npm/chart.js=/tmp/vend/node_modules/chart.js/dist/chart.umd.js"`

## Audit pages
`/` `/no-tax-on-overtime-calculator` `/no-tax-on-tips-calculator` `/senior-tax-deduction-calculator` `/tax-calculator/idaho` `/compare/idaho-vs-utah` `/all-calculators`

## Audit log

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
Head keywords for research: "no tax on overtime calculator", "[state] income tax calculator".
| Site | Why it matters | What to take |
|---|---|---|
| jupid.com/overtime-tax-calculator | #2 "no tax on overtime calculator", ~8.4k visits/mo | Live results (no button); two hero numbers (take-home overtime, savings); 3 stats (effective rate, bracket, "deduction used $6,250 / $12,500"); a plain line on when the money arrives (refund vs W-4) |
| timesheets.com, turbotax blog | #7, #8 | Explainer around a simple calculator |
| nerdwallet.com mortgage calculator | Best-in-class calculator | Inputs left, result right; breakdown chart; summary stats |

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
