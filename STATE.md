# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-15 (nightly, chain run 1 of 2026-12-15) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-14 GSC (11-16..12-13, data/raw/gsc_statestaxcalc_2026-11-16_2026-12-13.csv): 2 clicks; IL 1,179 impr pos 10.7 ("tax calculator" 971 pos 6.0, CTR 0.2%); CA 642 pos 42.5; NY 627 pos 15.6 (NYC queries pos 3.5–6); OK 336 pos 15.8; TX 223 / FL 199 pos 45–55; overtime 87 pos 29; senior "tax deductions for seniors over 65" pos 9.6. Flat vs 12-12.
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06/07 Ahrefs US (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; SE tax calc 8.4k; 1099 calc 7.3k; schedule 1-a 6.3k/KD3; social security tax calc 2.4k/KD8.
- 2026-12-08 Ahrefs (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators 157 kw, 579K/mo at KD<=20; missouri 7.8k, virginia 7.4k, wisconsin 6.8k, utah 5.9k.
- 2026-12-10 Ahrefs US (data/raw/ahrefs_paycheck_states2_us_2026-12-10.csv): sc 2.1k+1.7k, ct 2.6k+0.7k, kansas 2.5k, hawaii 1.8k, mississippi 1.2k, montana 1.1k, new mexico 900, dc 900 paycheck calculator (KD 0–2).
- Ahrefs units: 2026-12-15 b 0; 2026-12-15 0; 2026-12-14 c 0; 2026-12-14 refill 0 (workspace 176,526/200,000 = 88% → keyword/SERP tools skipped; GSC free; resets 2026-12-29); every run since 12-11 used 0; 12-10 j 465.

## Code state (2026-12-14)
- main @ PR #60 (self-merged 2026-12-15) before this run. Agent PRs self-merge when checks pass and the diff has no major change (DECISIONS.md 2026-12-11). Hourly PA task deploys main within the hour.
- Chain run 1 2026-12-15 (agent/2026-12-15-b): design bracket ladder on /2026-tax-brackets + /2027-tax-brackets (app.bracket_ladder via _breakdown_bar.html inside #results, live; shots docs/design/shots/2026-12-15b/). 610 tests pass. Agent items all date/source-blocked: ran out of non-thin work. (Older: 2026-12-14 run added next-step boxes on 26 calculators; SC/DC rechecks held.)
- Chain run 2 2026-12-14 (same branch/PR #59): design paycheck pages live + take-home mini-bar (41 states + NYC; shots docs/design/shots/2026-12-14b/); R84 Schedule 1-A source (draft posted 09/04, still 6/16 version); R85 form_1040_2026 line map + 3 line refs fixed; R86/R87 TOPIC_LINKS (all calculators >= 4 contextual links); R88 senior std deduction table; R89 IL title/meta CTR test (review 2027-01-15); R91 CA $491 dependent credit + input; R92 CA renter's credit check; R93–R98, R100 rechecks NOT YET (docs/state_research.md); R90 (CA phase-out) blocked to 12-28; R99 SC 2027 PDFs posted but unreadable unattended. 566 tests pass.
- Chain run 3 2026-12-14 c (same branch/PR #59): design 401(k) withdrawal result-first + live ("You keep" hero; docs/design/shots/2026-12-14c/); R99 South Carolina paycheck page, 2027 tables only (WH-1603F Rev. 10/28/26; app.paycheck_2027_only; form example $29.81 + 8 table cells in tests). 571 tests pass. Ran out of non-thin Agent work: everything else is date- or source-blocked.
- Run 2026-12-15 (agent/2026-12-15): design /quarterly-estimated-tax-calculator + /s-corp-tax-calculator result-first + live (calc-layout, data-live, mini-bar, 2027 plan swaps live; shots docs/design/shots/2026-12-15/); R38 2027 mileage NOT YET; R13 RI 2027 methods released per Bloomberg Tax (6.99% band over $1M surtax) but no state PDF readable, other states NOT YET; OK 2027 OW-2 reportedly out (lead logged, not stored). 572 tests pass. Ran out of non-thin Agent work (all date/source-blocked).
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
Refill 2026-12-14: 21 Agent tasks added (R84–R104; 18 unblocked Agent items now) + 2 Design items (7 unblocked incl. re-audit). Design audit skipped (trigger not fired: newest audit 12-12 g, 2 days old; 7 unchecked items). Backlog depth: 18 (ran out of justified work): the 12-06..12-13 refills already turned every uncovered KD<=20 keyword into a page; left = source rechecks (Schedule 1-A, Form 1040 drafts, 1040-ES 2027, held states, SC/DC paycheck), internal links, senior/CA/IL depth. New keyword work waits for the 12-29 Ahrefs reset (R101, R102).
## Blocked
- Affiliate links: FreeTaxUSA declined 2026-12-09; TaxAct pending (Inbox #29 item 1). Reapply FreeTaxUSA after 2027-02-15 with traffic numbers.
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-11 e: paycheck pages gate on sourced withholding (R14); MD uses guide table-rate round-up for local rates, AA/Frederick not modeled; OH uses Aug 2026 tables; CA 2027 tables verified cell-by-cell via fetch tool.
- 2026-12-11: Tracker lists a state only with an official source (revenue dept, legislature, fiscal office); AGI starting point alone is not proof. MT rests on the Legislative Fiscal Division estimate. Embeds noindex/out of sitemap. ND follows table math over its one printed example ($13 vs $14). Self-merge rule logged.

## Chain
chain_date: 2026-12-15
chain_count: 1
last_refill_fired: 2026-12-15T09:35Z
decision: REFILL — 1 item done (Design bracket ladder); 2 unblocked Design items left (example sentence under H1; CTC/gambling/W-2 vs 1099 live; re-audit waits on them) < 3, last refill 2026-12-14T11:40Z (> 20 h). Agent items all blocked: R38/R13 recheck 12-18, R90 12-28, R54/R101/R102 after 12-29 Ahrefs reset, rest wait on 2026 state forms.

## Waiting on Brock
0. Merge PR #59 if the robot's self-merge is refused again (Inbox #29 item 4).
1. TaxAct approval email from CJ (Inbox #29 item 1); optional TurboTax application.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
