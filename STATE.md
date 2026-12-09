# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-09 (nightly b) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-08 GSC via Ahrefs (project 10840874), 2026-11-08..12-07: /tax-calculator/illinois 1,170 impr, 2 clicks, pos 10.2; oklahoma 331 impr, 1 click; new-york 577 impr pos 12.9; california 744 pos 36.6. New calculator pages not yet showing impressions.
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06/07 Ahrefs US (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; SE tax calc 8.4k; 1099 calc 7.3k; schedule 1-a 6.3k/KD3; 401k withdrawal 6k.
- 2026-12-08 Ahrefs (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators 157 kw, 579K/mo at KD<=20; texas 33k/KD0, florida 19k/KD0, nevada 6.0k, tennessee 5.8k, NH 1.3k, wyoming 0.8k.
- Ahrefs units: 2026-12-09 nightly 0, nightly b 0. Workspace 156,133/200,000 used before 12-07 refill (resets 2026-12-29).

## Code state (2026-12-09 b)
- main @ 88f53ec (PR #22 merged). Hourly PA task deploys main within the hour of a merge. Brock merges by hand.
- Open agent PR: agent/2026-12-09-b — 4 tasks: result-first phone layout + mini-bar (design), WA + AK paycheck pages, child tax credit calculator, overtime/tips title tuning. 174 tests pass.
- 15 standalone calculators + paycheck hub + 8 state paycheck pages (TX FL NV TN NH WY WA AK); 35 of 51 state tax pages verified.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+); state_items= adds employee premiums from rules_2026.json state_payroll (WA PFML 1.13% × 71.43% to $184,500; WA Cares 0.58% no cap; AK UI 0.50% to $54,200). No state income tax withholding yet.
- Child tax credit: taxcalc.child_tax_credit (Schedule 8812 order); not wired into other pages; 3+ children SS method not modeled.
- Layout: static/css/style.css .calc-layout (phone: result → inputs → math), templates/_minibar.html + static/js/minibar.js.
- Held states (16, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL; need engine work — NY, OH, MA, IN, CO, IA.
- Not modeled: most credits (EITC, CDCC), MFS, blindness deduction, state subtractions, local taxes, QBI limits beyond wage limit, Form 2210 penalty, capital losses, Roth/after-tax withdrawals, RMDs, car loan MAGI add-backs.

## Backlog
34 unchecked Agent items. Next: tips final regs, overtime FAQ, qualified overtime hourly mode, state overtime/tips conformity, senior page expansion. Design next: home page state picker + new-law cards.

## Blocked
- Schedule 1-A guide: 2026 form PDF unreadable in unattended runs (needs approval); retry in a daytime session or when HTML instructions appear.
- Affiliate links: FreeTaxUSA declined 2026-12-09 (no reason given); TaxAct pending (issue #10). Reapply FreeTaxUSA after 2027-02-15 with traffic numbers.
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-09 b: Phone layout = result card first, then inputs, then math; sticky mini-bar while editing. State page title is the H1.
- 2026-12-09 b: WA/AK paycheck premiums use pay minus section 125 health as the wage base (stated on page as our assumption).
- 2026-12-09 b: FreeTaxUSA declined; wait on TaxAct, TurboTax offered to Brock as optional; reapply FreeTaxUSA mid-Feb 2027.
- 2026-12-09: State pages recalc live (no Calculate button); unverified state line reads "not included yet".
- 2026-12-09: Paycheck pages only for verified states whose employee payroll deductions are all modeled; WA/AK wait for premium sources. Each page has its own fictional example.
- 2026-12-09: 401(k) cuts income-tax withholding only; health premiums treated as section 125 (no FICA) — Pub. 15 sec. 15 table.
- 2026-12-08: Paycheck calculators after the Schedule 1-A guide: engine -> TX + FL -> hub + no-wage-tax states -> verified income-tax states.
- 2026-12-08: 2026 mileage = 72.5¢ Jan–Jun + 76¢ Jul–Dec; car loan phase-out rounds UP (T.D. 10054).
- 2026-12-07: One calculator list (app.CALCULATORS) drives home/directory/state/sitemap/related links.
- 2026-12-06: State pages: no merges/redirects; still-unverified pages noindexed after 2027-02-15.
- 2026-12-05: A state is verified only when every number has a quoted primary source and the engine models its rules.
- 2026-12-05: Affiliates: FreeTaxUSA + TaxAct first (CJ).
- 2026-12-03: New calculators use GET forms so every result is server-rendered.
- 2026-11-30: All tax numbers live in data/rules_2026.json / data/states.json with a primary-source URL.

## Waiting on Brock
1. Review/merge the agent/2026-12-09-b PR (4 changes; live within the hour after merge).
2. TaxAct approval email from CJ (issue #10); optional TurboTax application.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
