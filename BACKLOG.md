# BACKLOG — tax-calcs
Priority order, top = next. Agent takes the top unchecked Agent item that isn't blocked.
Check off in the same commit that finishes it, with evidence. Never delete items; mark dropped ones `[x] ~~...~~ dropped: why`.
Every task: `python -m pytest -q tests` passes; new math gets hand-checked tests; every number sourced in data/rules_2026.json.

## Agent

- [x] T2 — Primary-source rules for overtime, tips, senior deductions, SE tax. Evidence: data/rules_2026.json + taxcalc.py + 13 passing tests (5aec93a).

- [x] P1 T3 — No tax on overtime calculator (14k) + overtime tax refund calculator (3.1k): page, server-rendered worked example, math + sources shown, in sitemap. Done when route renders numbers in raw HTML and tests cover the deduction cap/phase-out. Evidence: /no-tax-on-overtime-calculator (app.py overtime_calculator, templates/overtime_calculator.html). One URL serves both keywords (refund section on same page, no duplicate). GET form = server-rendered results for any input. tests/test_pages.py checks raw HTML for worked-example numbers ($4,200 / $6,754.80 / $5,830.80 / $924.00) + sitemap; tests/test_taxcalc.py adds cap/phase-out/FICA cases. 21 tests pass (2026-12-03).

- [x] P1 T4a — No tax on tips calculator (1.1k). Split from T4 on 2026-12-03 (see QUESTIONS.md). Evidence: /no-tax-on-tips-calculator (app.py tips_calculator, templates/tips_calculator.html), in sitemap, linked from /all-calculators and the overtime page. tests/test_pages.py checks raw-HTML worked example ($2,380.00 / $590.00 / $1,790.00), $25k per-return cap, phase-out, sitemap. 26 tests pass (2026-12-03).

- [x] P1 T4b — New senior deduction calculator (1.5k). Evidence: /senior-tax-deduction-calculator (app.py senior_calculator, templates/senior_calculator.html), in sitemap + /all-calculators, linked from overtime/tips pages. Engine: taxcalc.taxable_social_security (26 USC 86 tiers, $25k/$32k base, $34k/$44k adjusted, 85% cap) + other_income (no FICA) + 63(f) extra 65+ deduction ($2,050 single/HOH, $1,650 per spouse; Rev. Proc. 2025-32 sec. 4.14(3), read 2026-12-04 at irs.gov/irb/2025-45_IRB). 7 hand-checked engine tests + 5 page tests (raw-HTML worked example $11,300 taxable SS / $2,530.00 → $1,810.00 / $720.00 saved). 38 tests pass (2026-12-04).

- [x] P1 T6 — Indexing fix. Evidence: /robots.txt (Allow all, Disallow /calculate, Sitemap line); sitemap lists all 3 new calculators + /all-calculators + 51 state pages; state pages server-render a sourced federal + FICA example (MFJ $150k: $117,800 taxable → $15,340 tax, $11,475 FICA, $123,185 before state tax) in raw HTML, results panel no longer hidden; state tax server-rendered only when a state has `source` + `verified` (none yet, T8); all 51 state pages link the overtime, tips and senior calculators. JS recalculation browser-checked. tests/test_pages.py +6 tests; 44 pass (2026-12-04).

- [x] P1 — Hide unverified state tax on Calculate: static/calculator.js shows the state tax line only for states with source + verified in states.json; others show "(State) tax not included yet". Test for an unverified and (fixture) verified state. Done when tests pass. Evidence: enforced server-side — /calculate (app.py) applies state tax only when state_is_verified(), returns state_verified + state_name, state_tax=null otherwise; static/js/calculator.js shows "Idaho tax not included yet" + label "(Idaho tax not included)", chart drops the state slice; /compare shows "Not included yet" + explanatory note. 3 new tests (unverified Idaho, fixture-verified Arizona, JS/compare markup); 47 pass. Browser-checked Idaho $80k → "Idaho tax not included yet", take-home $68,640 (2026-12-05).

- [ ] P1 — Re-check overtime phase-out rounding against the final IRS Schedule 1-A instructions (WebSearch then WebFetch). Store quote + URL in rules_2026.json. Done when sourced or corrected with a test. blocked: 2026-12-05 confirmed cap + $150k/$300k thresholds from the 2025 Form 1040 instructions (quote in rules_2026.json); the rounding wording is only on Schedule 1-A form lines 19-20 and the form PDF (irs.gov/pub/irs-pdf/f1040s1a.pdf) can't be fetched in unattended runs (draft PDF redirect refused). Retry in an attended session or when a search result serves the form as HTML.

- [x] P1 — Affiliate research for T7 (deadline 2027-01-15): which tax-software companies pay referral commissions (TurboTax, H&R Block, TaxAct, FreeTaxUSA, Cash App Taxes, TaxSlayer); network (Impact, CJ, direct), rate, signup URL, approval requirements. Write the top 2 as a TO DO in QUESTIONS.md with exact signup steps (Writing for Brock). Done when the TO DO exists with sources. Evidence: docs/affiliate_research.md (9 programs, official vs secondary sources, seen 2026-12-05); TO DO in QUESTIONS.md for FreeTaxUSA (CJ, 15%, 90-day cookie, freetaxusa.com/affiliate) + TaxAct (CJ, per-registration, taxact.com/alliance/affiliate-overview), TurboTax optional on same CJ account (2026-12-05).

- [ ] P1 — Add affiliate links to the 3 calculator pages (labeled, no pressure copy, current-tax-year tracking links). blocked: Brock's CJ approval (QUESTIONS TO DO 2026-12-05).

- [ ] P1 T8 — Re-source data/states.json: 2026 brackets + state standard deductions/exemptions, source URL + verified date per state; state tax on state taxable income. Start with top-impression states and Idaho. One commit per batch of ~10 states. Done when every income-tax state has source + date.
  - Batch 1 done 2026-12-05: engine now taxes state taxable income (taxcalc.state_income_tax: AGI − state std deduction − exemptions, IL AGI cutoff); Illinois, North Carolina, Michigan, Pennsylvania verified with quoted primary sources; state pages show the state math, sources and "not included" list; JS updates it. Evidence: tests/test_state_tax.py (7 hand-checked tests), 54 pass; browser: Illinois single $80k → $3,815 state tax. Held states + gaps: docs/state_research.md.
  - Batch 2 done 2026-12-05: 9 no-income-tax states (AK, FL, NV, NH, SD, TN, TX, WA, WY) verified with quoted primary sources (state revenue dept, statute or constitution); pages show $0 state tax + source; WA's 2028 tax on income over $1M noted. Evidence: tests/test_state_tax.py +3 tests, 57 pass. Remaining: 38 income-tax entries (37 states + DC) (see docs/state_research.md; ID/AZ/CO/IN/KY/MA researched, held for listed gaps).
  - Batch 3 done 2026-12-05 (run 3): Georgia (4.99% 2026, $15k/$30k), Mississippi (4% over $10k, exemption by filing status), Virginia (2–5.75% brackets, $8,750/$17,500, $930/person), Oklahoma (0–4.5% brackets checked against the official 2026 schedule) verified with quoted primary sources; engine accepts per-status exemptions; graduated states' math says 'taxed at the 2026 brackets'. Evidence: tests/test_state_tax.py +5 hand-checked tests, 62 pass. OH, IA, LA held (docs/state_research.md).
  - Batch 4 done 2026-12-05 (run 3): Missouri verified (2026 brackets 0–4.7%, federal standard deduction, deduction for part of federal income tax by AGI tier with $5k/$10k cap, $1,400 head-of-household exemption); engine supports a state deduction for federal tax. Evidence: +2 tests (64 pass), browser: MO single $80k → $2,761. Coverage now 18 of 51 verified; 24 not yet researched listed in docs/state_research.md.
  - Batch 5 done 2026-12-05 (run 4): engine supports a flat state personal credit (taken off the tax, never below $0) and a standard-deduction phase-out by income; California (2026 FTB schedules, $5,900/$11,800, $158/$316 exemption credit, extra 1% over $1M) and Minnesota (2026 brackets, $15,300/$30,600/$23,000, deduction cut over $244,400, max 80%) verified with quoted primary sources. Evidence: tests/test_state_tax.py +4 tests (68 pass); /calculate CA single $80k → $3,065.12. NY, MD, UT, WI researched and held (one 2026 number each still unpublished; docs/state_research.md).

- [ ] P2 T5 — Gig/1099 set: doordash (1k), uber, s corp (1k), quarterly estimated tax. One commit per calculator.

- [ ] P2 — Nevada income tax calculator page (6.8k, KD2): no state income tax; show federal + FICA. Done when live in sitemap.

- [ ] P3 — Thin state pages: merge/noindex plan for the 51 state pages (redirect plan required before removing any). Done when plan is in QUESTIONS.md for Brock.

## Brock

- [x] Merge the agent/work PR + PA deploy. Done: hourly PA task deploys main (verified 2026-12-04).

- [ ] T7 monetization: apply to tax-software affiliate programs (TO DO in QUESTIONS.md: FreeTaxUSA + TaxAct via CJ); ads once traffic qualifies.
