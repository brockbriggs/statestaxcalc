# QUESTIONS — statestaxcalc.com
Things only Brock can do or decide. Written for someone who hasn't read anything else in this repo (see "Writing for Brock" in CLAUDE.md).
Answer under **Brock's answer:**, then commit. The next nightly run acts on it and moves the item to Closed.
Order: TO DO, open questions, Decided (FYI), Closed.

---

## TO DO

### TO DO — Wait for FreeTaxUSA and TaxAct approval emails (nothing to do now)
**Why:** Your CJ account is set up and active, and both applications were submitted on 2026-12-05. They're now waiting for each company to approve the site, usually 2–4 business days. Once approved, the agent adds clearly labeled links to the calculator result pages.
**Steps:**
1. When an approval email arrives from CJ, write "approved FreeTaxUSA" and/or "approved TaxAct" under Brock's answer.

**If something looks wrong:** If an email says "declined", paste its reason under Brock's answer.
**Or:** Open a Claude chat and say: "Check my CJ account for FreeTaxUSA and TaxAct approval status."
**Brock's answer:**

---

## Open questions
None right now.

---

## Decided (FYI)
- 2026-12-05 (fifth run) — **4 more places show state tax: Kansas, West Virginia, New Mexico and Washington DC** (26 of 51 now), each checked against the state's own tax website or law. West Virginia cut its rates for 2026 by a law passed this spring, and the site uses the new rates. DC set its own 2026 standard deduction ($15,000 single, $30,000 joint) instead of copying the federal one. DC also lets people subtract tips and overtime, which the site doesn't do for DC yet; that's listed on the page. Reverse: remove the "verified" date from a state in the state data file and it goes back to "not included yet".
- 2026-12-05 (fourth run) — **4 more states show state tax: California, Minnesota, New Jersey and South Carolina** (22 of 51 now). Each number was checked against the state's own tax website or law, and each page shows the math and sources. California now takes its $158 personal credit ($316 for couples) off the tax, and Minnesota shrinks its standard deduction at high incomes, as the real forms do. South Carolina passed a new law for 2026 (lower rates, a new deduction that shrinks as income rises); the site uses the new law, not the older tables South Carolina still has posted for paycheck withholding. New York, Maryland, Utah and Wisconsin were researched but stay hidden: each still has one 2026 number the state hasn't published (they usually come out in December or January). Reverse: remove the "verified" date from a state in the state data file and it goes back to "not included yet".
- 2026-12-05 (third run) — **5 more states show state tax: Georgia, Mississippi, Virginia, Oklahoma and Missouri** (18 of 51 now). Each was checked against the state's own tax website or law, with the math and sources on the page. Missouri also lets people subtract part of their federal income tax; the site now does that too. Ohio, Iowa, Louisiana, Idaho and Arizona stay hidden: Ohio and Iowa use credits and rules the calculator can't do yet, and Louisiana, Idaho and Arizona haven't published final 2026 amounts. Reverse: same as below.
- 2026-12-05 (second run) — **13 states now show state tax again, each re-checked against the state's own tax website or law.** Illinois, North Carolina, Michigan and Pennsylvania show their 2026 tax, now with each state's own standard deduction and personal exemption subtracted (before, the site taxed total income with no deductions, which overstated state tax). The 9 states with no income tax on wages (Alaska, Florida, Nevada, New Hampshire, South Dakota, Tennessee, Texas, Washington, Wyoming) show $0. Each state page shows the math, the quoted sources, and what isn't counted (for example city and local income taxes). Idaho, Arizona, Colorado, Indiana, Kentucky and Massachusetts were researched but stay hidden because one 2026 number or rule couldn't be confirmed from an official source yet. Reverse: remove the "verified" date from a state in the state data file and it goes back to "not included yet".
- 2026-12-05 — **Done: state tax is now also hidden after a visitor clicks Calculate** (and on the state comparison page) for states not yet re-checked. Visitors see "(State) tax not included yet" and the take-home number says it leaves state tax out. Reverse: undo the 2026-12-05 change to the calculate step.
- 2026-12-05 — **Affiliate picks: FreeTaxUSA and TaxAct first, TurboTax as a bonus.** These three state their terms on their own websites and share one signup (CJ). H&R Block, TaxSlayer, Cash App Taxes and Jackson Hewitt only appear in third-party listings with conflicting rates, so they're skipped for now. Full notes in docs/affiliate_research.md. Reverse: pick different programs; signing up is free.
- 2026-12-04 — **State tax numbers are hidden until each state is checked.** The state-by-state tax figures were inherited from an old data file with no sources, and some were years out of date. Google already sees only checked numbers. The agent will also hide the state line when a visitor clicks Calculate, until that state's rates are re-checked against the state's own tax website. Federal tax and Social Security/Medicare still show. States reappear one batch at a time as they're verified (Idaho and the highest-traffic states first). Reverse: show the old numbers again.
- 2026-12-04 (updated 2026-12-05) — **Overtime deduction rounding.** The overtime deduction shrinks for incomes over $150k single / $300k joint. The IRS instructions confirm those limits and the $12,500 / $25,000 caps. The exact rounding is printed only on the IRS form itself (a PDF the overnight runs can't open), so the site keeps rounding the same way as the tips deduction. Worst case the estimate is off by $100 of deduction (about $24–$37 of tax), and only for high earners. The agent will retry when it can read the form.

---

## Closed
- 2026-12-05 — CJ signup + FreeTaxUSA and TaxAct applications → done (Brock + Claude in browser). Both pending approval. TurboTax not applied for (optional).
- 2026-12-03 — Overtime phase-out rounding → agent verifies (see Decided).
- 2026-12-03 — Source checks blocked overnight → fixed; overnight runs can read IRS and law sites now.
- 2026-12-03 — Senior calculator blocked → built and live 2026-12-04.
- 2026-12-04 — Unverified state tax after Calculate → decided by agent (see Decided).
- 2026-12-04 — Source fetching note → no action needed.
