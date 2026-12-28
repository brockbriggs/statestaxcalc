# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-28 (agent/2026-12-28-b, weekly refill) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Money (monetization mandate, Brock 2026-12-18)
- 2026-12-28 refill: Shortest path to first dollar = a tax-software paid link (FlexOffers → H&R Block/TaxSlayer, or TaxAct via CJ) in the built, hidden slot on the state tax + paycheck pages (24,439 of 29,598 impressions, 33 of 42 clicks, GSC 11-30..12-27), widened to brackets/refund/W-4/CTC pages by M9. Blocking it: accounts only Brock can open (Inbox #29 items 15, 16, 12) and TaxAct still pending; nothing agent-side blocks it.
- Shortest path to first dollar (target: ads or affiliate live by 2027-01-15): a tax-software paid link (FlexOffers → H&R Block / TaxSlayer) in the built, hidden slot on the state tax + paycheck pages, where 14,586 of 19,225 impressions and 23 of 33 clicks are (TX + FL, GSC 11-26..12-23); AdSense as the second path; a mileage/gig app (M8: Everlance/Found via Impact, MileIQ via FlexOffers) for the gig pages.
- 2026-12-24: email box LIVE (Buttondown `statestaxcalc`, Brock #29 item 13). Keeper + FlyFin signups dead (Brock #29 item 11, 12-23) → M4 blocked, recheck 2027-02-15.
- 2026-12-25: M8 round 4 — Found (Impact) accepts publishers, no traffic minimum stated, payout not stated on its page → Inbox #29 item 16 (Impact signup); Everlance unconfirmed (no first-party page); MileIQ still on FlexOffers ($6–$240/lead). Email box added to /2026-tax-brackets, /w4-calculator, /tax-refund-calculator (C3). 6 link prospects + drafts (L1, outreach OFF, nothing sent).
- Blocking it: accounts only Brock can open — Inbox #29 item 16 (Impact → Found), item 15 (FlexOffers signup, numbers refreshed 2026-12-24 b) and item 12 (AdSense yes/no); TaxAct (CJ) still pending; TurboTax, FreeTaxUSA declined; Keeper/FlyFin dead (recheck 2027-02-15). Paid-link slot, /privacy and email box are built; the email box is live.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-28 GSC (11-30..12-27, data/raw/gsc_statestaxcalc_pages_2026-11-30_2026-12-27.csv + _keywords_): 72 pages, 29,598 impressions, 42 clicks. FL 14,516 / 21 / pos 7.5; TX 9,923 / 12 / pos 7.4; /tax-refund-calculator 842 pos 68; CA 810 pos 49; /2026-tax-brackets 678 / 5 / pos 14; IL 321 pos 23 (weekly 14→51); NY 309 pos 44; OK 298 pos 15; overtime 204 pos 39 (weekly 24→58). "tax calculator" 18,095 impr pos 6.2, 33 clicks.
- 2026-12-24 GSC (11-26..12-23, data/raw/gsc_statestaxcalc_2026-11-26_2026-12-23.csv): 72 pages, 19,225 impressions, 33 clicks. TX 7,829 / 11 / pos 7.4; FL 6,757 / 12 / pos 8.6; IL 973 / 1; CA 728 pos 46; /2026-tax-brackets 577 / 5; /tax-refund-calculator 455 pos 65; OK 320 pos 14; /w4-calculator 148 / 3. "tax calculator" 10,441 impr pos 6.2, 24 clicks. DR 0.
- Ahrefs US 12-06..12-10 (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; 157 state paycheck kw 579K/mo at KD<=20.
- Ahrefs units: 2026-12-28 refill b 0 (183,599/200,000 = 92%, keyword tools skipped; GSC only). 2026-12-24 refill b 0 (178,732/200,000 = 89%, API keyword tools skipped; 12-24 interactive UI sweep 0 units, data/raw/ahrefs_ui_gap_sweep_2026-12-24.md); every run since 12-11 used 0; resets 2026-12-29.

## Code state (2026-12-20)
- Run 2026-12-28 (agent/2026-12-28, Monday): no Brock answers. Housekeeping: BACKLOG.md 54 KB but 0 checked items, nothing to move. No item work: 1 Agent item without a `blocked` note (N4) < 2 and not Tuesday. R90 and R38 recheck dates (12-28) arrived today; left for the Monday refill to unblock.
- Refill 2026-12-28 b (agent/2026-12-28-b): plan only, no code. Inbox #29 traffic numbers refreshed (29,598 impr / 42 clicks).
- Run 2026-12-25 b (agent/2026-12-25-b, chain run 1): no Brock answers. Housekeeping (6 checked → docs/BACKLOG_DONE.md). 5 items: C4 (/tax-refund-calculator title/H1/meta "2027 (2026 Tax Year)", W-4 link; title trimmed to 65 chars), R106b (/substantial-presence-test-calculator, taxcalc.substantial_presence exact fractions, 7701(b)/Reg. 301.7701(b)-1/Pub. 519 2025), R54b (/education-tax-credit-calculator, taxcalc.education_credit + shared cap_to_tax; 25A phase-outs $80k–$90k/$160k–$180k not indexed; SSN rule 25A(g) per P.L. 119-21), N1 (dependent care FSA 2027 $7,500/$3,750 in rules_2027.json, 26 U.S.C. 129), N3 (gift title 2026–2027, 2027 basic exclusion $15,480,000 Rev. Proc. 2026-35 sec. 3.44). 685 tests pass.
- main @ PR #88 (2026-12-25). Agent PRs self-merge when checks pass and the diff has no major change (DECISIONS.md 2026-12-11). Hourly PA task deploys main within the hour.
- 43 standalone calculators/guides (incl. substantial presence test, education credits, W-4, refund, bonus, AMT, Saver's Match, scholarship credit, contribution limits, kiddie tax, RMD) (+ /2026-tax-brackets) + tracker + /about + /mileage-deduction-calculator + paycheck hub + 41 state paycheck pages (now incl. MA, OH, MD, AZ, IA, AL; gate = sourced withholding, R14) + NYC paycheck page (all verified income-tax states except DC; SC is 2027-only) + /1099-tax-calculator/california; 38 of 51 state tax pages verified (Iowa added 2026-12-13).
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
2026-12-28 refill b: +8 items (M9, C5, C6, C7, T8c, M10, L3; Y1 dated 2027-01-01); R90 + R13 recheck due (unblocked); R38 recheck 2027-01-04. Unblocked: Agent 10, Design 8. Backlog depth: 10 (ran out of justified work). Design audit skipped (newest 2026-12-24 b, 13/16; 8 open items).

## Decisions (newest first, keep)
- 2026-12-11 e: paycheck pages gate on sourced withholding (R14); MD uses guide table-rate round-up for local rates, AA/Frederick not modeled; OH uses Aug 2026 tables; CA 2027 tables verified cell-by-cell via fetch tool.
- 2026-12-11: Tracker lists a state only with an official source (revenue dept, legislature, fiscal office); AGI starting point alone is not proof. MT rests on the Legislative Fiscal Division estimate. Embeds noindex/out of sitemap. ND follows table math over its one printed example ($13 vs $14). Self-merge rule logged.

## Chain
chain_date: 2026-12-28
chain_count: 0
last_refill_fired: 2026-12-28T11:15Z
decision: CHAIN — 10 unblocked Agent items after refill 2026-12-28 b (>= 3).

## Waiting on Brock
1. Inbox #29: 12 AdSense decide, 15 FlexOffers signup, 16 Impact signup → Found; 1 TaxAct approval (CJ).

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
