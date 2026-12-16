# DECISIONS — log
What the agent decided on its own (with how to reverse it) and what's been closed. Questions and to-dos for Brock are GitHub issues labeled `brock`, not this file.

---

## Decided (FYI)

- 2026-12-16 (nightly) — **New York meta description now leads with the NYC and NY State rate ranges (R105).** Baseline GSC 11-17..12-14: /tax-calculator/new-york 627 impressions, 0 clicks; 11 NYC/NY queries at position <= 8.5 = 217 impressions, 0 clicks ("new york city taxes calculator" 31 impr pos 3.5, "tax calculator for nyc" 19 pos 3.5, "new york city income tax calculator" 19 pos 4.7, "calculate nyc tax" 25 pos 6.1). Old meta "2026 New York State + NYC income tax calculator. Example: ..." → "NYC tax calculator 2026: NYC tax 3.078%–3.876% plus NY State 3.9%–10.9%, with your W-2 box 17 refund. Example: ..." (ranges rendered from states.json nyc_tax.schedule and brackets). Title unchanged. Review 2027-01-15 with R104. Reverse: restore the old ex_nyc meta line in templates/state_calculator.html.
