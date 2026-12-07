# State pages: keep, merge or noindex? (backlog P3, decided 2026-12-06)

## Situation (2026-12-06)
- 51 state pages at /tax-calculator/<state>, all in the sitemap.
- 35 now show sourced 2026 state tax math unique to the state (brackets, deduction, exemption/credit, quoted sources, "not included" list). These are not thin.
- 16 are held (ID, AZ, LA, CO, IA, OH, IN, MA, NY, MD, AL, AR, ME, NE, OR, VT). They show a sourced federal + FICA example and say state tax is "not included yet". Those are thin for a "<state> income tax calculator" search.
- 2026-11-30 GSC: ~22 URLs had impressions over 6 months; most state pages earn few impressions so far.

## Decision
1. **No merges and no redirects.** Each state is its own search ("ohio income tax calculator"); merging would throw away 51 matching URLs. Nothing is removed, so no redirect plan is needed.
2. **Keep the 16 held pages indexed until 2027-02-15.** Most are only waiting on 2026 forms that states publish late Dec–Jan (ME, NE, VT, OR, AR, AL, LA, AZ, ID, MD); the rest need engine work (OH, IA, CO, IN, MA, NY). Noindexing now and re-indexing in January would cost weeks of recrawl in the filing-season window (Jan–Apr) that the goal depends on.
3. **2027-02-15 rule:** any state page still not verified gets `<meta name="robots" content="noindex,follow">` and leaves the sitemap until verified. The page stays live (visitors and links still work). Reverse: remove the meta tag and put the URL back in the sitemap.
4. **Engine work order for the 6 states blocked on modeling** (by population, i.e. likely search demand): NY (recapture §601(d-5)), OH (bracket base amount + MAGI-tiered exemptions + credits), MA (MA gross income start; surtax), IN (county tax needs a county picker — or list county tax as not included, as PA does for local EIT), CO (federal taxable income start + overtime add-back), IA (taxable income start + credits).
5. **Unsourced numbers on held pages:** home-page cards show `top_rate` for six large states; New York (unverified) shows "10.9%". Show the rate badge only for verified states (follow-up backlog item).

## Check
`python -m pytest -q tests` covers that unverified states never return a state number (/calculate) and never render one on the state page.
