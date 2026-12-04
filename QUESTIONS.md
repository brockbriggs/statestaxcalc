# QUESTIONS — statestaxcalc.com
Things only Brock can do or decide. Written for someone who hasn't read anything else in this repo (see "Writing for Brock" in CLAUDE.md).
Answer under **Brock's answer:**, then commit. The next nightly run acts on it and moves the item to Closed.
Order: TO DO, open questions, Decided (FYI), Closed.

---

## TO DO
Nothing right now. Merged changes go live on their own: a PythonAnywhere task pulls the code every hour (confirmed 2026-12-04, when the new senior calculator was live within minutes of the merge).
Coming soon: steps to sign up for tax-software affiliate programs. The site's goal is to start earning by 2027-01-15, and the agent is researching which programs fit first (see Decided).

---

## Open questions
None right now.

---

## Decided (FYI)
- 2026-12-04 — **State tax numbers are hidden until each state is checked.** The state-by-state tax figures were inherited from an old data file with no sources, and some were years out of date. Google already sees only checked numbers. The agent will also hide the state line when a visitor clicks Calculate, until that state's rates are re-checked against the state's own tax website. Federal tax and Social Security/Medicare still show. States reappear one batch at a time as they're verified (Idaho and the highest-traffic states first). Reverse: show the old numbers again.
- 2026-12-04 — **Overtime deduction rounding.** The new overtime deduction shrinks for incomes over $150k single / $300k joint. The site rounds that the same way the IRS form does for tips. The agent couldn't confirm the exact IRS wording before; it can now and will check it next run. Worst case the estimate moves by under $100, and only for high earners.
- 2026-12-04 — **Affiliate programs.** The agent will research which tax-software companies (TurboTax, H&R Block, TaxAct, FreeTaxUSA, etc.) pay referral commissions, the rates and the signup links, then write a TO DO above with exact signup steps.

---

## Closed
- 2026-12-03 — Overtime phase-out rounding → agent verifies (see Decided).
- 2026-12-03 — Source checks blocked overnight → fixed; overnight runs can read IRS and law sites now.
- 2026-12-03 — Senior calculator blocked → built and live 2026-12-04.
- 2026-12-04 — Unverified state tax after Calculate → decided by agent (see Decided).
- 2026-12-04 — Source fetching note → no action needed.
