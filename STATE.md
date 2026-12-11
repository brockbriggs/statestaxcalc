# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-10 (run j, nightly) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-08 GSC via Ahrefs (project 10840874), 2026-11-08..12-07: /tax-calculator/illinois 1,170 impr, 2 clicks, pos 10.2; oklahoma 331 impr, 1 click; new-york 577 impr pos 12.9; california 744 pos 36.6. New calculator pages not yet showing impressions.
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06/07 Ahrefs US (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; SE tax calc 8.4k; 1099 calc 7.3k; schedule 1-a 6.3k/KD3; social security tax calc 2.4k/KD8.
- 2026-12-08 Ahrefs (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators 157 kw, 579K/mo at KD<=20; missouri 7.8k, virginia 7.4k, wisconsin 6.8k, utah 5.9k.
- 2026-12-10 Ahrefs US (data/raw/ahrefs_paycheck_states2_us_2026-12-10.csv): sc 2.1k+1.7k, ct 2.6k+0.7k, kansas 2.5k, hawaii 1.8k, mississippi 1.2k, montana 1.1k, new mexico 900, dc 900 paycheck calculator (KD 0–2).
- Ahrefs units: 2026-12-10 run j 465; run i 0; nightly g 0; f 0; e 0; surge r2 0; c 0; r1 0; b 0; 12-10 nightly 0; 12-09 runs 0. Workspace 156,133/200,000 used before 12-07 refill (resets 2026-12-29).

## Code state (2026-12-10)
- main @ PR #38 merged 2026-12-10 (run i: IN/KY/OK/MN paycheck). Hourly PA task deploys main within the hour of a merge. Brock merges by hand.
- Open agent PR: agent/2026-12-10-g (run j): paycheck pages for Kansas, Hawaii, Mississippi, Connecticut; /1099-tax-calculator/california. 327 tests pass. Design section: only the affiliate button left (blocked on TaxAct).
- Blog: app.blog_helpers renders posts marked live=True through Jinja (numbers from taxcalc/rules at request time; unverified states raise). 19 of 20 posts live; Illinois post has an engine-checked static table.
- 29 standalone calculators/guides (+ /gift-tax-calculator, /roth-conversion-tax-calculator 12-10 g) + /about + paycheck hub + 28 state paycheck pages (TX FL NV TN NH WY WA AK + CA IL NC GA VA MO WI UT PA NY NJ MI IN KY OK MN KS HI MS CT) + /1099-tax-calculator/california; 37 of 51 state tax pages verified.
- Live results: static/js/live.js fetches the same GET URL and swaps #results, [data-live-steps] and the mini-bar; server stays the only place math runs. Used on overtime, tips, senior, car-loan, Trump account, Social Security, 1099 threshold.
- Page weight: base.html loads static/vendor/bootstrap.purged.css (36 KB; scripts/purgecss.config.cjs, PurgeCSS 6.0.0) and no Bootstrap JS; tests/test_page_weight.py guards missing classes. static/vendor/bootstrap.min.css stays as the purge source; bootstrap.bundle.min.js and chart.umd.js are unused files.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+); state_items= adds WA PFML, WA Cares, AK UI, CA SDI. taxcalc.state_withholding: CA EDD Method B, IL IL-700-T, NC NC-30 (4.09%), GA Table E (4.99%), VA guide formula (Rev. 10/26), MO Form 4282 formula (36 DOR table cells), WI W-166 (1/26) alternate formula (3 guide examples + 6 table cells; WT-4 exemptions $400), UT Pub. 14 Rev. 4/26 schedules (for pay periods from 2026-06-01; rounded to dollar; Example 2 + 4 table cells), PA flat 3.07% on pay minus section 125 health only (taxes_401k; 61 Pa. Code 113.3), NY NYS-50-T-NYS (1/26) Method II (+PFL 0.432% to $95,348.76, DBL 0.5% max 60¢/wk via weekly_max), NJ withholding tables (Oct 2020, still current) Rate A/B (+UI/WF 0.425% to $44,800, TDI 0.19% + FLI 0.23% to $171,100), MI Form 446 4.25% after $5,900/exemption, IN DN #1 (R47/10-26) 2.95% + county on the same base ($1,000/$1,500 exemptions ÷ periods; county rates from states.json county_tax, Boone override 0.0171), KY 2026 formula (×periods − $3,360 × 3.5% ÷ periods, cents), OK OW-2 2026 percentage tables (= annual table ÷ periods; $1,000 allowances; rounded to dollar; HOH→single), MN 2026 booklet p.34 formula ($5,300/allowance, annual chart, rounded; HOH→single). KS KW-100 percentage tables (July 2024 tables = 2026 law; $9,160/$18,320 + $2,320 HOH/dependent ÷ periods; dollar). HI Booklet A 2026 annualized ($1,144/allowance + $4,350 lump sum; tables to 7.9%; cents). MS DOR 2026 flowchart (89-350 exemptions + std deduction, 4% over $10k, dollar; both-working split $6k assumed). CT TPG-211 2026 Tables A–E (codes F/B/C/A by filing; cents; = statute engine).
- 1099 thresholds: taxcalc.form_1099_check, rules_2026.json form_1099_thresholds (6041(a) $2,000 or more; 6050W(e) > $20,000 and > 200; cards none; royalties $10). 2027 indexed amount not published.
- Social Security: taxcalc.calculate(tax_exempt_interest=) counts it in the 86 test only; app.ss_worksheet = Pub. 915 (2026) Worksheet 1 lines 1–19.
- Underpayment penalty: taxcalc.underpayment_penalty (Form 2210 regular method, rules underpayment_penalty rates 6/7/7/8% through 2027-03-31; Apr–Jun 2027 rate not out → backlog item dated 2027-03-01).
- Dependent care: taxcalc.care_credit_rate / dependent_care (21(a)(2) 50%→35%→20%, $3k/$6k minus FSA, FSA $7,500, credit capped at income tax per 26(a)). SALT: taxcalc.salt_deduction ($40,400 − 30% over $505k, floor $10k; itemize vs standard; 37%-bracket §68 trim not modeled). Child tax credit: taxcalc.child_tax_credit; 3+ children SS method not modeled. Schedule 1-A: taxcalc.schedule_1a (draft form). Trump account: taxcalc.trump_account.
- Held states (14, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL, CO (final 2026 rate); need engine work — OH, MA, IA. NY: taxcalc.ny_recapture_tax (601(d-5)). IN: county_tax (92 counties, picker).
- 2027: data/rules_2027.json (Rev. Proc. 2026-35 brackets/std deduction/65+ extra, gift $20k, 401(k) $25.5k); taxcalc.brackets_2027_compare. 2027 EITC + SS wage base not stored yet. Home office: taxcalc.home_office (simplified vs Form 8829, tax via 1099 engine). EITC: taxcalc.eitc (Rev. Proc. 2025-32 via IRB 2025-45; not wired into calculate()). Gift: taxcalc.transfer_tax/gift_tax (2001(c), $19k/$15M). Roth: taxcalc.roth_conversion (engine with/without; no basis).
- Not modeled: most credits (EITC outside its own page, CDCC), MFS, blindness deduction, state subtractions, local taxes, Form 2210 penalty, capital losses, RMDs, car loan MAGI add-backs, Schedule 1 adjustments in the SS worksheet.

## Backlog
~6 unchecked Agent items. Unblocked: paycheck pages for remaining verified states (next: Montana 1.1k — 2026 guide URL in BACKLOG; then NM, DC, DE, SD, WV, ND, RI; max 4/run). Held: SC paycheck (SCDOR 2026 formula still old 0/3/6% law; recheck), MS: DOR now links a revised 89-700 (1.13.2026) not yet read. Blocked by date or Brock: OH paycheck (~Jan), T8 re-source (2026 forms), CO (~Jan 15), affiliate links (TaxAct), dated items (02-15, 03-01). Design: affiliate button blocked. Recheck Schedule 1-A line numbers on the final 2026 form. VA std deduction drops to $3,000 after 2026. Utah: recheck Pub. 14 for 2027.
## Blocked
- Affiliate links: FreeTaxUSA declined 2026-12-09; TaxAct pending (Inbox #29 item 1; old issue #10 closed into it). Reapply FreeTaxUSA after 2027-02-15 with traffic numbers.
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-10 j: KS/HI/MS/CT paycheck pages; CT codes F/B/C/A from filing status (D/E not modeled); MS both-working exemption split evenly; HI tables top at 7.9% (stated). SC held (withholding formula predates Act 110). CA 1099 page = federal 1099 math + CA tax on federal AGI.
- 2026-12-10 i: IN/KY/OK/MN paycheck pages; OK and MN use single for head of household (guides list only single/married); KY keeps cents; IN adopted-child exemptions not modeled.
- 2026-12-10 g: Next-step box on gig/quarterly/paycheck pages (links only). Gift tax: present-interest, non-spouse gifts; Form 709 rules from 2025 i709. Roth: no basis, no IRMAA. OH paycheck waits for Ohio verification; school-district/city tax "not included".
- 2026-12-10 f: NY/NJ/MI paycheck pages: NYC/Yonkers/MI city tax not included; NJ tables dated Oct 2020 are the current ones; NJ section 125 treatment unchecked (stated); MI $5,900 split evenly per check; NY DBL 60¢/week × 52 / checks. Blog title block shrunk on phones.
- 2026-12-10 e: 2027 page compares on gross income with the standard deduction only; tips/overtime/senior shown as fixed by statute (224/225/151). EITC uses the exact formula (IRS $50-band table may differ by a few dollars) and cites IRB 2025-45. Home office: regular method = area share × home costs, capped at profit (depreciation and mortgage-interest exception not modeled, stated).
- 2026-12-10 r2: NY verified from 2026 IT-2105-I (printed schedule + recapture; pairs re-derived in tests). IN verified with county picker (default Marion; Boone at Jan 1 rate). CO held: 2026 rate only on a draft form. Every sitemap page needs title/meta/canonical/one H1 (tests/test_seo.py).
- 2026-12-10 c: Next-step box after results links Schedule 1-A / paycheck (W-4 Step 4(b)) / quarterly payments. Blog posts compute numbers live from the engine; no numbers for unverified states; invented stories, property/sales tax figures removed. Illinois post retitled as a guide (URL kept). r1: penalty through 2027-03-31 until Q2 2027 rate; state <title> carries USPS code; /about names no person.
- 2026-12-10 b: Design shortening moves assumptions below the number (meaning unchanged). PA paycheck: 401(k) stays in PA wages; health excluded assuming a no-cash section 125 plan. Dependent care: compares credit-only vs chosen FSA (+credit on rest); assumes both spouses earn more than costs. SALT: AGI = MAGI, ordinary income only.
- 2026-12-10: GET calculators update live via server fetch (no JS tax math). WI/UT paycheck: HOH uses single (state forms have only single/married); UT rounds to dollar per guide example. 1099 threshold page ships with statute + IRS quotes; 2027 indexed amount left out until published.
- 2026-12-09 h: Bootstrap CSS purged to used classes, Bootstrap JS dropped. VA paycheck rounds the yearly tax to the dollar (as the guide's example does). MO formula accepted because it reproduces the DOR's own 2026 table. SS calculator example is a single 67-year-old (tax impact visible); new law framed as "did not change SS taxation". 2026-12-09 f: Schedule 1-A guide ships from the IRS draft form, labeled draft. PA paycheck page waits for a section 125 source.
- 2026-12-09 b: Phone layout = result first, then inputs, then math. WA/AK premiums use pay minus section 125 health (stated as assumption). 2026-12-09: 401(k) cuts income-tax withholding only; health premiums treated as section 125 (no FICA).
- 2026-12-08: 2026 mileage = 72.5¢ Jan–Jun + 76¢ Jul–Dec; car loan phase-out rounds UP. 2026-12-07: One calculator list (app.CALCULATORS) drives home/directory/state/sitemap/related links. 2026-12-05: A state is verified only when every number has a quoted primary source and the engine models its rules. 2026-11-30: All tax numbers live in data/rules_2026.json / data/states.json with a primary-source URL.

## Waiting on Brock
1. Review/merge the open agent PR (agent/2026-12-10-g; live within the hour after merge).
2. TaxAct approval email from CJ (Inbox #29 item 1); optional TurboTax application.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
