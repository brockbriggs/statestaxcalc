# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-09 (nightly h) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-08 GSC via Ahrefs (project 10840874), 2026-11-08..12-07: /tax-calculator/illinois 1,170 impr, 2 clicks, pos 10.2; oklahoma 331 impr, 1 click; new-york 577 impr pos 12.9; california 744 pos 36.6. New calculator pages not yet showing impressions.
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06/07 Ahrefs US (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; SE tax calc 8.4k; 1099 calc 7.3k; schedule 1-a 6.3k/KD3; social security tax calc 2.4k/KD8.
- 2026-12-08 Ahrefs (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators 157 kw, 579K/mo at KD<=20; missouri 7.8k, virginia 7.4k, wisconsin 6.8k, utah 5.9k.
- Ahrefs units: 2026-12-09 nightly 0, b–g 0, h 0. Workspace 156,133/200,000 used before 12-07 refill (resets 2026-12-29).

## Code state (2026-12-09 h)
- main @ PR #27 merged 2026-12-09. Hourly PA task deploys main within the hour of a merge. Brock merges by hand.
- Open agent PR: agent/2026-12-09-h — 4 tasks: page weight cut (design), Virginia paycheck, Missouri paycheck, Social Security tax calculator. 237 tests pass.
- 20 standalone calculators/guides + paycheck hub + 14 state paycheck pages (TX FL NV TN NH WY WA AK + CA IL NC GA VA MO); 35 of 51 state tax pages verified.
- Page weight: base.html loads static/vendor/bootstrap.purged.css (36 KB; scripts/purgecss.config.cjs, PurgeCSS 6.0.0) and no Bootstrap JS; tests/test_page_weight.py guards missing classes. static/vendor/bootstrap.min.css stays as the purge source; bootstrap.bundle.min.js and chart.umd.js are unused files.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+); state_items= adds WA PFML, WA Cares, AK UI, CA SDI. taxcalc.state_withholding: CA EDD Method B, IL IL-700-T, NC NC-30 (4.09%), GA Table E (4.99%), VA guide formula (Rev. 10/26: $8,750 std, $930/$800 exemptions, yearly tax rounded to dollar as in guide example), MO Form 4282 formula (no allowances; spouse-works flag; checked against 36 cells of the DOR 2026 table).
- Social Security: taxcalc.calculate(tax_exempt_interest=) counts it in the 86 test only; app.ss_worksheet = Pub. 915 (2026) Worksheet 1 lines 1–19.
- Child tax credit: taxcalc.child_tax_credit; 3+ children SS method not modeled. Schedule 1-A: taxcalc.schedule_1a (draft form). Trump account: taxcalc.trump_account.
- Held states (16, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL; need engine work — NY, OH, MA, IN, CO, IA.
- Not modeled: most credits (EITC, CDCC), MFS, blindness deduction, state subtractions, local taxes, Form 2210 penalty, capital losses, RMDs, car loan MAGI add-backs, Schedule 1 adjustments in the SS worksheet.

## Backlog
24 unchecked Agent items. Next: paycheck pages WI, UT (PA needs section 125 source; NJ needs SDI/FLI sources; OH school-district decision; MI 446 guide unreadable); 1099 threshold guide; dependent care FSA calculator; SALT calculator. Design next: live results on the GET calculators (overtime, tips, senior, car-loan, Trump account, now also Social Security). Recheck Schedule 1-A line numbers when the final 2026 form is posted. VA standard deduction drops to $3,000 after 2026 (guide p.5) — update for 2027.

## Blocked
- Affiliate links: FreeTaxUSA declined 2026-12-09; TaxAct pending (issue #10). Reapply FreeTaxUSA after 2027-02-15 with traffic numbers.
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-09 h: Bootstrap CSS purged to used classes, Bootstrap JS dropped. VA paycheck rounds the yearly tax to the dollar (as the guide's example does). MO formula accepted because it reproduces the DOR's own 2026 table. SS calculator example is a single 67-year-old (tax impact visible); new law framed as "did not change SS taxation".
- 2026-12-09 g: GA paycheck uses 4.99% (from May 11, 2026). Design re-audit 11/16.
- 2026-12-09 f: Schedule 1-A guide ships from the IRS draft form, labeled draft. PA paycheck page waits for a section 125 source.
- 2026-12-09 e: State paycheck pages use each state's official 2026 withholding method. Gambling page uses 90% and flags pending H.R. 10357.
- 2026-12-09 d: State conformity lists only states with an official state source.
- 2026-12-09 b: Phone layout = result first, then inputs, then math. WA/AK premiums use pay minus section 125 health (stated as assumption).
- 2026-12-09: 401(k) cuts income-tax withholding only; health premiums treated as section 125 (no FICA).
- 2026-12-08: 2026 mileage = 72.5¢ Jan–Jun + 76¢ Jul–Dec; car loan phase-out rounds UP.
- 2026-12-07: One calculator list (app.CALCULATORS) drives home/directory/state/sitemap/related links.
- 2026-12-05: A state is verified only when every number has a quoted primary source and the engine models its rules.
- 2026-11-30: All tax numbers live in data/rules_2026.json / data/states.json with a primary-source URL.

## Waiting on Brock
1. Review/merge PR for agent/2026-12-09-h (4 changes; live within the hour after merge).
2. TaxAct approval email from CJ (issue #10); optional TurboTax application.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
