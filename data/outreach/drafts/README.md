# Outreach drafts

Drafts only. Outreach is OFF for this repo (CLAUDE.md). Nothing has been sent, and no Gmail drafts exist.

- One file per prospect; each names its row in `data/outreach/prospects.csv` (matched by page_url). The CSV status stays "not contacted" for the first five (state-table) drafts.
- Sender address is an open question for Brock (personal Gmail or a per-site address).
- Facts about our page come from the live route `/states-that-tax-overtime-and-tips` (app.py `states_tax_overtime_tips`, data `CONFORMITY`): 51 rows (50 states + DC), separate tips and overtime columns, each verified answer quotes and links the official state source, states without one say "not yet verified" (10 tips, 11 overtime as of rules check 2026-12-11), free CSV and JSON at `/states-that-tax-overtime-and-tips.csv` and `.json`.
- The drafts state no tax figures, so no tax numbers need a source here; every per-state answer they point to carries its own state source URL on our page.
- Body under 120 words each (text after the `---` line).
- L4 (2026-12-21): ten embed drafts for resource pages that explain the tips/overtime deductions to workers (culinary-union-226, laapoa, patriot-fcu, vystar-cu, iaff, epi, firefighters-first-cu, aa-credit-union, ohio-university-hr, pinellas-county). They point to the free widgets at `/embed/` (app.py `EMBEDS`: overtime and tips calculators) and, for EPI and IAFF, the state table. Their CSV status is "draft written". Where only a contact form is published, "To:" names the form URL. No tax figures are cited. Not drafted: AHLA, Texas Hotel & Lodging, WA OFM (employer/agency-facing, weaker fit); IATSE Local 4 and NPMHU (no published contact).
