# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-06 (nightly run) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.
- statestaxcalc.com is not an Ahrefs project (checked 2026-12-05). No Ahrefs units used 2026-12-06.

## Code state (2026-12-06)
- main @ ce18a16: overtime, tips, senior calculators; 26 verified states (PRs #3–#11, all merged). Hourly PA task deploys main.
- Open agent PR, branch agent/2026-12-06-b (4 tasks, unreviewed):
  - T8 batch 9: DE, HI, RI verified; engine: stepped deduction/exemption phase-out (RI).
  - T8 batch 10: ND, MT verified; engine: federal-taxable-income starting point.
  - T8 batch 11: CT verified; engine: exemption phase-out, add-back/recapture tiers, % personal credit.
  - T5 DoorDash: /doordash-tax-calculator; engine applies QBI (199A) to all 1099 income (lowers prior 1099 estimates); 2026 mileage 72.5¢.
- 87 tests pass. All federal numbers sourced in data/rules_2026.json.
- State coverage after merge: 32 of 51 verified. All 51 researched. Held with gaps (docs/state_research.md): ID, AZ, LA, CO, IA, OH, IN, KY, MA, NY, MD, UT, WI, AL, AR, ME, NE, OR, VT.
- Not modeled: most credits, MFS, car loan interest, blindness deduction, tax-exempt interest, state subtractions, local income taxes, CA credit phase-out, QBI health insurance/retirement/W-2 wage limits, W-2 + 1099 mixed income.

## Blocked
- Overtime rounding: wording only on Schedule 1-A form lines 19–20 (PDF); not fetchable unattended. Impact ≤ $100 deduction, high earners only.
- Affiliate links on pages: waiting on FreeTaxUSA/TaxAct approval via CJ (applied 2026-12-05; issue #10).

## Next agent items
T5 continued: Uber/Lyft calculator (reuse DoorDash engine), quarterly estimated tax calculator (needs 2026/2027 due dates + safe-harbor rules sourced), S corp calculator. Then Nevada page (6.8k), P3 thin-state plan. Re-check held states as 2026 forms publish (late Dec–Jan): ME HOH phase-out, NE final forms, VT 2026 brackets (IN-114), OR final OR-40, AR low-income tables, AL 2026 Form 40, plus NY/MD/UT/WI/CA credit phase-out/ID/AZ/LA. Hawaii and Montana brackets change for 2027.

## Decisions (newest first, keep)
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
1. Review/merge the 2026-12-06 agent PR (6 states + DoorDash calculator).
2. FreeTaxUSA + TaxAct approval emails from CJ (issue #10; nothing to do until they arrive).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
