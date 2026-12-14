# SEARCH LOG — what this repo has already researched
Read this BEFORE any Ahrefs, GSC, SERP or WebSearch research. Append to it in the same commit as any new pull.

## Rules
1. Before pulling a seed, grep this file and data/raw/ for it. If the seed (or a close variant) is in the Ledger, do not pull it again within 60 days unless the entry says "not done" for that angle. Read the saved file instead.
2. Every pull gets a Ledger row the moment it is saved: date | source (Ahrefs UI / Ahrefs API / GSC / SERP / WebSearch) | seed or query | filters | result file | verdict (used, thin, noise).
3. Pulls that returned nothing or noise are logged too ("no results at vol>=100, KD<=10"). Dead ends are the most expensive thing to repeat.
4. Content tasks done (pages built, sources read) live in BACKLOG.md and DECISIONS.md; this file is for demand and SERP research only. Agents find this file through the header line in BACKLOG.md.
5. A refill starts by reading this file, listing the angles NOT yet covered, and sourcing from those first.

## Ledger
Rows 2026-12-11 and earlier were backfilled from data/raw file headers on 2026-12-11; the file column is the source of truth, the verdict may be incomplete.

| date | source | seed / query | file | notes |
|---|---|---|---|---|
| 2026-11-12 | GSC | see file | data/raw/gsc_statestaxcalc_2026-11-12_2026-12-10.csv | Google Search Console via Ahrefs API (gsc-pages, gsc-keywords), project 10840874, 2026-11-12..2026-12-10, web, all countries. Pulled 2026-12 |
| 2026-12-06 | Ahrefs | see file | data/raw/ahrefs_keywords_us_2026-12-06.csv | Ahrefs Keywords Explorer, country=US, pulled 2026-12-06 (weekly refill). Rows used for backlog planning (subset of 276 rows returned; calls: |
| 2026-12-07 | Ahrefs | see file | data/raw/ahrefs_keywords_us_2026-12-07.csv | Ahrefs Keywords Explorer, country=US, pulled 2026-12-07 (weekly refill). Two keywords-explorer-overview calls on exact keyword lists (49 + 2 |
| 2026-12-08 | Ahrefs | see file | data/raw/ahrefs_paycheck_us_2026-12-08.csv | Ahrefs Keywords Explorer UI (Chrome, no API units), country=US, pulled 2026-12-08 in an interactive session. Matching terms for "paycheck ca |
| 2026-12-10 | Ahrefs | see file | data/raw/ahrefs_paycheck_states2_us_2026-12-10.csv | Ahrefs API keywords-explorer-overview, country=us, pulled 2026-12-10 (nightly run j), 465 units. Exact state paycheck keywords for verified  |
| 2026-12-10 | Ahrefs UI | see file | data/raw/ahrefs_ui_tax_gaps_2026-12-10.md | Tax calculator keyword check (2026-12-10) |
| 2026-12-11 | Ahrefs UI (Chrome) | paycheck calculator; overtime calculator | data/raw/ahrefs_ui_chrome_2026-12-11.md | KD<=20, vol>=500. paycheck calculator (191 kws): adp 130K (ADP), TX 52K, CA 35K, FL 30K, OH 19K, IL 18K, hourly 16K, NC 15K, NYC 14K, PA 13K, NJ 12K, IN 11K, MI 10K, MD 10K, GA 10K, CO 9.9K, OR 8.7K, AZ 8.1K, MO 7.8K, VA 7.4K, WA 7.4K. overtime calculator (9 kws): 17K, no tax on overtime 13K, pay 1.8K, weighted 1.3K (new), deduction 800, California 600. |
| 2026-12-11 | WebSearch | "IRS news release December 2026 guidance no tax on tips overtime"; "IRS announces 2027 filing season December 2026" | (none saved; read IR-2026-149, Tax Tip 2026-87, IR-2026-140) | Only new rule: AOTC/LLC SSN requirement from TY2026 → R54. No filing-season start date or W-2 tip/overtime box codes announced yet. Ahrefs keyword tools skipped (workspace 88%, resets 2026-12-29). |
| 2026-12-11 | (none) | refill #3: no new pulls. GSC already pulled today (11-12..12-10); Ahrefs API at 88% (no keyword calls per Brock); sourced R55 (weighted overtime 1.3K) and R56 (hourly paycheck 16K) from data/raw/ahrefs_ui_chrome_2026-12-11.md | — | Uncovered from that file: none left besides these two; ADP 130K is a brand query (skip); OH/MD/CO/OR/AZ paycheck held for 2026 state forms. |
| 2026-12-11 | Ahrefs web UI (Chrome, 0 units) | Backlinks, exact URL: itep.org tips page; kiplinger.com/taxes/will-your-state-end-tax-on-tips; news.ballotpedia.org nineteen-states tips post | research/link-prospecting-002.md (SEO Master project) | None have backlinks (Kiplinger and Ballotpedia re-read with 22 s wait). Dead end for link-intersect. |
| 2026-12-12 | WebSearch | NYS-50-T-NYS 2027 / nys50_t_nys 1/27; NYS-50-T-NYC 1/27 | (none saved; rules_2027.json new-york) | used: 1/27 NYS HTML edition; NYC 1/27 not readable (PDF still 1/26) |
| 2026-12-12 | WebSearch | site:tax.ri.gov 2027 withholding tax booklet; RI TDI 2027 | (none) | dead end: booklet PDF never in results; ADV 2026-24 read |
| 2026-12-12 | WebSearch | site:mass.gov circular m 2026 / 2027; MA 401(k) withholding | (none; rules_2026.json massachusetts) | used: Circular M Rev. 12/25, LR 83-37; no 2027 Circular M |
| 2026-12-12 | WebSearch | site:oregon.gov withholding tax formulas 2026 / 150-206-436 | (none) | formula found, held (2025 leftovers in examples) |
| 2026-12-12 | WebSearch | site:irs.gov 2027 standard mileage rate | (none) | not out; 2026 midyear 76¢ already stored |

| 2026-12-12 c | WebSearch | NYS-50-T-NYC (1/27) ... effective January 1, 2027 (tax.ny.gov) | (none saved; rules_2027.json new-york.nyc) | used: 1/27 NYC HTML edition found and stored |
| 2026-12-12 c | WebSearch | Rhode Island 2027 withholding tax booklet percentage method tables; "2027 RHODE ISLAND EMPLOYER'S INCOME TAX WITHHOLDING TABLES" | (none) | dead end: only 2026 booklet + ADV 2026-24 |
| 2026-12-12 g | GSC (Ahrefs API, free) | gsc-pages + gsc-keywords, project 10840874, 2026-11-14..2026-12-11 | data/raw/gsc_statestaxcalc_2026-11-14_2026-12-11.csv | used: same picture as 12-11 pull (2 clicks); new angle = NY "state tax refund calculator" pos 5.4 → R61; CA question queries pos 12–18 → R70 |
| 2026-12-12 g | Ahrefs API | subscription-info-limits-and-usage | (none) | 176,526 / 200,000 (88%), resets 2026-12-29 → keyword + serp tools skipped (design research stage 2 skipped too) |
| 2026-12-12 g | WebSearch + fetch | "IRS news release December 2026"; irs.gov news-releases-for-current-month (read) | (none saved) | used: IR-2026-147 scholarship credit → R64, IR-2026-148 Saver's Match → R62, IR-2026-151 digital assets → R79. vitallaw round-up 4xx (dead end) |
| 2026-12-12 g | WebSearch | "IRS 2027 filing season start date announced tips overtime W-2 reporting" | (none) | dead end: only blogs; no IRS start date yet (R77 rechecks) |
| 2026-12-12 g | WebSearch | site:irs.gov Saver's Match 2027; site:irs.gov federal scholarship tax credit 25F; site:irs.gov 2027 401(k) limit IR-2026-136 | (none) | used: source URLs for R62, R64, R65 |
| 2026-12-12 g | (reuse) | data/raw/ahrefs_keywords_us_2026-12-06.csv, -12-07.csv | — | uncovered rows turned into tasks: effective/marginal rate (R63), contribution limits (R65), paycheck with overtime (R66), estate exemption (R67), early withdrawal penalty (R68), kiddie (R80), RMD (R81), severance (R78). Left out: federal income tax calculator 19k/KD69, tax withholding calculator 11k/KD60 (KD too high; W-4 page covers), rental/unemployment/gig-app tails (< 100, thin) |
| 2026-12-13 | WebSearch + fetch | site:irs.gov Rev. Proc. 2026-35 child tax credit 2027 → rp-26-35.pdf sec. 3.05 | (none saved) | used: 2027 CTC $2,300 / refundable $1,800 → R59 (rules_2027.json child_tax_credit) |
| 2026-12-13 | WebSearch | site:irs.gov 2027 standard mileage rate | (none) | dead end: only 2026 pages; no 2027 rate yet (R38 recheck 12-15) |
| 2026-12-13 | WebSearch + fetch (subagent) | site:irs.gov Notice 2025-67 saver's credit; 26 U.S.C. 6433; irs.gov savers-match; IR-2026-148; Notice 2026-66 | (none saved) | used: R62 (rules_2026 savers_credit, rules_2027 savers_match) |
| 2026-12-13 | WebSearch + fetch (subagent) | site:irs.gov IR-2025-111; IR-2026-136; Notice 2025-67/2026-66; Rev. Proc. 2025-19 / 2026-24 HSA; Pub. 969 | (none saved) | used: R65 (contribution_limits in both rules files) |
| 2026-12-13 | WebSearch + fetch (subagent) | site:irs.gov refunds 21 days; 26 U.S.C. 6402(m); site:irs.gov 2027 filing season | (none saved) | used: R77 (rules_2026 refund_timing); 2027 season start not announced |
| 2026-12-13 | WebSearch + fetch (subagent) | site:irs.gov federal scholarship tax credit; 26 U.S.C. 25F; IR-2026-147; FSTC participating states (irs.gov/node/165761) | (none saved) | for R64: $1,700 cap each, state-credit reduction, nonrefundable + 5-yr carryforward, no 170 deduction, 32 states as of 2026-12-08 |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:marylandcomptroller.gov 2026 standard deduction / Form 502 instructions; site:oregon.gov 2026 OR-40, 150-206-436 2027 | (none; docs/state_research.md) | dead end: MD return deduction and OR-40 2026 not published |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:maine.gov 2026 standard deduction phaseout HOH; site:tax.vermont.gov 2026 rate schedules; site:revenue.nebraska.gov 2026 tax calculation schedule | (none; docs/state_research.md) | ME worksheet + NE final PDFs not fetchable; VT not published |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:ldr.la.gov 2026 standard deduction; site:dfa.arkansas.gov 2026 low income tax tables / AR1000F; site:revenue.alabama.gov 2026 Form 40 booklet, Act 2026-604 | (none; docs/state_research.md) | dead end: no final 2026 return docs |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:tax.idaho.gov 2026 zero bracket; azdor.gov 2026 standard deduction; site:tax.utah.gov 2026 taxpayer tax credit base | (none; docs/state_research.md) | dead end: none published |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:mass.gov 2026 Form 1 exemptions; site:tax.ohio.gov 2026 IT 1040 booklet | (none; docs/state_research.md) | dead end: MA/OH still draft; OH 1040ES conflicts with draft booklet |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:irs.gov IR-2026-151 digital asset; Form 1099-DA instructions basis; irs.gov digital assets FAQ | (none; rules_2026.json digital_assets) | used: R79 |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:irs.gov Rev. Proc. 2025-32 kiddie tax; Form 8615 instructions 2026 (draft); 26 USC 1(g) | (none; rules_2026.json kiddie_tax) | used: R80 |
| 2026-12-13 b | WebSearch + fetch (subagent) | 26 CFR 1.401(a)(9)-9 Uniform Lifetime Table; 26 USC 401(a)(9)(C)(v); site:irs.gov RMD FAQs; 26 USC 4974 | (none; rules_2026.json rmd) | used: R81 |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:irs.gov Publication 15 2027 supplemental 22%; Pub 15 severance supplemental; site:ssa.gov 2027 contribution and benefit base | (none; rules_2027.json supplemental_wages) | used: R78 (Pub. 15-T 2027 final; Pub. 15 2027 draft only) |
| 2026-12-13 b | WebSearch + fetch (subagent) | site:revenue.iowa.gov 2026 rate 3.8%; site:legis.iowa.gov 422.5 / 422.12; IDR OBBBA conformity | (none; states.json iowa) | used: R75 (Iowa verified) |
| 2026-12-14 refill | Ahrefs API | subscription-info-limits-and-usage | (none) | 176,526 / 200,000 (88%), resets 2026-12-29 → keyword + SERP tools skipped (design research skipped too) |
| 2026-12-14 refill | GSC (Ahrefs API, free) | gsc-pages + gsc-keywords, project 10840874, 2026-11-16..2026-12-13 | data/raw/gsc_statestaxcalc_2026-11-16_2026-12-13.csv | used: same picture (2 clicks); IL "tax calculator" 971 impr pos 6.0 → R89; senior "tax deductions for seniors over 65" pos 9.6 → R88; CA 642 impr pos 42 → R90–R92 |
| 2026-12-14 refill | (reuse) | data/raw/ahrefs_keywords_us_2026-12-06.csv, -12-07.csv, ahrefs_paycheck_*.csv | — | every KD<=20 row >= 100 volume already covered by a page or task; volumes cited in R86–R100 |
| 2026-12-14 refill | WebSearch + fetch (subagent) | "IRS news release December 2026"; irs.gov news-releases-for-current-month (read) | (none saved) | dead end: no new individual guidance after IR-2026-151 (Dec 11); vitallaw round-up fetch refused |
| 2026-12-14 refill | WebSearch | site:irs.gov 2027 standard mileage rate | (none) | dead end: still only 2026 pages (R38) |
| 2026-12-14 refill | WebSearch + fetch (subagent) | site:irs.gov 2026 Schedule 1-A instructions final; site:irs.gov Form 1040-ES 2027; irs.gov/draft-tax-forms?find=1040 (page 1) | (none saved) | used: draft 2026 Form 1040 posted 12/01/2026, instructions 11/24/2026 → R84/R85; f1040es.pdf cached copy = 2026, irs-prior has f1040es--2026.pdf → R103; draft list pages 2–3 not read (fetch needed approval) |
| 2026-12-14 refill | WebSearch | IRS guidance no tax on tips overtime 2026 W-2 filing season 2027 | (none) | dead end: only blogs |
