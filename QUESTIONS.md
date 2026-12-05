# QUESTIONS — statestaxcalc.com
Things only Brock can do or decide. Written for someone who hasn't read anything else in this repo (see "Writing for Brock" in CLAUDE.md).
Answer under **Brock's answer:**, then commit. The next nightly run acts on it and moves the item to Closed.
Order: TO DO, open questions, Decided (FYI), Closed.

---

## TO DO

### TO DO — Sign up to earn referral fees from FreeTaxUSA and TaxAct (~30 min, then wait 2–4 days)
**Why:** The site's goal is to start earning by January 15, 2027, before tax filing season. FreeTaxUSA and TaxAct (two tax-filing websites) pay the site owner when a visitor clicks from our calculator to their site and then files there. FreeTaxUSA pays 15% of what the visitor pays, and credits us for 90 days after the click (source: freetaxusa.com/affiliate). TaxAct pays for each visitor who creates an account (exact amount shown after you're approved; source: taxact.com/alliance/affiliate-overview). Both programs run through one company called CJ (Commission Junction), so one CJ account covers both, and TurboTax too. The account must be in your name because it pays you and needs your tax form. If skipped, the calculators get filing-season traffic but earn nothing. Approval takes about 2–4 business days, so doing it this week leaves time to add the links before January.

**Steps:**
1. Go to https://www.freetaxusa.com/affiliate/
2. Click **"Become an affiliate"** (or **"Apply here"**, under "Commission junction publishers"). This opens a CJ sign-up page.
3. Enter your name, email address and language, then click **Next**.
4. Open your email. Find the email from CJ and click **"Create my CJ Publisher Account"**.
5. Fill in the Publisher Sign Up Form. When it asks for your website, enter `https://statestaxcalc.com`. For the description, paste:
   ```
   Free 2026 federal tax calculators for hourly, tipped and retired workers: no tax on overtime, no tax on tips, and the new senior deduction. Every calculator shows its math and cites IRS sources.
   ```
   For how you promote, choose **Website / content**. Do not choose paid search ads.
6. Click **Accept Terms**.
7. In your new CJ account, open **Account**, then **Administrative Settings**, and enter how you want to be paid (direct deposit or check) and fill in the **W-9** tax form (your Social Security number, or a business tax ID if you have one). CJ will not pay anything until the W-9 is filled in.
8. Now apply to TaxAct with the same account: go to https://taxact.com/alliance/affiliate-overview, find **"Join Today!"**, click **"Complete a Registration Form with Commission Junction"**, and log in with the CJ account you just made.
9. Optional, same account: go to https://turbotax.intuit.com/corp/affiliates.jsp and click **"Apply here"** for the US program. TurboTax may turn down a new site; that's fine.
10. Wait for welcome emails (CJ says up to 2 business days, then TaxAct about 2 more). When you get them, write "approved" (and which ones) under this item, or tell a Claude chat. The agent will then add the links to the calculator pages, clearly labeled, with no pressure language.

**If something looks wrong:** If CJ says the site doesn't qualify, or asks for traffic numbers you don't have, write what the screen said under this item (copy the exact message). The agent will find another route. If FreeTaxUSA's button doesn't open a CJ page, write down where it took you.

**Or:** This needs your own name, email and tax form, so Claude can't do it for you, but a Claude chat can walk you through it live: open a Claude chat and say: "Walk me through signing up for the FreeTaxUSA and TaxAct affiliate programs on CJ for statestaxcalc.com."

**Brock's answer:**

---

## Open questions
None right now.

---

## Decided (FYI)
- 2026-12-05 (third run) — **5 more states show state tax: Georgia, Mississippi, Virginia, Oklahoma and Missouri** (18 of 51 now). Each was checked against the state's own tax website or law, with the math and sources on the page. Missouri also lets people subtract part of their federal income tax; the site now does that too. Ohio, Iowa, Louisiana, Idaho and Arizona stay hidden: Ohio and Iowa use credits and rules the calculator can't do yet, and Louisiana, Idaho and Arizona haven't published final 2026 amounts. Reverse: same as below.
- 2026-12-05 (second run) — **13 states now show state tax again, each re-checked against the state's own tax website or law.** Illinois, North Carolina, Michigan and Pennsylvania show their 2026 tax, now with each state's own standard deduction and personal exemption subtracted (before, the site taxed total income with no deductions, which overstated state tax). The 9 states with no income tax on wages (Alaska, Florida, Nevada, New Hampshire, South Dakota, Tennessee, Texas, Washington, Wyoming) show $0. Each state page shows the math, the quoted sources, and what isn't counted (for example city and local income taxes). Idaho, Arizona, Colorado, Indiana, Kentucky and Massachusetts were researched but stay hidden because one 2026 number or rule couldn't be confirmed from an official source yet. Reverse: remove the "verified" date from a state in the state data file and it goes back to "not included yet".
- 2026-12-05 — **Done: state tax is now also hidden after a visitor clicks Calculate** (and on the state comparison page) for states not yet re-checked. Visitors see "(State) tax not included yet" and the take-home number says it leaves state tax out. Reverse: undo the 2026-12-05 change to the calculate step.
- 2026-12-05 — **Affiliate picks: FreeTaxUSA and TaxAct first, TurboTax as a bonus.** These three state their terms on their own websites and share one signup (CJ). H&R Block, TaxSlayer, Cash App Taxes and Jackson Hewitt only appear in third-party listings with conflicting rates, so they're skipped for now. Full notes in docs/affiliate_research.md. Reverse: pick different programs; signing up is free.
- 2026-12-04 — **State tax numbers are hidden until each state is checked.** The state-by-state tax figures were inherited from an old data file with no sources, and some were years out of date. Google already sees only checked numbers. The agent will also hide the state line when a visitor clicks Calculate, until that state's rates are re-checked against the state's own tax website. Federal tax and Social Security/Medicare still show. States reappear one batch at a time as they're verified (Idaho and the highest-traffic states first). Reverse: show the old numbers again.
- 2026-12-04 (updated 2026-12-05) — **Overtime deduction rounding.** The overtime deduction shrinks for incomes over $150k single / $300k joint. The IRS instructions confirm those limits and the $12,500 / $25,000 caps. The exact rounding is printed only on the IRS form itself (a PDF the overnight runs can't open), so the site keeps rounding the same way as the tips deduction. Worst case the estimate is off by $100 of deduction (about $24–$37 of tax), and only for high earners. The agent will retry when it can read the form.

---

## Closed
- 2026-12-03 — Overtime phase-out rounding → agent verifies (see Decided).
- 2026-12-03 — Source checks blocked overnight → fixed; overnight runs can read IRS and law sites now.
- 2026-12-03 — Senior calculator blocked → built and live 2026-12-04.
- 2026-12-04 — Unverified state tax after Calculate → decided by agent (see Decided).
- 2026-12-04 — Source fetching note → no action needed.
