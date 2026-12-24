# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-24 (nightly, agent/2026-12-24) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Money (monetization mandate, Brock 2026-12-18)
- Shortest path to first dollar (target: ads or affiliate live by 2027-01-15): a tax-software paid link on the state pages, where 85% of impressions and 14 of 16 clicks now are (M6 slot + M7 FlexOffers packet), plus the gig-app link (Keeper/FlyFin) on the 5 gig pages and AdSense (no traffic minimum).
- 2026-12-24: email box LIVE (Buttondown `statestaxcalc`, Brock #29 item 13). Keeper + FlyFin signups dead (Brock #29 item 11, 12-23) → M4 blocked, recheck 2027-02-15.
- Blocking it: accounts only Brock can open (Inbox #29 items 12 AdSense decide, 15 FlexOffers → H&R Block 0.4% / TaxSlayer 0.8%, added 12-21); TaxAct pending; TurboTax + FreeTaxUSA declined. Paid-link slot now also allowed on every state tax + state paycheck page (offer pages "state:*"; offer needs url + approved_date + source_url). Paid-link slot, /privacy and email form are built and hidden until switched on (data/affiliates.json, data/site_config.json).

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-21 GSC (11-23..12-20, data/raw/gsc_statestaxcalc_2026-11-23_2026-12-20.csv): 59 pages, 7,675 impressions, 16 clicks (8x the 12-18 pull). FL 2,686 impr / 8 clicks / pos 11.4; IL 1,326 / 2; TX 931 / 4; CA 708 pos 44; OK 329 pos 15; /2026-tax-brackets 310 / 2 (MFJ query pos 1.0). "tax calculator" 3,656 impr pos 7.3, 14 clicks, now on Florida (was Illinois).
- 2026-12-18 GSC (11-20..12-17, data/raw/gsc_statestaxcalc_2026-11-20_2026-12-17.csv): 23 pages, 3,495 impressions, 2 clicks. IL 1,194 pos 10.7 ("tax calculator" 971 pos 6.0); CA 652 pos 43.5; NY 391 pos 21.9 (627/15.6 before the 12-16 meta change; judge 2027-01-15); OK 301 pos 15.5; senior "tax deductions for seniors over 65" pos 9.3.
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- Ahrefs US 12-06..12-10 (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; 157 state paycheck kw 579K/mo at KD<=20.
- Ahrefs units: 2026-12-21 c 0; 2026-12-21 refill b 0 (88%, keyword tools skipped); 2026-12-18 refill b 0 (176,526/200,000 = 88%, keyword/SERP tools skipped; resets 2026-12-29); every run since 12-11 used 0; 12-10 j 465.

## Code state (2026-12-20)
- Run 2026-12-24 (agent/2026-12-24, Thursday): Brock answers acted on (#29 items 11, 13). 3 items: email box switched on (data/site_config.json); R16 Oregon paycheck page /paycheck-calculator/oregon (150-206-436 Rev. 12-31-25 formula, Example 1 $1,789 + Example 2 reproduced, transit tax 0.1% line; tests/test_oregon_withholding.py); R13 Rhode Island 2027 withholding in rules_2027.json (booklet weekly example $87.06; test_2027_rhode_island_booklet; 2 half-cent wage-table cells round 19.12 vs booklet 19.13 — shared rounding left alone). Preflight note: R16/R13 lines still carried old 'blocked:' text but their 12-23 notes say UNBLOCKED; treated as unblocked. 665 tests pass.
- Run 2026-12-23 (agent/2026-12-23, Wednesday): housekeeping only (1 checked item → docs/BACKLOG_DONE.md; BACKLOG 52 KB, rest unchecked). 0 unblocked Agent items (19 open, all blocked) → no item work. No Brock answers on #29. 658 tests pass.
- Run 2026-12-22 c (agent/2026-12-22-c, Tuesday): housekeeping (3 checked items → docs/BACKLOG_DONE.md; BACKLOG 53 KB, all rest unchecked) + 1 Design item — P2 senior page: "2026 standard + senior deduction at 65+: $24,150 single · $47,500 married, both 65+" line under the result card from app.senior_std_table (label corrected: totals include the $6,000 senior deduction), phone top space 1.5rem (tests/test_senior_std65_line.py; shots docs/design/shots/2026-12-22-c/). Side effect: Schedule 1-A button now just below first phone screen. 0 unblocked Agent items; no Brock answers on #29. 658 tests pass.
- main @ PR #64 (self-merged 2026-12-16) before this run. Agent PRs self-merge when checks pass and the diff has no major change (DECISIONS.md 2026-12-11). Hourly PA task deploys main within the hour.
- 41 standalone calculators/guides (incl. W-4, refund, bonus, AMT, Saver's Match, scholarship credit, contribution limits, kiddie tax, RMD) (+ /2026-tax-brackets) + tracker + /about + /mileage-deduction-calculator + paycheck hub + 41 state paycheck pages (now incl. MA, OH, MD, AZ, IA, AL; gate = sourced withholding, R14) + NYC paycheck page (all verified income-tax states except DC; SC is 2027-only) + /1099-tax-calculator/california; 38 of 51 state tax pages verified (Iowa added 2026-12-13).
- Blog: app.blog_helpers renders posts marked live=True through Jinja (numbers from taxcalc/rules at request time; unverified states raise). 19 of 20 posts live; Illinois post has an engine-checked static table.
- Live results: static/js/live.js fetches the same GET URL and swaps #results, [data-live-steps] and the mini-bar; server stays the only place math runs. Used on overtime, tips, senior, car-loan, Trump account, Social Security, 1099 threshold.
- Page weight: base.html loads static/vendor/bootstrap.purged.css (36 KB; scripts/purgecss.config.cjs, PurgeCSS 6.0.0) and no Bootstrap JS; tests/test_page_weight.py guards missing classes. static/vendor/bootstrap.min.css stays as the purge source; bootstrap.bundle.min.js and chart.umd.js are unused files.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+); state_items= adds WA PFML, WA Cares, AK UI, CA SDI. taxcalc.state_withholding: CA EDD Method B, IL IL-700-T, NC NC-30 (4.09%), GA Table E (4.99%), VA guide formula (Rev. 10/26), MO Form 4282 formula (36 DOR table cells), WI W-166 (1/26) alternate formula (3 guide examples + 6 table cells; WT-4 exemptions $400), UT Pub. 14 Rev. 4/26 schedules (for pay periods from 2026-06-01; rounded to dollar; Example 2 + 4 table cells), PA flat 3.07% on pay minus section 125 health only (taxes_401k; 61 Pa. Code 113.3), NY NYS-50-T-NYS (1/26) Method II (+PFL 0.432% to $95,348.76, DBL 0.5% max 60¢/wk via weekly_max), NJ withholding tables (Oct 2020, still current) Rate A/B (+UI/WF 0.425% to $44,800, TDI 0.19% + FLI 0.23% to $171,100), MI Form 446 4.25% after $5,900/exemption, IN DN #1 (R47/10-26) 2.95% + county on the same base ($1,000/$1,500 exemptions ÷ periods; county rates from states.json county_tax, Boone override 0.0171), KY 2026 formula (×periods − $3,360 × 3.5% ÷ periods, cents), OK OW-2 2026 percentage tables (= annual table ÷ periods; $1,000 allowances; rounded to dollar; HOH→single), MN 2026 booklet p.34 formula ($5,300/allowance, annual chart, rounded; HOH→single). KS KW-100 percentage tables (July 2024 tables = 2026 law; $9,160/$18,320 + $2,320 HOH/dependent ÷ periods; dollar). HI Booklet A 2026 annualized ($1,144/allowance + $4,350 lump sum; tables to 7.9%; cents). MS DOR 2026 flowchart (89-350 exemptions + std deduction, 4% over $10k, dollar; both-working split $6k assumed). CT TPG-211 2026 Tables A–E (codes F/B/C/A by filing; cents; = statute engine). MT guide V4 Nov 2025 per-period A + B×(G − C), no allowances, nearest dollar (guide text says round up). NM FYI-104 (11/2025) annual Table 7 ÷ periods (rows to dollar, bases to cent; zero bracket = half federal std deduction). DE Employer's Guide sec. 17 annualized ($3,250/$6,500, table, −$110/allowance; cents, half up). WV IT-100.2A March 2026 (SB 392): $2,000/exemption, two-earner default, one-earner = both_working flag; nearest dollar. SC 2027 only: WH-1603F 2027 ($2,250/allowance, SCIAD 10% to $3,750 with 1+ allowances, 1.99% / $378.10 + 5.21% over $19,000; cents).
- 1099 thresholds: taxcalc.form_1099_check, rules_2026.json form_1099_thresholds (6041(a) $2,000 or more; 6050W(e) > $20,000 and > 200; cards none; royalties $10). 2027 indexed amount not published.
- Social Security: taxcalc.calculate(tax_exempt_interest=) counts it in the 86 test only; app.ss_worksheet = Pub. 915 (2026) Worksheet 1 lines 1–19.
- Underpayment penalty: taxcalc.underpayment_penalty (Form 2210 regular method, rules underpayment_penalty rates 6/7/7/8% through 2027-03-31; Apr–Jun 2027 rate not out → backlog item dated 2027-03-01).
- Dependent care: taxcalc.care_credit_rate / dependent_care (21(a)(2) 50%→35%→20%, $3k/$6k minus FSA, FSA $7,500, credit capped at income tax per 26(a)). SALT: taxcalc.salt_deduction ($40,400 − 30% over $505k, floor $10k; itemize vs standard; 37%-bracket §68 trim not modeled). Child tax credit: taxcalc.child_tax_credit (3+ children Part II-B method when SS taxes passed). Schedule 1-A: taxcalc.schedule_1a (draft form). Trump account: taxcalc.trump_account.
- Held states (14, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL, CO (final 2026 rate); need engine work — OH, MA. (IA verified 2026-12-13.) NY: taxcalc.ny_recapture_tax (601(d-5)). IN: county_tax (92 counties, picker).
- 2027: data/rules_2027.json (Rev. Proc. 2026-35 brackets/std deduction/65+ extra, gift $20k, 401(k) $25.5k); taxcalc.brackets_2027_compare. 2027 EITC + SS wage base not stored yet. Home office: taxcalc.home_office (simplified vs Form 8829, tax via 1099 engine). EITC: taxcalc.eitc (Rev. Proc. 2025-32 via IRB 2025-45; not wired into calculate()). Gift: taxcalc.transfer_tax/gift_tax (2001(c), $19k/$15M). Roth: taxcalc.roth_conversion (engine with/without; no basis).
- New engines: taxcalc.w4_plan, refund_estimate (CTC + EITC), bonus_tax (rules supplemental_wages), amt (rules amt). EITC 2027 via eitc(year=2027).
- Not modeled: most credits (CDCC), MFS, blindness deduction, state subtractions, local taxes, Form 2210 penalty, capital losses, RMDs, car loan MAGI add-backs, Schedule 1 adjustments in the SS worksheet.

## Backlog
2026-12-24: 0 unblocked Agent items left (R13 rest dated 12-28); Design left: P1 affiliate button (blocked #29), P2 refund picture, P3 Schedule 1-A outline, P3 re-audit for Tuesdays. M4/M5 wait on Inbox #29; R38/R13/R90 recheck 12-28; Ahrefs reset 12-29 (R54, R101, R102, R106).

## Decisions (newest first, keep)
- 2026-12-11 e: paycheck pages gate on sourced withholding (R14); MD uses guide table-rate round-up for local rates, AA/Frederick not modeled; OH uses Aug 2026 tables; CA 2027 tables verified cell-by-cell via fetch tool.
- 2026-12-11: Tracker lists a state only with an official source (revenue dept, legislature, fiscal office); AGI starting point alone is not proof. MT rests on the Legislative Fiscal Division estimate. Embeds noindex/out of sitemap. ND follows table math over its one printed example ($13 vs $14). Self-merge rule logged.

## Chain
chain_date: 2026-12-24
chain_count: 0
last_refill_fired: 2026-12-21T04:10Z
decision: NO CHAIN 2026-12-24 — 2 Agent items finished but 0 unblocked Agent items remain (needs 3).

## Waiting on Brock
1. Inbox #29: 12 AdSense decide, 15 FlexOffers signup; 1 TaxAct approval (CJ).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
