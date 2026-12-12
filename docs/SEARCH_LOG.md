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
