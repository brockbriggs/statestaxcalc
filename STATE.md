# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-06 (nightly run d) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.
- 2026-12-06 Ahrefs US: uber tax calculator 300/KD1, lyft 70, uber driver 40, uber eats 40; quarterly estimated tax calculator 80/KD37; estimated tax calculator 4.6k/KD64; 1099 tax calculator 7.3k/KD28; nevada income tax calculator 450/KD4.
- statestaxcalc.com is not an Ahrefs project (checked 2026-12-05). Ahrefs units used 2026-12-06 run d: 0 (run c: 210).

## Code state (2026-12-06, run d)
- main @ 1c8db31: overtime, tips, senior, DoorDash, Uber, quarterly estimated tax, S corp calculators; 32 verified states (PRs #3–#13 merged). Hourly PA task deploys main.
- Open agent PR, branch agent/2026-12-06-d (4 tasks, unreviewed):
  - Overtime phase-out rounding sourced: 2026 Schedule 1-A lines 25–26 round down per whole $1,000 (engine already did; page now quotes it).
  - State tax: Kentucky + Utah (engine: Utah taxpayer credit phase-out), Wisconsin (sliding deduction). 35 of 51 verified.
  - P3 plan: docs/state_pages_plan.md (no merges; noindex still-unverified state pages after 2027-02-15).
- 108 tests pass. All federal numbers sourced in data/rules_2026.json.
- Held states (16, gaps in docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME (HOH phase-out; std deduction revised 5/20/26), NE (drafts only), VT, OR, AR, AL; need engine work — NY (§601(d-5) recapture), OH, MA, IN, CO, IA.
- Not modeled: most credits, MFS, car loan interest, blindness deduction, tax-exempt interest, state subtractions, local income taxes, CA credit phase-out, QBI health insurance/retirement/property/specified-service limits, W-2 + 1099 mixed income, penalty amount (Form 2210).

## Blocked
- Affiliate links on pages: waiting on FreeTaxUSA/TaxAct approval via CJ (applied 2026-12-05; issue #10).
- Noindex of still-unverified state pages: not before 2027-02-15.

## Next agent items
P2 home-page rate badges only for verified states (NY shows unverified 10.9%). T8 held states as 2026 forms publish (late Dec–Jan); NY engine work (std deduction $8,000/$16,050/$11,200 frozen since 2018 per §614(f) + tax.ny.gov) is the biggest remaining state. Hawaii and Montana brackets change for 2027. Candidate for backlog (not added): 1099 tax calculator 7.3k/KD28.

## Decisions (newest first, keep)
- 2026-12-06: State pages: no merges/redirects; still-unverified pages noindexed after 2027-02-15 (docs/state_pages_plan.md).
- 2026-12-06: Kentucky joint return uses one $3,360 deduction (Form 740 instructions); combined-separate filing listed as not included.
- 2026-12-06: Uber page starts from 1099-K gross and subtracts app fees; set-aside % is of deposits.
- 2026-12-06: 2027 estimated-tax dates computed from 6654(c) + weekend/holiday rule until the 2027 Form 1040-ES is out.
- 2026-12-06: S corp page uses user-entered extra costs; QBI wage limit = 50% of owner salary (no property).
- 2026-12-06: QBI (199A) applied to all 1099 calculations as one non-service business with no W-2 wages; $400 minimum included.
- 2026-12-06: States starting from federal taxable income (ND, MT) use the engine's federal taxable income, so federal deductions carry over.
- 2026-12-06: Hawaii uses the statute's printed bracket base amounts (tax_table), not stacked brackets.
- 2026-12-05: Use each state's printed tax table values when they differ by cents from stacked brackets (NJ).
- 2026-12-05: SC uses Act 110 (2026 law), not SC's pre-law 2026 withholding tables.
- 2026-12-05: A state is verified only when every number has a quoted primary source and the engine models its rules; otherwise it stays hidden and gaps go in docs/state_research.md.
- 2026-12-05: State tax enforced server-side: /calculate never returns a state number for an unverified state.
- 2026-12-05: Affiliates: FreeTaxUSA + TaxAct first (official terms, one CJ account); skip FlexOffers-only programs.
- 2026-12-04: State pages server-render only sourced numbers.
- 2026-12-03: New calculators use GET forms so every result is server-rendered; JS not required.
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json (federal) / data/states.json (state) with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators.

## Waiting on Brock
1. Review/merge the 2026-12-06 run d agent PR (overtime rounding source, KY/UT/WI state tax, state pages plan).
2. FreeTaxUSA + TaxAct approval emails from CJ (issue #10; nothing to do until they arrive).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
