# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-02 | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.

## Code state (2026-12-02)
- Core math fix (former branch fix/core-tax-math @ 5aec93a) now rides in the rolling agent/work PR. Not merged, not deployed. 13 tests pass.
- taxcalc.py engine + data/rules_2026.json (every number sourced: Rev. Proc. 2025-32, SSA, 26 USC 224/225/151/1401/3101). Engine supports overtime premium, tips, senior inputs (no UI yet).
- Still wrong: data/states.json stale/unsourced (Idaho pre-2023). State tax applied to federal AGI with no state deductions.
- Not modeled: 65+ additional std deduction, credits (CTC/EITC), QBI, MFS, car loan interest.
- SEO problems: results JS-only; 51 thin state pages.

## Decisions (newest first, keep)
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators (research/portfolio-audit-001.md).
- 2026-11-30: Every calculator cites the source for each rule, shows its math, and server-renders a worked example.

## Blockers / waiting on Brock
Merge agent/work PR, then PA `git pull` + Reload. Record PA repo path in CLAUDE.md. Deadline pressure: merge at least weekly through 2027-01-05.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
