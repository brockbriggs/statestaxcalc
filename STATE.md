# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-11 (nightly run g, chain run 2) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-11 GSC via Ahrefs (11-12..12-10, data/raw/gsc_statestaxcalc_2026-11-12_2026-12-10.csv): 3 clicks. IL 1,172 impr pos 10.8 (2 clicks; "tax calculator" 971 impr pos 6.0); NY 610 pos 14.8 with NYC queries at pos 3.5–6 and 0 clicks (NYC tax not modeled); CA 666 pos 40.5; OK 348 pos 15.7 ("tax calculator oklahoma" pos 4.7); FL 233 / TX 226 pos ~50; overtime calc 41 pos 27. GSC lists www URLs (and apex for 2 pages) while canonicals say apex (backlog R1).
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06/07 Ahrefs US (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; SE tax calc 8.4k; 1099 calc 7.3k; schedule 1-a 6.3k/KD3; social security tax calc 2.4k/KD8.
- 2026-12-08 Ahrefs (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators 157 kw, 579K/mo at KD<=20; missouri 7.8k, virginia 7.4k, wisconsin 6.8k, utah 5.9k.
- 2026-12-10 Ahrefs US (data/raw/ahrefs_paycheck_states2_us_2026-12-10.csv): sc 2.1k+1.7k, ct 2.6k+0.7k, kansas 2.5k, hawaii 1.8k, mississippi 1.2k, montana 1.1k, new mexico 900, dc 900 paycheck calculator (KD 0–2).
- Ahrefs units: 2026-12-11 nightly g 0; nightly f 0; nightly e 0; nightly c 0; refill #3 0 (no API keyword calls, Brock's request); refill #2 0 (88% used, keyword tools skipped); 2026-12-11 refill 0 (workspace 176,526/200,000 = 88% → keyword tools skipped, resets 2026-12-29); 12-11 nightly 0; 12-10 runs: k 0, j 465, others 0. 

## Code state (2026-12-11)
- main @ PR #47 before this run. Agent PRs self-merge when checks pass and the diff has no major change (authorized 2026-12-10; DECISIONS.md). Hourly PA task deploys main within the hour.
- Run e (PR #47, merged): next-step button; CA 2027 Method B + SDI 1.4% (rules_2027.json); 2027 status logs (NY 1/27, NJ 2027 labor rates, MO 2027 formula, IA 2027 formula out → R11/R12/R13); /mileage-deduction-calculator; no-income-tax answer block; state rate tables; Illinois depth; R14 gate; OH + MD paycheck pages.
- Run f (PR #48, merged): compare page H1/title name both states (design); AZ (A-4 %), IA (2026 formula, 6 official examples), AL (booklet formula, example reproduced) paycheck pages. R19 MA held (no regular-wage example; paraphrased exemption table). 416 tests pass.
- Run g (agent/2026-12-11-g): overtime H1 subtitle removed (design); /no-tax-on-overtime-calculator/california + /no-tax-on-tips-calculator/california (app.state_ot_tips: CA tax with vs without the amount, SDI; OT_TIPS_STATE_PAGES); Texas overtime H2; overtime/tips row on all 51 state pages; titles ≤65 (app.fit_title) + metas ≤165; JSON-LD on every page (app.jsonld); NY recapture explainer; CA BHST/SDI note. 433 tests pass. R38: 2027 mileage rate not out (checked 12-11).
- 31 standalone calculators/guides (+ /2026-tax-brackets) + tracker + /about + /mileage-deduction-calculator + paycheck hub + 39 state paycheck pages (now incl. OH, MD, AZ, IA, AL; gate = sourced withholding, R14) + NYC paycheck page (all verified income-tax states except DC, SC) + /1099-tax-calculator/california; 37 of 51 state tax pages verified.
- Blog: app.blog_helpers renders posts marked live=True through Jinja (numbers from taxcalc/rules at request time; unverified states raise). 19 of 20 posts live; Illinois post has an engine-checked static table.
- Live results: static/js/live.js fetches the same GET URL and swaps #results, [data-live-steps] and the mini-bar; server stays the only place math runs. Used on overtime, tips, senior, car-loan, Trump account, Social Security, 1099 threshold.
- Page weight: base.html loads static/vendor/bootstrap.purged.css (36 KB; scripts/purgecss.config.cjs, PurgeCSS 6.0.0) and no Bootstrap JS; tests/test_page_weight.py guards missing classes. static/vendor/bootstrap.min.css stays as the purge source; bootstrap.bundle.min.js and chart.umd.js are unused files.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+); state_items= adds WA PFML, WA Cares, AK UI, CA SDI. taxcalc.state_withholding: CA EDD Method B, IL IL-700-T, NC NC-30 (4.09%), GA Table E (4.99%), VA guide formula (Rev. 10/26), MO Form 4282 formula (36 DOR table cells), WI W-166 (1/26) alternate formula (3 guide examples + 6 table cells; WT-4 exemptions $400), UT Pub. 14 Rev. 4/26 schedules (for pay periods from 2026-06-01; rounded to dollar; Example 2 + 4 table cells), PA flat 3.07% on pay minus section 125 health only (taxes_401k; 61 Pa. Code 113.3), NY NYS-50-T-NYS (1/26) Method II (+PFL 0.432% to $95,348.76, DBL 0.5% max 60¢/wk via weekly_max), NJ withholding tables (Oct 2020, still current) Rate A/B (+UI/WF 0.425% to $44,800, TDI 0.19% + FLI 0.23% to $171,100), MI Form 446 4.25% after $5,900/exemption, IN DN #1 (R47/10-26) 2.95% + county on the same base ($1,000/$1,500 exemptions ÷ periods; county rates from states.json county_tax, Boone override 0.0171), KY 2026 formula (×periods − $3,360 × 3.5% ÷ periods, cents), OK OW-2 2026 percentage tables (= annual table ÷ periods; $1,000 allowances; rounded to dollar; HOH→single), MN 2026 booklet p.34 formula ($5,300/allowance, annual chart, rounded; HOH→single). KS KW-100 percentage tables (July 2024 tables = 2026 law; $9,160/$18,320 + $2,320 HOH/dependent ÷ periods; dollar). HI Booklet A 2026 annualized ($1,144/allowance + $4,350 lump sum; tables to 7.9%; cents). MS DOR 2026 flowchart (89-350 exemptions + std deduction, 4% over $10k, dollar; both-working split $6k assumed). CT TPG-211 2026 Tables A–E (codes F/B/C/A by filing; cents; = statute engine). MT guide V4 Nov 2025 per-period A + B×(G − C), no allowances, nearest dollar (guide text says round up). NM FYI-104 (11/2025) annual Table 7 ÷ periods (rows to dollar, bases to cent; zero bracket = half federal std deduction). DE Employer's Guide sec. 17 annualized ($3,250/$6,500, table, −$110/allowance; cents, half up). WV IT-100.2A March 2026 (SB 392): $2,000/exemption, two-earner default, one-earner = both_working flag; nearest dollar.
- 1099 thresholds: taxcalc.form_1099_check, rules_2026.json form_1099_thresholds (6041(a) $2,000 or more; 6050W(e) > $20,000 and > 200; cards none; royalties $10). 2027 indexed amount not published.
- Social Security: taxcalc.calculate(tax_exempt_interest=) counts it in the 86 test only; app.ss_worksheet = Pub. 915 (2026) Worksheet 1 lines 1–19.
- Underpayment penalty: taxcalc.underpayment_penalty (Form 2210 regular method, rules underpayment_penalty rates 6/7/7/8% through 2027-03-31; Apr–Jun 2027 rate not out → backlog item dated 2027-03-01).
- Dependent care: taxcalc.care_credit_rate / dependent_care (21(a)(2) 50%→35%→20%, $3k/$6k minus FSA, FSA $7,500, credit capped at income tax per 26(a)). SALT: taxcalc.salt_deduction ($40,400 − 30% over $505k, floor $10k; itemize vs standard; 37%-bracket §68 trim not modeled). Child tax credit: taxcalc.child_tax_credit; 3+ children SS method not modeled. Schedule 1-A: taxcalc.schedule_1a (draft form). Trump account: taxcalc.trump_account.
- Held states (14, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL, CO (final 2026 rate); need engine work — OH, MA, IA. NY: taxcalc.ny_recapture_tax (601(d-5)). IN: county_tax (92 counties, picker).
- 2027: data/rules_2027.json (Rev. Proc. 2026-35 brackets/std deduction/65+ extra, gift $20k, 401(k) $25.5k); taxcalc.brackets_2027_compare. 2027 EITC + SS wage base not stored yet. Home office: taxcalc.home_office (simplified vs Form 8829, tax via 1099 engine). EITC: taxcalc.eitc (Rev. Proc. 2025-32 via IRB 2025-45; not wired into calculate()). Gift: taxcalc.transfer_tax/gift_tax (2001(c), $19k/$15M). Roth: taxcalc.roth_conversion (engine with/without; no basis).
- Not modeled: most credits (EITC outside its own page, CDCC), MFS, blindness deduction, state subtractions, local taxes, Form 2210 penalty, capital losses, RMDs, car loan MAGI add-backs, Schedule 1 adjustments in the SS worksheet.

## Backlog
Nightly g 2026-12-11: done Design overtime subtitle, R31, R32, R33, R34, R35, R36, R43, R44, R45 (10). R38 logged (not out; recheck 12-15). Next up: R11/R12/R13 (2027 state withholding), R6 (after final 15-T), R39, R40, R41, R42, R46–R48, R55–R56, R19 MA (retry verbatim), Design: tracker intro, gig stacked bar, re-audit. Still blocked: R1 (Inbox item 2), R16 (no primary OR 2026 formula), T8 + CO (2026 state forms ~Jan), affiliate (TaxAct), dated items (02-15, 03-01).
## Blocked
- Affiliate links: FreeTaxUSA declined 2026-12-09; TaxAct pending (Inbox #29 item 1). Reapply FreeTaxUSA after 2027-02-15 with traffic numbers.
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-11 e: paycheck pages gate on sourced withholding (R14); MD uses guide table-rate round-up for local rates, AA/Frederick not modeled; OH uses Aug 2026 tables; CA 2027 tables verified cell-by-cell via fetch tool.
- 2026-12-11: Tracker lists a state only with an official source (revenue dept, legislature, fiscal office); AGI starting point alone is not proof. MT rests on the Legislative Fiscal Division estimate. Embeds noindex/out of sitemap. ND follows table math over its one printed example ($13 vs $14). Self-merge rule logged.

## Chain
chain_date: 2026-12-11
chain_count: 2
chain_cap_today: 3 runs total (Brock request 2026-12-11 20:23 PT, passed with this run's trigger)
last_refill_fired: 2026-12-12T01:11Z
decision: CHAIN (run g finished 10 items; ~30 Agent + 3 Design unblocked remain; run 2 of up to 3)

## Waiting on Brock
1. TaxAct approval email from CJ (Inbox #29 item 1); optional TurboTax application.
2. 1-minute check: does www.statestaxcalc.com redirect to statestaxcalc.com? (Inbox #29 item 2; unblocks R1).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
