# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-05 | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.

## Code state (2026-12-05)
- main @ 4c6c532: overtime, tips, senior calculators + indexing fix merged (PRs #3–#5). Hourly PA task deploys main.
- Open PR agent/2026-12-05 (2 tasks + 1 partial, unreviewed):
  - Unverified state tax hidden after Calculate: /calculate applies state tax only for states with source + verified; returns state_verified/state_name; state pages + /compare show "not included yet".
  - Affiliate research (docs/affiliate_research.md) + Brock TO DO: FreeTaxUSA (CJ, 15%, 90-day first-click) and TaxAct (CJ, per registration); TurboTax optional, same CJ account.
  - Overtime phase-out: cap + thresholds now quoted from 2025 Form 1040 instructions; rounding still unverified (blocked).
- 47 tests pass.
- All federal numbers sourced in data/rules_2026.json.
- Still wrong: data/states.json stale/unsourced (no state verified yet → no state tax shown anywhere).
- Not modeled: credits, QBI, MFS, car loan interest, blindness deduction, tax-exempt interest, state deductions.

## Blocked
- Overtime rounding: wording is only on Schedule 1-A form lines 19–20 (irs.gov/pub/irs-pdf/f1040s1a.pdf); PDFs/redirects not fetchable unattended. Impact ≤ $100 deduction, high earners only.
- Affiliate links on pages: waiting on Brock's CJ approval.

## Next agent items
T8 re-source states.json (top-impression states + Idaho first, ~10 per commit). Then T5 gig set, Nevada page, P3 thin-state plan.

## Decisions (newest first, keep)
- 2026-12-05: State tax enforced server-side: /calculate never returns a state number for an unverified state.
- 2026-12-05: Affiliates: FreeTaxUSA + TaxAct first (official terms, one CJ account); skip FlexOffers-only programs (conflicting, unofficial terms).
- 2026-12-04: State pages server-render only sourced numbers; a state's tax appears in HTML only once it has source + verified date.
- 2026-12-04: Senior page at /senior-tax-deduction-calculator; one page covers the $6,000 deduction, 65+ standard deduction and Social Security taxability.
- 2026-12-03: Overtime + overtime-refund keywords served by one URL (refund section on the page).
- 2026-12-03: New calculators use GET forms so every result is server-rendered; JS not required.
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators.
- 2026-11-30: Every calculator cites the source for each rule, shows its math, and server-renders a worked example.

## Waiting on Brock
1. Review/merge PR agent/2026-12-05.
2. QUESTIONS TO DO 2026-12-05: sign up for FreeTaxUSA + TaxAct affiliate programs via CJ (~30 min).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
