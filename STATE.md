# tax-calcs (statestaxcalc.com) — STATE
Updated: 2026-12-09 (nightly g) | Status: validating — ship by 2027-01-05
Overwritten by every agent run. Max 60 lines. Numbers carry dates.

## Thesis
New federal deductions (overtime, tips, seniors, car loan interest), gig/1099 taxes and state paycheck calculators create searches with weak competition. Filing season Jan–Apr 2027 is the window.

## Goal metric
5,000 organic clicks Jan–Apr 2027. New calculators merged + deployed by 2027-01-05. Affiliate or ads live by 2027-01-15.

## Current numbers (dated)
- 2026-12-08 GSC via Ahrefs (project 10840874), 2026-11-08..12-07: /tax-calculator/illinois 1,170 impr, 2 clicks, pos 10.2; oklahoma 331 impr, 1 click; new-york 577 impr pos 12.9; california 744 pos 36.6. New calculator pages not yet showing impressions.
- 2026-11-30 GSC (6 mo): 10.4k impressions, 6 clicks. DR 0.
- 2026-12-06/07 Ahrefs US (data/raw/): capital gains calc 15k/KD5; no tax on overtime calc 13k/KD2; overtime calculator 17k/KD2; SE tax calc 8.4k; 1099 calc 7.3k; schedule 1-a 6.3k/KD3; 401k withdrawal 6k.
- 2026-12-08 Ahrefs (data/raw/ahrefs_paycheck_us_2026-12-08.csv): state paycheck calculators 157 kw, 579K/mo at KD<=20; texas 33k/KD0, florida 19k/KD0, nevada 6.0k, tennessee 5.8k, NH 1.3k, wyoming 0.8k.
- Ahrefs units: 2026-12-09 nightly 0, b 0, c 0, d 0, e 0, f 0, g 0. Workspace 156,133/200,000 used before 12-07 refill (resets 2026-12-29).

## Code state (2026-12-09 g)
- main @ PR #26 merged 2026-12-09 21:19 UTC. Hourly PA task deploys main within the hour of a merge. Brock merges by hand.
- Open agent PR #27: agent/2026-12-09-f — 6 tasks (cap reached): state-page tax table (design), Schedule 1-A guide, NC paycheck page, Trump account calculator (run f); design re-audit 11/16 + 5 new design tasks, Georgia paycheck page (run g). 221 tests pass.
- 19 standalone calculators/guides + paycheck hub + 12 state paycheck pages (TX FL NV TN NH WY WA AK + CA IL NC GA); 35 of 51 state tax pages verified.
- Paycheck engine: taxcalc.paycheck / withholding_per_period (W-4 2020+); state_items= adds employee premiums from rules_2026.json state_payroll (WA PFML 1.13% × 71.43% to $184,500; WA Cares 0.58% no cap; AK UI 0.50% to $54,200). State income tax withholding: taxcalc.state_withholding (rules_2026.json state_withholding): CA EDD 2026 Method B, IL IL-700-T formula, NC NC-30 percentage method (4.09%, rounded to the dollar), GA 2026 Employer's Tax Guide Table E (4.99%, dependents, both_working flag); CA SDI 1.3% no cap in state_payroll.
- Child tax credit: taxcalc.child_tax_credit (Schedule 8812 order); not wired into other pages; 3+ children SS method not modeled.
- State page table: app.tax_table (marginal = engine rerun at +$100) + templates/_tax_table.html; /calculate returns 'table'. Schedule 1-A: taxcalc.schedule_1a (lines 3–44). Trump account: taxcalc.trump_account.
- Layout: static/css/style.css .calc-layout (phone: result → inputs → math), templates/_minibar.html + static/js/minibar.js. Home: app.new_law_cards (caps from rules) + /tax-calculator/?state= redirect.
- Sources added 12-09 f: IRS draft 2026 Schedule 1-A (irs-dft/f1040s1a--dft.pdf, created 6/16/26); NC-30 2026; Form 4547 instructions (12/2025), Notice 2025-68, IRS Trump accounts webinar script; PA REV-415 + L&I UC employee withholding (0.07%, no cap) researched, not yet used.
- Sources added 12-09 e: EDD 26methb.pdf (CA Method B tables), EDD rates page + DE 44 (SDI 1.3%), IL-700-T 2026 + IL Comptroller bulletin 1-26; Federal Register 2026-07519 (gambling 90% rule, proposed regs), IRS W-2G instructions 01/2026 (24%, $2,000).
- Held states (16, docs/state_research.md): waiting on 2026 forms — ID, AZ, LA, MD, ME, NE, VT, OR, AR, AL; need engine work — NY, OH, MA, IN, CO, IA.
- Not modeled: most credits (EITC, CDCC), MFS, blindness deduction, state subtractions, local taxes, QBI limits beyond wage limit, Form 2210 penalty, capital losses, Roth/after-tax withdrawals, RMDs, car loan MAGI add-backs.

## Backlog
25 unchecked Agent items. Next: paycheck pages PA (needs a PA source on section 125 health premiums), GA, MI, NJ (needs SDI/FLI sources), OH (school-district decision); Social Security tax calculator; 1099 threshold guide. Michigan held: 2026 Form 446 guide not readable unattended. Design next: cut page weight < 300 KB (re-audit 2026-12-09 g: 11/16, docs/DESIGN.md). Recheck Schedule 1-A line numbers when the final 2026 form is posted.

## Blocked
- Affiliate links: FreeTaxUSA declined 2026-12-09 (no reason given); TaxAct pending (issue #10). Reapply FreeTaxUSA after 2027-02-15 with traffic numbers.
- Noindex of still-unverified state pages: not before 2027-02-15.

## Decisions (newest first, keep)
- 2026-12-09 g: GA paycheck uses the 4.99% rate (in force from May 11, 2026; page notes earlier checks used 5.19%). Married + both working = Table E column 3. Design re-audit scored 11/16; page weight is the next design task.
- 2026-12-09 f: Schedule 1-A guide ships from the IRS draft form, labeled as draft. State table marginal rate = extra tax on the next $100. Trump account page never assumes a return. PA paycheck page waits for a section 125 source.
- 2026-12-09 e: State paycheck pages use each state's official 2026 withholding method; CA first (volume), IL second. Gambling page uses 90% (law) and flags pending H.R. 10357.
- 2026-12-09 d: State conformity lists only states with an official state source; NY tips row rests on budget releases until the statute/forms are readable.
- 2026-12-09 c: Home top = 3 new-law cards + state picker; unbacked claims removed. Overtime FAQ omits Schedule 1-A line numbers until the 2026 form is read.
- 2026-12-09 b: Phone layout = result card first, then inputs, then math; sticky mini-bar while editing. State page title is the H1.
- 2026-12-09 b: WA/AK paycheck premiums use pay minus section 125 health as the wage base (stated on page as our assumption).
- 2026-12-09 b: FreeTaxUSA declined; wait on TaxAct, TurboTax offered to Brock as optional; reapply FreeTaxUSA mid-Feb 2027.
- 2026-12-09: Paycheck pages only for verified states whose employee payroll deductions are all modeled; WA/AK wait for premium sources. Each page has its own fictional example.
- 2026-12-09: 401(k) cuts income-tax withholding only; health premiums treated as section 125 (no FICA) — Pub. 15 sec. 15 table.
- 2026-12-08: 2026 mileage = 72.5¢ Jan–Jun + 76¢ Jul–Dec; car loan phase-out rounds UP (T.D. 10054).
- 2026-12-07: One calculator list (app.CALCULATORS) drives home/directory/state/sitemap/related links.
- 2026-12-05: A state is verified only when every number has a quoted primary source and the engine models its rules.
- 2026-12-03: New calculators use GET forms so every result is server-rendered.
- 2026-11-30: All tax numbers live in data/rules_2026.json / data/states.json with a primary-source URL.

## Waiting on Brock
1. Review/merge PR #27 (6 changes; live within the hour after merge).
2. TaxAct approval email from CJ (issue #10); optional TurboTax application.

## Links
Site: statestaxcalc.com | Repo: github.com/brockbriggs/statestaxcalc | GSC: in Ahrefs project 10840874
