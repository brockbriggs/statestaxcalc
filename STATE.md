# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-07 (weekly refill) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest) and gig/1099 taxes create calculator searches with almost no competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0. 2026-12-07: still no statestaxcalc.com project in Ahrefs (issue #15), so no GSC / striking-distance data.
- 2026-12-06 Ahrefs US (data/raw/ahrefs_keywords_us_2026-12-06.csv): capital gains tax calculator 15k/KD5; no tax on overtime calculator 13k/KD2; self employment tax calculator 8.4k/KD21; 1099 tax calculator 7.3k/KD28; schedule 1-a 6.3k/KD3; car loan interest deduction 5.3k/KD22; child tax credit calculator 1.4k/KD1; trump account calculator 1.5k/KD0; no tax on tips calculator 1k/KD0; new senior tax deduction calculator 1.5k/KD4.
- 2026-12-07 Ahrefs US (data/raw/ahrefs_keywords_us_2026-12-07.csv): overtime calculator 17k/KD2; 401k withdrawal calculator 6k/KD6; overtime tax calculator 6.4k/KD24; 1099 threshold 2026 3.2k/KD0; dependent care fsa limit 2026 2.5k/KD6; salt deduction 2026 2.1k/KD19; early withdrawal penalty calculator 1.5k/KD1; gift tax calculator 900/KD0; roth conversion tax calculator 700/KD8.
- 2026-12-07 WebSearch: IRS business mileage rate raised to 76¢ for July 1–Dec 31, 2026 (trade press; IRS notice still to fetch) — site uses 72.5¢ for all 2026 miles, now top task. 1099-K threshold back to $20,000/200 (IRS FAQ); 1099-NEC $2,000 from 2026.
- 2026-12-06 new guidance found (WebSearch): Rev. Proc. 2026-35 (2027 inflation numbers, Nov 2026); car loan interest regs (Fed. Reg. 2026-09-08); final tipped-occupation regs; possible July 1, 2026 mileage-rate change (to verify).
- Ahrefs units used 2026-12-06 weekly refill: 6,732 (workspace 117,689 / 200,000 before; resets 2026-12-29). 2026-12-07 nightly: 0. 2026-12-07 weekly refill: 2,400 (workspace 156,133 / 200,000 = 78% before).

## Code state (2026-12-07)
- main @ 1d7f241 (PR #16 merged 2026-12-07): capital gains, 1099, self-employment tax calculators + site-wide links, and overtime, tips, senior, DoorDash, Uber, quarterly estimated tax, S corp calculators; 35 of 51 states verified. Hourly PA task deploys main.
- Open agent PR: agent/2026-12-07 (weekly refill, backlog only). 10 calculators live; 127 tests pass.
- Held states (16, gaps in docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL; need engine work — NY, OH, MA, IN, CO, IA.
- Not modeled: most credits, MFS, car loan interest, blindness deduction, tax-exempt interest, state subtractions, local income taxes, QBI limits beyond the wage limit, mixed W-2 + 1099 (except on the SE tax page), Form 2210 penalty, capital losses / 28% / 25% rates.

## Backlog
Backlog depth: 36 unchecked, unblocked Agent items (2026-12-07; 8 added, P1 re-ranked). Next: mileage 76¢ fix, car loan interest, overtime pay calculator, 401(k) withdrawal calculator, Schedule 1-A guide, child tax credit.

## Blocked
- Affiliate links on pages: waiting on FreeTaxUSA/TaxAct approval via CJ (issue #10).
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-07: "overtime calculator" (pay) gets its own page; "overtime tax calculator" goes to the no-tax-on-overtime page title.
- 2026-12-07: One calculator list (app.CALCULATORS) drives home/directory/state/sitemap/related links.
- 2026-12-07: No SE tax when net earnings < $400 (1402(b)(2)); capital gains page = tax vs. not selling, no losses.
- 2026-12-06: Weekly plan: new-law + 1099 calculators before remaining states; separate 1099 and self-employment tax pages.
- 2026-12-06: State pages: no merges/redirects; still-unverified pages noindexed after 2027-02-15 (docs/state_pages_plan.md).
- 2026-12-06: Kentucky joint return uses one $3,360 deduction (Form 740 instructions); combined-separate filing listed as not included.
- 2026-12-06: Uber page starts from 1099-K gross and subtracts app fees; set-aside % is of deposits.
- 2026-12-06: 2027 estimated-tax dates computed from 6654(c) + weekend/holiday rule until the 2027 Form 1040-ES is out.
- 2026-12-06: S corp page uses user-entered extra costs; QBI wage limit = 50% of owner salary (no property).
- 2026-12-06: QBI (199A) applied to all 1099 calculations as one non-service business with no W-2 wages; $400 minimum included.
- 2026-12-06: States starting from federal taxable income (ND, MT) use the engine's federal taxable income, so federal deductions carry over.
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
1. Review/merge the agent/2026-12-07 PR (backlog only, no site change).
2. Connect Search Console to Ahrefs (issue #15, ~5 min).
3. FreeTaxUSA + TaxAct approval emails from CJ (issue #10).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: Brock's account
