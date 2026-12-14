# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-14 (nightly) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-12 GSC (11-14..12-11, data/raw/gsc_statestaxcalc_2026-11-14_2026-12-11.csv): 2 clicks; IL 1,167 impr pos 10.8; CA 642 pos 41.9; NY 616 pos 15.1 ("new york state tax refund calculator" pos 5.4); OK 330 pos 15.8; OR 71; MD 43. Unchanged vs 12-11.
- 2026-12-11 GSC via Ahrefs (11-12..12-10, data/raw/gsc_statestaxcalc_2026-11-12_2026-12-10.csv): 3 clicks. IL 1,172 impr pos 10.8 (2 clicks; "tax calculator" 971 impr pos 6.0); NY 610 pos 14.8 with NYC queries at pos 3.5–6 and 0 clicks (NYC tax not modeled); CA 666 pos 40.5; OK 348 pos 15.7 ("tax calculator oklahoma" pos 4.7); FL 233 / TX 226 pos ~50; overtime calc 41 pos 27. GSC listed www URLs while canonicals said apex; fixed 12-12 f (R1: site now canonical on www).
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06/07 Ahrefs US (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; SE tax calc 8.4k; 1099 calc 7.3k; schedule 1-a 6.3k/KD3; social security tax calc 2.4k/KD8.
- 2026-12-08 Ahrefs (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators 157 kw, 579K/mo at KD<=20; missouri 7.8k, virginia 7.4k, wisconsin 6.8k, utah 5.9k.
- 2026-12-10 Ahrefs US (data/raw/ahrefs_paycheck_states2_us_2026-12-10.csv): sc 2.1k+1.7k, ct 2.6k+0.7k, kansas 2.5k, hawaii 1.8k, mississippi 1.2k, montana 1.1k, new mexico 900, dc 900 paycheck calculator (KD 0–2).
- Ahrefs units: 2026-12-14 nightly 0; 2026-12-13 chain 1: 0; 2026-12-13 nightly 0 (no keyword pulls); 2026-12-12 g refill 0 (workspace 176,526/200,000 = 88% → keyword/SERP tools skipped; GSC free); 2026-12-12 f 0; 2026-12-12 e 0 (workspace still 176,526/200,000 on 12-12 15:03Z, resets 12-29); 2026-12-12 d 0; 2026-12-12 c 0; 2026-12-12 b 0; 2026-12-12 nightly 0; 2026-12-11 nightly h 0; nightly g 0; nightly f 0; nightly e 0; nightly c 0; refill #3 0 (no API keyword calls, Brock's request); refill #2 0 (88% used, keyword tools skipped); 2026-12-11 refill 0 (workspace 176,526/200,000 = 88% → keyword tools skipped, resets 2026-12-29); 12-11 nightly 0; 12-10 runs: k 0, j 465, others 0. 

## Code state (2026-12-14)
- main @ PR #58 (merged by Brock) before this run. Agent PRs self-merge when checks pass and the diff has no major change (DECISIONS.md 2026-12-11). Hourly PA task deploys main within the hour.
- Run 2026-12-13 (agent/2026-12-13): design overtime calculator result-first + live (shots docs/design/shots/2026-12-13/); R59 W-4 2027 switch (taxcalc.tax_rules(2027), CTC $2,300/$1,800); R60 state payroll premiums in state-page take-home (CA/NJ/NY/WA/RI/AK); R61 state refund from W-2 box 17; new pages /savers-match-calculator (R62), /scholarship-tax-credit-calculator (R64), /401k-contribution-limits (R65); R63/R67/R68 titles; R66 hub overtime note; R70 state rate answer; R77 refund timing; R82 OG tags (after_request); R69 TOPIC_LINKS + scripts/internal_links.py. 535 tests pass.
- Chain run 1 2026-12-13 (same branch/PR #58): design capital gains result-first + live (docs/design/shots/2026-12-13b/); R71–R74, R76 held-state rechecks (all still held; docs/state_research.md 'Re-checked 2026-12-13'); R79 Form 1099-DA section; R83 sitemap lastmod (app.page_lastmod); R80 /kiddie-tax-calculator (taxcalc.kiddie_tax); R81 /rmd-calculator (taxcalc.rmd); R78 bonus 2027 switch + severance; R75 Iowa verified (low_income + personal_credit in FTI branch). 553 tests pass.
- Run 2026-12-14 (agent/2026-12-14): design next-step box on 26 more calculators (app.PAGE_NEXT_STEPS; every CALCULATORS page except 5 guides now has one; shots docs/design/shots/2026-12-14/). Rechecks: SC still held (SCDOR WH-1603F Rev. 11/4/25 and Nov 6, 2025 news still 0/3/6%, not Act 110); DC no 2026 FR-230 found. 554 tests pass.
- 41 standalone calculators/guides (incl. W-4, refund, bonus, AMT, Saver's Match, scholarship credit, contribution limits, kiddie tax, RMD) (+ /2026-tax-brackets) + tracker + /about + /mileage-deduction-calculator + paycheck hub + 40 state paycheck pages (now incl. MA, OH, MD, AZ, IA, AL; gate = sourced withholding, R14) + NYC paycheck page (all verified income-tax states except DC, SC) + /1099-tax-calculator/california; 38 of 51 state tax pages verified (Iowa added 2026-12-13).
- Blog: app.blog_helpers renders posts marked live=True through Jinja (numbers from taxcalc/rules at request time; unverified states raise). 19 of 20 posts live; Illinois post has an engine-checked static table.
- Live results: static/js/live.js fetches the same GET URL and swaps #results, [data-live-steps] and the mini-bar; server stays the only place math runs. Used on overtime, tips, senior, car-loan, Trump account, Social Security, 1099 threshold.
- Page weight: base.html loads static/vendor/bootstrap.purged.css (36 KB; scripts/purgecss.config.cjs, PurgeCSS 6.0.0) and no Bootstrap JS; tests/test_page_weight.py guards missing classes. static/vendor/bootstrap.min.css stays as the purge source; bootstrap.bundle.min.js and chart.umd.js are unused files.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+); state_items= adds WA PFML, WA Cares, AK UI, CA SDI. taxcalc.state_withholding: CA EDD Method B, IL IL-700-T, NC NC-30 (4.09%), GA Table E (4.99%), VA guide formula (Rev. 10/26), MO Form 4282 formula (36 DOR table cells), WI W-166 (1/26) alternate formula (3 guide examples + 6 table cells; WT-4 exemptions $400), UT Pub. 14 Rev. 4/26 schedules (for pay periods from 2026-06-01; rounded to dollar; Example 2 + 4 table cells), PA flat 3.07% on pay minus section 125 health only (taxes_401k; 61 Pa. Code 113.3), NY NYS-50-T-NYS (1/26) Method II (+PFL 0.432% to $95,348.76, DBL 0.5% max 60¢/wk via weekly_max), NJ withholding tables (Oct 2020, still current) Rate A/B (+UI/WF 0.425% to $44,800, TDI 0.19% + FLI 0.23% to $171,100), MI Form 446 4.25% after $5,900/exemption, IN DN #1 (R47/10-26) 2.95% + county on the same base ($1,000/$1,500 exemptions ÷ periods; county rates from states.json county_tax, Boone override 0.0171), KY 2026 formula (×periods − $3,360 × 3.5% ÷ periods, cents), OK OW-2 2026 percentage tables (= annual table ÷ periods; $1,000 allowances; rounded to dollar; HOH→single), MN 2026 booklet p.34 formula ($5,300/allowance, annual chart, rounded; HOH→single). KS KW-100 percentage tables (July 2024 tables = 2026 law; $9,160/$18,320 + $2,320 HOH/dependent ÷ periods; dollar). HI Booklet A 2026 annualized ($1,144/allowance + $4,350 lump sum; tables to 7.9%; cents). MS DOR 2026 flowchart (89-350 exemptions + std deduction, 4% over $10k, dollar; both-working split $6k assumed). CT TPG-211 2026 Tables A–E (codes F/B/C/A by filing; cents; = statute engine). MT guide V4 Nov 2025 per-period A + B×(G − C), no allowances, nearest dollar (guide text says round up). NM FYI-104 (11/2025) annual Table 7 ÷ periods (rows to dollar, bases to cent; zero bracket = half federal std deduction). DE Employer's Guide sec. 17 annualized ($3,250/$6,500, table, −$110/allowance; cents, half up). WV IT-100.2A March 2026 (SB 392): $2,000/exemption, two-earner default, one-earner = both_working flag; nearest dollar.
- 1099 thresholds: taxcalc.form_1099_check, rules_2026.json form_1099_thresholds (6041(a) $2,000 or more; 6050W(e) > $20,000 and > 200; cards none; royalties $10). 2027 indexed amount not published.
- Social Security: taxcalc.calculate(tax_exempt_interest=) counts it in the 86 test only; app.ss_worksheet = Pub. 915 (2026) Worksheet 1 lines 1–19.
- Underpayment penalty: taxcalc.underpayment_penalty (Form 2210 regular method, rules underpayment_penalty rates 6/7/7/8% through 2027-03-31; Apr–Jun 2027 rate not out → backlog item dated 2027-03-01).
- Dependent care: taxcalc.care_credit_rate / dependent_care (21(a)(2) 50%→35%→20%, $3k/$6k minus FSA, FSA $7,500, credit capped at income tax per 26(a)). SALT: taxcalc.salt_deduction ($40,400 − 30% over $505k, floor $10k; itemize vs standard; 37%-bracket §68 trim not modeled). Child tax credit: taxcalc.child_tax_credit (3+ children Part II-B method when SS taxes passed). Schedule 1-A: taxcalc.schedule_1a (draft form). Trump account: taxcalc.trump_account.
- Held states (14, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL, CO (final 2026 rate); need engine work — OH, MA. (IA verified 2026-12-13.) NY: taxcalc.ny_recapture_tax (601(d-5)). IN: county_tax (92 counties, picker).
- 2027: data/rules_2027.json (Rev. Proc. 2026-35 brackets/std deduction/65+ extra, gift $20k, 401(k) $25.5k); taxcalc.brackets_2027_compare. 2027 EITC + SS wage base not stored yet. Home office: taxcalc.home_office (simplified vs Form 8829, tax via 1099 engine). EITC: taxcalc.eitc (Rev. Proc. 2025-32 via IRB 2025-45; not wired into calculate()). Gift: taxcalc.transfer_tax/gift_tax (2001(c), $19k/$15M). Roth: taxcalc.roth_conversion (engine with/without; no basis).
- New engines: taxcalc.w4_plan, refund_estimate (CTC + EITC), bonus_tax (rules supplemental_wages), amt (rules amt). EITC 2027 via eitc(year=2027).
- Not modeled: most credits (CDCC), MFS, blindness deduction, state subtractions, local taxes, Form 2210 penalty, capital losses, RMDs, car loan MAGI add-backs, Schedule 1 adjustments in the SS worksheet.


## Backlog
Nightly 2026-12-14: 1 Design item done; no unblocked Agent items (R38 mileage + R13 rechecks due 12-15; R54 waits for the 2026-12-29 Ahrefs reset; SC/DC paycheck, R16, T8, CO wait on state publications). Left: 4 unblocked Design items (one per run) + the re-audit after them. Next refill can make tasks to read Nebraska's 2026 final forms and Maine's phase-out worksheet.
## Blocked
- Affiliate links: FreeTaxUSA declined 2026-12-09; TaxAct pending (Inbox #29 item 1). Reapply FreeTaxUSA after 2027-02-15 with traffic numbers.
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-11 e: paycheck pages gate on sourced withholding (R14); MD uses guide table-rate round-up for local rates, AA/Frederick not modeled; OH uses Aug 2026 tables; CA 2027 tables verified cell-by-cell via fetch tool.
- 2026-12-11: Tracker lists a state only with an official source (revenue dept, legislature, fiscal office); AGI starting point alone is not proof. MT rests on the Legislative Fiscal Division estimate. Embeds noindex/out of sitemap. ND follows table math over its one printed example ($13 vs $14). Self-merge rule logged.

## Chain
chain_date: 2026-12-14
chain_count: 1
last_refill_fired: 2026-12-13T05:55Z
decision: CHAIN — 1 item done; 4 unblocked Design items remain (>= 3); chain_count 0 → 1 (< 10). Each run can only take 1 Design item (no unblocked Agent items).

## Waiting on Brock
0. Merge PR #59 (checks green; self-merge refused by the permission check 2026-12-14; Inbox #29 item 4).
1. TaxAct approval email from CJ (Inbox #29 item 1); optional TurboTax application.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
