# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-04 | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators must be merged + deployed by 2027-01-05.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.

## Code state (2026-12-04)
- main @ 31d15ba: overtime + tips calculators merged (PR #3, 2026-12-03). Deploy status unknown (PA pull is Brock's).
- Open PR agent/2026-12-04 (2 tasks, unreviewed):
  - T4b /senior-tax-deduction-calculator — 1.5k/mo. Engine now taxes Social Security per 26 USC 86, adds pensions/IRA income without FICA, and the 63(f) extra 65+ standard deduction ($2,050 / $1,650, Rev. Proc. 2025-32 sec. 4.14(3)).
  - T6 indexing: robots.txt, server-rendered federal example on all 51 state pages, state pages link all 3 new calculators.
- 44 tests pass (engine + raw-HTML page tests + sitemap/robots).
- All federal numbers sourced in data/rules_2026.json (verified 2026-11-30, new items 2026-12-04).
- Still wrong: data/states.json stale/unsourced. Unverified state tax is kept out of server HTML but still shown after Calculate (QUESTIONS 2026-12-04).
- Not modeled: credits, QBI, MFS, car loan interest, blindness deduction, tax-exempt interest, state deductions.

## Unblocked now
- Source fetching works in scheduled runs (search first, then fetch from results; irs.gov HTML works, the rp-25-32.pdf redirect failed). T8 is unblocked.

## Next agent items
T8 re-source states.json (top-impression states + Idaho first, ~10 per commit). Then T5 gig set, Nevada page, P3 thin-state plan.

## Decisions (newest first, keep)
- 2026-12-04: State pages server-render only sourced numbers; a state's tax appears in HTML only once it has source + verified date.
- 2026-12-04: Senior page at /senior-tax-deduction-calculator; one page covers the $6,000 deduction, 65+ standard deduction and Social Security taxability.
- 2026-12-03: Overtime + overtime-refund keywords served by one URL (refund section on the page).
- 2026-12-03: New calculators use GET forms so every result is server-rendered; JS not required.
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators.
- 2026-11-30: Every calculator cites the source for each rule, shows its math, and server-renders a worked example.

## Waiting on Brock
1. Review/merge PR agent/2026-12-04, then PA `git pull` + Reload. Is PR #3 (overtime, tips) deployed yet? Filing season starts in ~6 weeks.
2. QUESTIONS 2026-12-04: hide unverified state tax in JS too, or keep until T8?
3. QUESTIONS 2026-12-03: overtime phase-out rounding still unconfirmed.
4. Record PA repo path in CLAUDE.md Deploy section.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
