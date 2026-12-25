# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-25 (nightly, agent/2026-12-25) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Money (monetization mandate, Brock 2026-12-18)
- Shortest path to first dollar (target: ads or affiliate live by 2027-01-15): a tax-software paid link (FlexOffers → H&R Block / TaxSlayer) in the built, hidden slot on the state tax + paycheck pages, where 14,586 of 19,225 impressions and 23 of 33 clicks are (TX + FL, GSC 11-26..12-23); AdSense as the second path; a mileage/gig app (M8: Everlance/Found via Impact, MileIQ via FlexOffers) for the gig pages.
- 2026-12-24: email box LIVE (Buttondown `statestaxcalc`, Brock #29 item 13). Keeper + FlyFin signups dead (Brock #29 item 11, 12-23) → M4 blocked, recheck 2027-02-15.
- 2026-12-25: M8 round 4 — Found (Impact) accepts publishers, no traffic minimum stated, payout not stated on its page → Inbox #29 item 16 (Impact signup); Everlance unconfirmed (no first-party page); MileIQ still on FlexOffers ($6–$240/lead). Email box added to /2026-tax-brackets, /w4-calculator, /tax-refund-calculator (C3). 6 link prospects + drafts (L1, outreach OFF, nothing sent).
- Blocking it: accounts only Brock can open — Inbox #29 item 16 (Impact → Found), item 15 (FlexOffers signup, numbers refreshed 2026-12-24 b) and item 12 (AdSense yes/no); TaxAct (CJ) still pending; TurboTax, FreeTaxUSA declined; Keeper/FlyFin dead (recheck 2027-02-15). Paid-link slot, /privacy and email box are built; the email box is live.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-21 GSC (11-23..12-20, data/raw/gsc_statestaxcalc_2026-11-23_2026-12-20.csv): 59 pages, 7,675 impressions, 16 clicks (8x the 12-18 pull). FL 2,686 impr / 8 clicks / pos 11.4; IL 1,326 / 2; TX 931 / 4; CA 708 pos 44; OK 329 pos 15; /2026-tax-brackets 310 / 2 (MFJ query pos 1.0). "tax calculator" 3,656 impr pos 7.3, 14 clicks, now on Florida (was Illinois).
- 2026-12-24 GSC (11-26..12-23, data/raw/gsc_statestaxcalc_2026-11-26_2026-12-23.csv): 72 pages, 19,225 impressions, 33 clicks. TX 7,829 / 11 / pos 7.4; FL 6,757 / 12 / pos 8.6; IL 973 / 1; CA 728 pos 46; /2026-tax-brackets 577 / 5; /tax-refund-calculator 455 pos 65; OK 320 pos 14; /w4-calculator 148 / 3. "tax calculator" 10,441 impr pos 6.2, 24 clicks. DR 0.
- Ahrefs US 12-06..12-10 (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; 157 state paycheck kw 579K/mo at KD<=20.
- Ahrefs units: 2026-12-24 refill b 0 (178,732/200,000 = 89%, API keyword tools skipped; 12-24 interactive UI sweep 0 units, data/raw/ahrefs_ui_gap_sweep_2026-12-24.md); every run since 12-11 used 0; resets 2026-12-29.

## Code state (2026-12-20)
- Run 2026-12-25 (agent/2026-12-25, Friday): no Brock answers. Housekeeping (6 checked → docs/BACKLOG_DONE.md). 5 items: M8 (docs/affiliate_research.md Round 4, Inbox #29 item 16), C3 (email box on 3 pages; tests/test_email_capture.py), L1 (6 prospects + 6 drafts in data/outreach/, 18 searches logged; 10 not reached, no padding), B1 (bonus link on all paycheck pages, rate from rules supplemental_wages; /bonus-tax-calculator 5 → 48 contextual inbound), N2 (HSA 2027 H2 + meta on /401k-contribution-limits from rules_2027, Rev. Proc. 2026-24). S1 STATE fixes. 669 tests pass.
- Run 2026-12-24 (agent/2026-12-24, Thursday): Brock answers acted on (#29 items 11, 13). 3 items: email box switched on (data/site_config.json); R16 Oregon paycheck page /paycheck-calculator/oregon (150-206-436 Rev. 12-31-25 formula, Example 1 $1,789 + Example 2 reproduced, transit tax 0.1% line; tests/test_oregon_withholding.py); R13 Rhode Island 2027 withholding in rules_2027.json (booklet weekly example $87.06; test_2027_rhode_island_booklet; 2 half-cent wage-table cells round 19.12 vs booklet 19.13 — shared rounding left alone). Preflight note: R16/R13 lines still carried old 'blocked:' text but their 12-23 notes say UNBLOCKED; treated as unblocked. 665 tests pass.
- Refill 2026-12-24 b (agent/2026-12-24-b): design audit 13/16 (docs/DESIGN.md); 10 Agent + 6 Design items added; R106/R54 gates passed (UI sweep), R102 done, R101 dropped; Inbox #29 numbers refreshed.
- main @ PR #86 (2026-12-25) before this run. Agent PRs self-merge when checks pass and the diff has no major change (DECISIONS.md 2026-12-11). Hourly PA task deploys main within the hour.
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
- 2027: data/rules_2027.json (Rev. Proc. 2026-35 brackets/std deduction/65+ extra, gift $20k, 401(k) $25.5k); taxcalc.brackets_2027_compare. rules_2027.json also has eitc and fica (SS wage base $192,300, SSA 2027 COLA fact sheet). Home office: taxcalc.home_office (simplified vs Form 8829, tax via 1099 engine). EITC: taxcalc.eitc (Rev. Proc. 2025-32 via IRB 2025-45; not wired into calculate()). Gift: taxcalc.transfer_tax/gift_tax (2001(c), $19k/$15M). Roth: taxcalc.roth_conversion (engine with/without; no basis).
- New engines: taxcalc.w4_plan, refund_estimate (CTC + EITC), bonus_tax (rules supplemental_wages), amt (rules amt). EITC 2027 via eitc(year=2027).
- Not modeled: most credits (CDCC), MFS, blindness deduction, state subtractions, local taxes, capital losses, car loan MAGI add-backs, Schedule 1 adjustments in the SS worksheet.

## Backlog
2026-12-25: 7 unblocked Agent items left (C4, R106b, R54b, N1, N3, N4 + design). 2026-12-24 b: Backlog depth: 10 unblocked Agent items (ran out of justified work) — M8, C3, C4, L1, R106b, R54b, N1–N4; 8 unblocked Design items (2 P1 form-on-phone). Blocked: M4/M5 (Inbox #29), R38/R13/R90 recheck 12-28, R103 2027-01-05, R104 2027-01-15.

## Decisions (newest first, keep)
- 2026-12-11 e: paycheck pages gate on sourced withholding (R14); MD uses guide table-rate round-up for local rates, AA/Frederick not modeled; OH uses Aug 2026 tables; CA 2027 tables verified cell-by-cell via fetch tool.
- 2026-12-11: Tracker lists a state only with an official source (revenue dept, legislature, fiscal office); AGI starting point alone is not proof. MT rests on the Legislative Fiscal Division estimate. Embeds noindex/out of sitemap. ND follows table math over its one printed example ($13 vs $14). Self-merge rule logged.

## Chain
chain_date: 2026-12-25
chain_count: 1
last_refill_fired: 2026-12-25T06:00Z
decision: CHAIN 2026-12-25 — 5 items done, 6 unblocked Agent items left (>= 3), count 0 < 2.

## Waiting on Brock
1. Inbox #29: 12 AdSense decide, 15 FlexOffers signup, 16 Impact signup → Found; 1 TaxAct approval (CJ).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
