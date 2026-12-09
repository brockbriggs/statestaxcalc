# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-08 (interactive; backlog only) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest) and gig/1099 taxes create calculator searches with almost no competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-08 GSC via Ahrefs (project 10840874, connected by Brock, issue #15 closed), 2026-11-08..12-07: /tax-calculator/illinois 1,170 impr, 2 clicks, pos 10.2; oklahoma 331 impr, 1 click, pos 16.1; new-york 577 impr pos 12.9; california 744 impr pos 36.6; florida 266 pos 43; texas 190 pos 47. All clicks so far are state pages; new calculator pages not yet showing impressions.
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06 Ahrefs US (data/raw/ahrefs_keywords_us_2026-12-06.csv): capital gains tax calculator 15k/KD5; no tax on overtime calculator 13k/KD2; self employment tax calculator 8.4k/KD21; 1099 tax calculator 7.3k/KD28; schedule 1-a 6.3k/KD3; car loan interest deduction 5.3k/KD22; child tax credit calculator 1.4k/KD1.
- 2026-12-07 Ahrefs US (data/raw/ahrefs_keywords_us_2026-12-07.csv): overtime calculator 17k/KD2; 401k withdrawal calculator 6k/KD6; overtime tax calculator 6.4k/KD24; 1099 threshold 2026 3.2k/KD0; dependent care fsa limit 2026 2.5k/KD6; salt deduction 2026 2.1k/KD19.
- 2026-12-08: IRS confirms 2026 business mileage 72.5¢ Jan–Jun, 76¢ Jul–Dec (irs.gov/tax-professionals/standard-mileage-rates); final car loan interest regs = T.D. 10054 (IRB 2026-39).
- 2026-12-08 Ahrefs UI via Chrome, 0 API units (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators = 157 keywords, 579K searches/mo at KD<=20; texas paycheck calculator 33k/KD0 (TP 44k, $1.70), florida 19k/KD0 (TP 29k, $3.00), california 23k/KD11, ohio 12k, illinois 11k. SERP: ADP/SmartAsset/Gusto/Rippling (DR84-91) hold #1-3 with 0-2 backlinks; DR0-35 pages rank #7-10.
- Ahrefs units: 2026-12-08 nightly 0 (only free project/GSC calls). 2026-12-07 weekly refill 2,400 (workspace 156,133 / 200,000 before; resets 2026-12-29).

## Code state (2026-12-08)
- main @ ebec14f (PR #17 merged 2026-12-07). Hourly PA task deploys main.
- Open agent PR: agent/2026-12-08 — 4 tasks: mileage split fix, car loan interest, overtime pay, 401(k)/IRA withdrawal calculators. 143 tests pass.
- 13 standalone calculators after merge (overtime deduction, tips, senior, DoorDash, Uber, quarterly, S corp, 1099, SE tax, capital gains, car loan interest, overtime pay, 401(k) withdrawal); 35 of 51 states verified.
- Held states (16, gaps in docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL; need engine work — NY, OH, MA, IN, CO, IA.
- Not modeled: most credits, MFS, blindness deduction, tax-exempt interest, state subtractions, local income taxes, QBI limits beyond the wage limit, mixed W-2 + 1099 (except SE tax page), Form 2210 penalty, capital losses, Roth/after-tax withdrawals, RMDs, car loan MAGI add-backs.

## Backlog
Backlog depth: 38 unchecked Agent items (36 unblocked). Next: Schedule 1-A guide, paycheck engine, Texas + Florida paycheck pages, child tax credit, title/H1 tuning, tips final regs, overtime FAQ, qualified overtime hourly mode.

## Blocked
- Affiliate links on pages: waiting on FreeTaxUSA/TaxAct approval via CJ (issue #10).
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-08: Paycheck calculators queued after the Schedule 1-A guide: engine (Pub. 15-T) -> TX + FL -> hub + no-wage-tax states -> verified income-tax states.
- 2026-12-08: 2026 mileage = 72.5¢ Jan–Jun + 76¢ Jul–Dec; one-total links split half/half.
- 2026-12-08: Car loan phase-out rounds UP (T.D. 10054 Example 2), unlike tips/overtime.
- 2026-12-08: Overtime pay page: double time adds no qualified premium; 401(k) page auto-applies only the age-55 exception.
- 2026-12-07: "overtime calculator" (pay) gets its own page; "overtime tax calculator" goes to the no-tax-on-overtime page title.
- 2026-12-07: One calculator list (app.CALCULATORS) drives home/directory/state/sitemap/related links.
- 2026-12-07: No SE tax when net earnings < $400 (1402(b)(2)); capital gains page = tax vs. not selling, no losses.
- 2026-12-06: Weekly plan: new-law + 1099 calculators before remaining states; separate 1099 and self-employment tax pages.
- 2026-12-06: State pages: no merges/redirects; still-unverified pages noindexed after 2027-02-15 (docs/state_pages_plan.md).
- 2026-12-06: QBI (199A) applied to all 1099 calculations; S corp QBI wage limit = 50% of owner salary.
- 2026-12-05: A state is verified only when every number has a quoted primary source and the engine models its rules; state tax enforced server-side.
- 2026-12-05: Affiliates: FreeTaxUSA + TaxAct first (CJ); skip FlexOffers-only programs.
- 2026-12-03: New calculators use GET forms so every result is server-rendered; JS not required.
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json (federal) / data/states.json (state) with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators.

## Waiting on Brock
1. Review/merge the agent/2026-12-08 PR (4 calculator changes; live within the hour after merge).
2. FreeTaxUSA + TaxAct approval emails from CJ (issue #10).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account, in Ahrefs project 10840874
