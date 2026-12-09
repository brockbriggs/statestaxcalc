# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-09 (nightly) | Status: validating — ship by 2027-01-05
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
- Ahrefs units: 2026-12-09 nightly 0. Workspace 156,133/200,000 used before 12-07 refill (resets 2026-12-29).

## Code state (2026-12-09)
- main @ 183e8c7. Hourly PA task deploys main within the hour of a merge.
- Open agent PR: agent/2026-12-09 — 4 tasks: state-page live recalculation (design), paycheck engine (Pub. 15-T 2026), TX + FL paycheck pages, paycheck hub + NV/TN/NH/WY. 162 tests pass.
- 14 standalone calculators + paycheck hub + 6 state paycheck pages; 35 of 51 state tax pages verified.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+ only; Steps 2, 3, 4(c) on pages; 4(a)/4(b) in engine only). No state withholding yet.
- Held states (16, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL; need engine work — NY, OH, MA, IN, CO, IA.
- Not modeled: most credits, MFS, blindness deduction, state subtractions, local taxes, QBI limits beyond wage limit, Form 2210 penalty, capital losses, Roth/after-tax withdrawals, RMDs, car loan MAGI add-backs, WA/AK employee payroll premiums.

## Backlog
37 unchecked Agent items. Next: finish paycheck hub (WA Cares/PFML + AK unemployment sources), child tax credit, title/H1 tuning, tips final regs, overtime FAQ, qualified overtime hourly mode. Design next: result card under H1 on calculator pages.

## Blocked
- Schedule 1-A guide: 2026 form PDF unreadable in unattended runs (needs approval); retry in a daytime session or when HTML instructions appear.
- Affiliate links: waiting on FreeTaxUSA/TaxAct approval via CJ (issue #10).
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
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
1. Review/merge the agent/2026-12-09 PR (4 changes; live within the hour after merge).
2. FreeTaxUSA + TaxAct approval emails from CJ (issue #10).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
