# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-05 (run 2) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.
- statestaxcalc.com is not an Ahrefs project (checked 2026-12-05), so per-page GSC data isn't available to agent runs.

## Code state (2026-12-05)
- main @ de65593: overtime, tips, senior calculators, indexing fix, unverified-state hiding, affiliate research (PRs #3–#6). Hourly PA task deploys main.
- Open PR agent/2026-12-05 (2 tasks, unreviewed):
  - T8 batch 1: engine taxes state taxable income (AGI − state std deduction − exemptions, IL AGI cutoff); IL, NC, MI, PA verified with quoted primary sources; state pages show state math + sources + "not included" list.
  - T8 batch 2: 9 no-income-tax states verified ($0 + source).
- 57 tests pass. All federal numbers sourced in data/rules_2026.json.
- State coverage: 13 of 51 verified. 38 income-tax entries (37 states + DC) still hidden ("not included yet").
- Researched but held (gaps in docs/state_research.md): ID (2026 zero-rate threshold), AZ (2026 std deduction), CO (federal taxable income start + OT add-back), IN (county tax, 2026 state OT/tips deductions), KY (joint deduction), MA (gross-income start, $2k payroll deduction).
- Not modeled: credits, QBI, MFS, car loan interest, blindness deduction, tax-exempt interest, state subtractions/credits, local income taxes, graduated state brackets not yet re-sourced.

## Blocked
- Overtime rounding: wording only on Schedule 1-A form lines 19–20 (PDF); not fetchable unattended. Impact ≤ $100 deduction, high earners only.
- Affiliate links on pages: waiting on Brock's CJ approval.

## Next agent items
T8 continued: Idaho (find 2026 zero-rate threshold; engine option "use federal std deduction"), Arizona, then large graduated states (CA, NY, GA, OH, VA, NJ). Then T5 gig set, Nevada page (Nevada now verified $0 — page is easy), P3 thin-state plan.

## Decisions (newest first, keep)
- 2026-12-05: A state is verified only when every number has a quoted primary source (state revenue dept, statute, constitution) and the simple AGI − deduction − exemption model fits; otherwise it stays hidden and gaps go in docs/state_research.md.
- 2026-12-05: State tax enforced server-side: /calculate never returns a state number for an unverified state.
- 2026-12-05: Affiliates: FreeTaxUSA + TaxAct first (official terms, one CJ account); skip FlexOffers-only programs.
- 2026-12-04: State pages server-render only sourced numbers.
- 2026-12-04: Senior page at /senior-tax-deduction-calculator; one page covers the $6,000 deduction, 65+ standard deduction and Social Security taxability.
- 2026-12-03: Overtime + overtime-refund keywords served by one URL.
- 2026-12-03: New calculators use GET forms so every result is server-rendered; JS not required.
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json (federal) / data/states.json (state) with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators.
- 2026-11-30: Every calculator cites the source for each rule, shows its math, and server-renders a worked example.

## Waiting on Brock
1. Review/merge PR agent/2026-12-05 (state tax re-check, 13 states).
2. QUESTIONS TO DO 2026-12-05: sign up for FreeTaxUSA + TaxAct affiliate programs via CJ (~30 min).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
