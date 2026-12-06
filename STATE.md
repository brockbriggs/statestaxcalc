# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-05 (run 5, manual extra run) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.
- statestaxcalc.com is not an Ahrefs project (checked 2026-12-05), so per-page GSC data isn't available to agent runs.

## Code state (2026-12-05 run 5)
- main @ 7f2dd85: overtime, tips, senior calculators, indexing fix, state tax on state taxable income, 18 verified states (PRs #3–#7). Hourly PA task deploys main.
- Open PR #8, branch agent/2026-12-05-run4 (4 tasks, unreviewed):
  - Batch 5: engine — flat state personal credit (off the tax, floor $0) + standard-deduction phase-out tiers (cap %, round-down); CA + MN verified.
  - Batch 6: engine — official "income × rate − subtraction" tables (NJ printed values); NJ + SC (Act 110, 2026 law) verified.
  - Batch 7: engine — low-income earned-income exclusion; KS + WV (SB 392 2026 rates) verified.
  - Batch 8: NM (HB 252, federal std deduction) + DC (own 2026 std deduction) verified.
- 77 tests pass. All federal numbers sourced in data/rules_2026.json.
- State coverage: 26 of 51 verified (after PR merge). Held with gaps (docs/state_research.md): ID, AZ, LA, CO, IA, OH, IN, KY, MA, NY, MD, UT, WI. 12 not yet researched (listed there).
- Not modeled: credits other than CA personal credit, QBI, MFS, car loan interest, blindness deduction, tax-exempt interest, state subtractions, local income taxes, CA credit phase-out (2026 levels due late Dec).

## Blocked
- Overtime rounding: wording only on Schedule 1-A form lines 19–20 (PDF); not fetchable unattended. Impact ≤ $100 deduction, high earners only.
- Affiliate links on pages: waiting on FreeTaxUSA/TaxAct approval via CJ (applied 2026-12-05).

## Next agent items
T8 continued: remaining 12 unresearched states (AL, AR, CT, DE, HI, ME, MT, NE, ND, OR, RI, VT). PR #8 holds 4 tasks; stop adding at 6. Re-check held states when 2026 numbers publish (late Dec–Jan): CA credit phase-out, NY std deduction, MD std deduction, UT credit base, WI brackets, ID/AZ/LA. Then T5 gig set, Nevada page, P3 thin-state plan.

## Decisions (newest first, keep)
- 2026-12-05: Use each state's printed tax table values when they differ by cents from stacked brackets (NJ).
- 2026-12-05: SC uses Act 110 (2026 law), not SC's pre-law 2026 withholding tables.
- 2026-12-05: A state is verified only when every number has a quoted primary source and the engine models its rules; otherwise it stays hidden and gaps go in docs/state_research.md.
- 2026-12-05: State tax enforced server-side: /calculate never returns a state number for an unverified state.
- 2026-12-05: Affiliates: FreeTaxUSA + TaxAct first (official terms, one CJ account); skip FlexOffers-only programs.
- 2026-12-04: State pages server-render only sourced numbers.
- 2026-12-04: Senior page at /senior-tax-deduction-calculator; covers $6,000 deduction, 65+ standard deduction, SS taxability.
- 2026-12-03: Overtime + overtime-refund keywords served by one URL.
- 2026-12-03: New calculators use GET forms so every result is server-rendered; JS not required.
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json (federal) / data/states.json (state) with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators.
- 2026-11-30: Every calculator cites the source for each rule, shows its math, and server-renders a worked example.

## Waiting on Brock
1. Review/merge PR #8 (state tax for CA, MN, NJ, SC, KS, WV, NM, DC).
2. FreeTaxUSA + TaxAct approval emails from CJ (nothing to do until they arrive).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
