# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-03 | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors) and gig/1099 taxes create calculator searches with almost no competition. The existing domain + state pages give a head start. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators must be merged + deployed by 2027-01-05.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks, ~22 URLs with impressions. DR 0.
- 2026-11-30 targets (Ahrefs US): no tax on overtime calculator 14k/KD1, overtime tax refund calculator 3.1k/KD1, new senior tax deduction calculator 1.5k/KD4, no tax on tips calculator 1.1k/KD0, s corp tax calculator 1k/KD1, doordash tax calculator 1k/KD0, income tax calculator nevada 6.8k/KD2.

## Code state (2026-12-03)
- main @ 9428388: core math fix + results label fix (PRs #1, #2 merged 2026-12-03). Deploy status unknown (PA pull is Brock's).
- Open PR agent/2026-12-03 (2 tasks, unreviewed):
  - T3 /no-tax-on-overtime-calculator — targets 17k/mo combined (overtime + overtime refund). Server-rendered GET form, step-by-step math, sources, in sitemap.
  - T4a /no-tax-on-tips-calculator — 1.1k/mo. Same pattern.
- 26 tests pass (tests/test_taxcalc.py engine, tests/test_pages.py raw-HTML numbers + sitemap).
- taxcalc.py + data/rules_2026.json: every number sourced (Rev. Proc. 2025-32, SSA, 26 USC 224/225/151/1401/3101), verified 2026-11-30.
- Still wrong: data/states.json stale/unsourced (Idaho pre-2023). State tax applied to federal AGI with no state deductions.
- Not modeled: non-wage income (pensions, SS benefits), 65+ additional std deduction, credits, QBI, MFS, car loan interest.
- SEO problems: state-page results JS-only; 51 thin state pages; new pages only linked from /all-calculators and each other (T6 adds state-page links).

## Blocked
- T4b senior calculator: needs sourced 63(f) amount, SS benefit taxability, non-FICA income in engine.
- T8 states re-source: needs primary-source fetching.
- Both blocked because unattended runs can't fetch irs.gov / law.cornell.edu (WebFetch approval unanswered; shell proxy 403). See QUESTIONS.md 2026-12-03.

## Next agent items
T6 (indexing: sitemap/robots, server-render state results, internal links) is unblocked and next. Then T5 gig set (needs sourced numbers), Nevada page.

## Decisions (newest first, keep)
- 2026-12-03: Overtime + overtime-refund keywords served by one URL (refund section on the page) to avoid duplicate content.
- 2026-12-03: New calculators use GET forms so every result is server-rendered; JS not required.
- 2026-12-03: T4 split into T4a tips (shipped to PR) and T4b senior (blocked) rather than ship a wrong senior estimate.
- 2026-12-02: Unattended mode. Agent works on one open agent/* PR at a time; Brock merges + PA pull = deploy.
- 2026-11-30: All tax numbers live in data/rules_2026.json with a primary-source URL.
- 2026-11-30: Pivot from head-term state calculators + blog to new-law and gig calculators (research/portfolio-audit-001.md).
- 2026-11-30: Every calculator cites the source for each rule, shows its math, and server-renders a worked example.

## Waiting on Brock
1. Review/merge PR for agent/2026-12-03, then PA `git pull` + Reload. Overtime page is the biggest keyword (14k); filing season starts in ~6 weeks.
2. Allow web fetch of irs.gov, law.cornell.edu, ssa.gov (+ state revenue sites) in scheduled runs — unblocks T4b and T8.
3. Record PA repo path in CLAUDE.md Deploy section.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
