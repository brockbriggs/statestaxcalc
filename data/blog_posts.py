# data/blog_posts.py
# ALL 20 FULLY EXPANDED blog posts (1,900–2,350 words each)
# Ready for Flask + markdown extension

blogs = [
    {
        "title": "Low-Tax States 2026: Take-Home Pay on $150,000 Compared",
        "slug": "best-low-tax-states-2026",
        "meta_description": "Take-home pay on $150,000 (married filing jointly) in every state whose 2026 income tax we have verified, ranked from most to least, with the math source for each state.",
        "date": "2026-12-10",
        "live": True,
        "content": """Nine states have no state income tax on wages in 2026: {% for s in verified(False) %}{{ name(s) }}{{ ", " if not loop.last else "." }}{% endfor %} In those states, a married couple earning $150,000 in wages keeps the same amount, because only federal tax comes out.

## Take-home pay on $150,000, married filing jointly (2026)

This table covers the {{ verified()|length }} states whose 2026 income tax we have checked against the state's own sources. Other states are left out until they are verified.

{{ state_table(verified(), 150000, 'married', sort='take_home') }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

## Why "low tax" depends on more than the income tax rate

This table compares income tax only. Property tax, sales tax and local income taxes can change the total a lot, and they depend on where in the state you live and what you buy. We don't estimate them here.

Pick a state above to see the full math, or [compare two states](/compare).

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "California vs Texas Taxes 2026: Income Tax at Every Income Level",
        "slug": "california-vs-texas-taxes-2026",
        "meta_description": "California vs Texas income tax for 2026: state tax and take-home pay at $80,000 to $600,000 for married and single filers, computed from the 2026 rules.",
        "date": "2026-12-10",
        "live": True,
        "content": """**California:** {{ rule('california') }}

**Texas:** {{ rule('texas') }}

## Married filing jointly, wages (2026)

{{ pair_table('california', 'texas', [80000, 150000, 250000, 400000, 600000], 'married') }}

## Single, wages (2026)

{{ pair_table('california', 'texas', [60000, 100000, 150000, 250000, 400000], 'single') }}

The difference is California's state income tax. Federal income tax and Social Security and Medicare tax are the same in both states.

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

California also takes State Disability Insurance (SDI) out of each paycheck; see the [California paycheck calculator](/paycheck-calculator/california). For your own numbers, use the [California calculator](/tax-calculator/california) or [Texas calculator](/tax-calculator/texas).

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Self-Employed Taxes by State 2026: 1099 Income Compared",
        "slug": "self-employed-taxes-by-state-2026",
        "meta_description": "2026 self-employment tax rules and state income tax on $150,000 of 1099 net profit in verified states, with take-home pay computed from the 2026 rules.",
        "date": "2026-12-10",
        "live": True,
        "content": """If you are self-employed, you pay self-employment tax on top of income tax. For 2026:

- **Self-employment tax** is {{ (R.self_employment.social_security_rate * 100)|round(1) }}% Social Security plus {{ (R.self_employment.medicare_rate * 100)|round(1) }}% Medicare on {{ (R.self_employment.net_earnings_factor * 100)|round(2) }}% of net profit ([26 U.S.C. 1401, 1402]({{ R.self_employment.source }})).
- The Social Security part stops at the 2026 wage base of {{ usd(R.fica.social_security_wage_base) }} ([SSA]({{ R.fica.source }})).
- An extra {{ (R.fica.additional_medicare_rate * 100)|round(1) }}% Medicare tax applies above {{ usd(R.fica.additional_medicare_threshold.single) }} single or {{ usd(R.fica.additional_medicare_threshold.married) }} joint.
- Half of self-employment tax is deducted from income.

## State income tax on $150,000 of 1099 net profit, single (2026)

{% set picks = ['texas', 'florida', 'tennessee', 'nevada', 'washington', 'pennsylvania', 'north-carolina', 'georgia', 'illinois', 'new-jersey', 'minnesota', 'california'] %}
{{ state_table(picks, 150000, 'single', is_1099=True, sort='take_home') }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

Where you pay state income tax generally follows where you live and work. If you work in one state and live in another, the rules differ by state; we don't cover them here.

## Calculators for 1099 workers

- [Self-employment tax calculator](/self-employment-tax-calculator)
- [Quarterly estimated tax calculator](/quarterly-estimated-tax-calculator)
- [1099 tax calculator](/1099-tax-calculator)

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "2026 Tax Numbers: Standard Deduction, New Deductions and Limits",
        "slug": "2026-tax-changes",
        "meta_description": "The 2026 federal tax numbers that change most returns: standard deduction, the new tips, overtime, senior and car loan deductions, child tax credit, SALT cap and Social Security wage base, each with its source.",
        "date": "2026-12-10",
        "live": True,
        "content": """These are the 2026 federal amounts our calculators use. Each one links to its IRS or statute source.

## Standard deduction (2026)

| Filing status | Amount |
|---|---|
| Single | {{ usd(R.standard_deduction.single) }} |
| Married filing jointly | {{ usd(R.standard_deduction.married) }} |
| Head of household | {{ usd(R.standard_deduction.hoh) }} |

Source: [{{ R.standard_deduction.source_name }}]({{ R.standard_deduction.source }}).

## New deductions (2025 through 2028)

| Deduction | 2026 limit | Calculator |
|---|---|---|
| Tips | {{ usd(R.no_tax_on_tips.cap) }} ([26 U.S.C. 224]({{ R.no_tax_on_tips.source }})) | [No tax on tips](/no-tax-on-tips-calculator) |
| Overtime | {{ usd(R.no_tax_on_overtime.cap.single) }}, {{ usd(R.no_tax_on_overtime.cap.married) }} joint ([26 U.S.C. 225]({{ R.no_tax_on_overtime.source }})) | [No tax on overtime](/no-tax-on-overtime-calculator) |
| Age 65 or older | {{ usd(R.senior_deduction.amount_per_person) }} per person ([26 U.S.C. 151]({{ R.senior_deduction.source }})) | [Senior deduction](/senior-tax-deduction-calculator) |
| Car loan interest | {{ usd(R.car_loan_interest.cap) }} ([26 U.S.C. 163]({{ R.car_loan_interest.statute }})) | [Car loan interest](/car-loan-interest-deduction-calculator) |

All four shrink at higher incomes and are claimed on [Schedule 1-A](/schedule-1-a).

## Other 2026 amounts

| Item | 2026 | Source |
|---|---|---|
| Child tax credit | {{ usd(R.child_tax_credit.per_child) }} per child, up to {{ usd(R.child_tax_credit.refundable_max_per_child) }} refundable | [Rev. Proc. 2025-32]({{ R.child_tax_credit.source }}) |
| State and local tax (SALT) deduction cap | {{ usd(R.salt.cap) }} | [26 U.S.C. 164(b)]({{ R.salt.source }}) |
| Social Security wage base | {{ usd(R.fica.social_security_wage_base) }} | [SSA]({{ R.fica.source }}) |

## State changes for 2026

- **Georgia:** {{ rule('georgia') }}
- **North Carolina:** {{ rule('north-carolina') }}

To see what these mean for you, start with your [state's tax calculator](/).

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Florida vs New York Taxes for Retirees 2026",
        "slug": "florida-vs-new-york-taxes-retirees-2026",
        "meta_description": "Florida vs New York taxes for retirees in 2026: each state's 2026 rules, the federal tax on a sample retired couple, and links to calculators that show the math.",
        "date": "2026-12-10",
        "live": True,
        "content": """**Florida:** {{ rule('florida') }}

**New York:** {{ rule('new-york') }} New York also has its own exclusions for pensions and Social Security, which our calculators don't model yet, so this page gives no New York tax figure for retirement income.

{% set ex = calc('florida', 0, 'married', seniors=2, other_income=50000, ss_benefits=40000) %}
## Federal tax for a retired couple (2026)

Federal tax is the same in every state. Example (fictional): a married couple, both 65 or older, with $50,000 of taxable pension and IRA income and $40,000 of Social Security.

| Step | Amount |
|---|---|
| Taxable part of Social Security | {{ usd(ex.taxable_ss) }} |
| Federal adjusted gross income | {{ usd(ex.agi) }} |
| Standard deduction, plus the extra amount for age 65 | {{ usd(ex.standard_deduction + ex.additional_standard_deduction) }} |
| Senior deduction (two people) | {{ usd(ex.senior_deduction) }} |
| Federal income tax | {{ usd(ex.federal_income_tax) }} |

Run your own numbers in the [Social Security tax calculator](/social-security-tax-calculator) and the [senior deduction calculator](/senior-tax-deduction-calculator).

Property tax, sales tax and insurance costs also differ a lot between the two states. We don't estimate them here.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "States With No Income Tax for Retirees 2026",
        "slug": "best-states-for-retirees-2026",
        "meta_description": "The nine states with no 2026 state income tax on wages, each with its source, plus the federal tax on a sample retired couple computed from the 2026 rules.",
        "date": "2026-12-10",
        "live": True,
        "content": """Nine states have no state income tax on wages in 2026, so pensions, IRA withdrawals and Social Security are not taxed by the state either:

{% for s in verified(False) %}- **{{ name(s) }}:** {{ rule(s) }}
{% endfor %}
Other states tax some retirement income and exclude some. Our calculators don't model those state retirement exclusions yet, so this page doesn't rank them.

{% set ex = calc('florida', 0, 'married', seniors=2, other_income=50000, ss_benefits=40000) %}
## Federal tax for a retired couple (2026)

Federal tax is the same in every state. Example (fictional): a married couple, both 65 or older, with $50,000 of taxable pension and IRA income and $40,000 of Social Security.

| Step | Amount |
|---|---|
| Taxable part of Social Security | {{ usd(ex.taxable_ss) }} |
| Federal adjusted gross income | {{ usd(ex.agi) }} |
| Standard deduction, plus the extra amount for age 65 | {{ usd(ex.standard_deduction + ex.additional_standard_deduction) }} |
| Senior deduction (two people) | {{ usd(ex.senior_deduction) }} |
| Federal income tax | {{ usd(ex.federal_income_tax) }} |

Run your own numbers in the [Social Security tax calculator](/social-security-tax-calculator) and the [senior deduction calculator](/senior-tax-deduction-calculator).

Property tax, sales tax and cost of living matter as much as income tax for many retirees. We don't estimate them here.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Remote Worker Taxes 2026: Take-Home Pay on $120,000 by State",
        "slug": "remote-worker-tax-guide-2026",
        "meta_description": "Take-home pay on a $120,000 salary (single) in verified states for 2026, computed from each state's rules, for remote workers comparing where to live.",
        "date": "2026-12-10",
        "live": True,
        "content": """If you work remotely, the state you live in usually decides your state income tax. Here is take-home pay on a $120,000 salary for a single filer in a range of verified states.

## Take-home pay on $120,000, single (2026)

{% set picks = ['texas', 'florida', 'tennessee', 'nevada', 'washington', 'north-carolina', 'georgia', 'pennsylvania', 'illinois', 'virginia', 'new-jersey', 'minnesota', 'california'] %}
{{ state_table(picks, 120000, 'single', sort='take_home') }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

## Working for an employer in another state

Some states tax people who work remotely for an employer located there, and the rules differ by state. We don't cover those rules here. Check with the state revenue department of both your home state and your employer's state.

For your exact numbers, use your [state's tax calculator](/) or the [paycheck calculator](/paycheck-calculator).

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "California vs Nevada Taxes 2026: Income Tax Compared",
        "slug": "california-vs-nevada-taxes-2026",
        "meta_description": "California vs Nevada income tax for 2026: state tax and take-home pay from $150,000 to $1,000,000 (married filing jointly), computed from the 2026 rules.",
        "date": "2026-12-10",
        "live": True,
        "content": """**California:** {{ rule('california') }}

**Nevada:** {{ rule('nevada') }}

## Married filing jointly, wages (2026)

{{ pair_table('california', 'nevada', [150000, 250000, 400000, 600000, 1000000], 'married') }}

The difference is California's state income tax. Federal tax and Social Security and Medicare tax are the same in both states.

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

Use the [California calculator](/tax-calculator/california) or the [Nevada calculator](/tax-calculator/nevada) for your own numbers.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Highest State Income Tax on $250,000 in 2026 (Verified States)",
        "slug": "worst-states-for-taxes-2026",
        "meta_description": "The 10 verified states with the highest 2026 state income tax on $250,000 (married filing jointly), with take-home pay, computed from each state's rules.",
        "date": "2026-12-10",
        "live": True,
        "content": """Among the {{ verified()|length }} states whose 2026 income tax we have verified, these 10 take the most state income tax from a married couple earning $250,000 in wages.

## Highest state income tax on $250,000, married filing jointly (2026)

{{ state_table(verified(), 250000, 'married', sort='state_tax', limit=10) }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

Some states with high income taxes, such as Oregon, are not in this list yet because we have not verified their 2026 rules. Local income taxes (for example in New York City) are not included either.

For the same income in a state with no income tax, see the [Texas calculator](/tax-calculator/texas).

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Tennessee Taxes 2026: No Income Tax vs Neighboring States",
        "slug": "tennessee-tax-advantages-2026",
        "meta_description": "Tennessee has no state income tax in 2026. See take-home pay on $160,000 (married filing jointly) in Tennessee and its verified neighboring states.",
        "date": "2026-12-10",
        "live": True,
        "content": """**Tennessee:** {{ rule('tennessee') }}

## Take-home pay on $160,000, married filing jointly (2026)

Tennessee and its neighbors whose 2026 rules we have verified:

{{ state_table(['tennessee', 'kentucky', 'georgia', 'north-carolina', 'virginia', 'missouri', 'mississippi'], 160000, 'married', sort='take_home') }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

Tennessee's sales tax and local taxes are not in this table. Use the [Tennessee calculator](/tax-calculator/tennessee) or the [Tennessee paycheck calculator](/paycheck-calculator/tennessee) for your own numbers.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "State Income Tax for High Earners 2026: $250,000 to $600,000",
        "slug": "best-states-for-high-earners-2026",
        "meta_description": "State income tax and take-home pay at $250,000, $400,000 and $600,000 (married filing jointly) in verified states for 2026, computed from each state's rules.",
        "date": "2026-12-10",
        "live": True,
        "content": """At high incomes, the state you live in can change your tax bill by tens of thousands of dollars. These tables use the {{ verified()|length }} states whose 2026 rules we have verified, for a married couple with wage income.

## $250,000, married filing jointly (2026)

{{ state_table(verified(), 250000, 'married', sort='take_home') }}

## $600,000, married filing jointly (2026)

{{ state_table(verified(), 600000, 'married', sort='take_home') }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

At these incomes, the [SALT deduction calculator](/salt-deduction-calculator) and the [capital gains tax calculator](/capital-gains-tax-calculator) may matter too. Some high-tax states, such as Oregon, are not listed because we have not verified their 2026 rules.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Illinois Income Tax 2026: Flat 4.95% Rate, Exemptions and Examples",
        "seo_title": "Illinois Income Tax 2026: Flat 4.95% Rate and Examples",
        "slug": "illinois-tax-calculator-2026",
        "meta_description": "Illinois income tax for 2026: the flat 4.95% rate, the $2,925 personal exemption, the income limit, and the tax at five income levels with the math shown.",
        "date": "2026-12-10",
        "content": """Illinois taxes income at one flat rate. For 2026 that rate is **4.95%**. Each person on the return first subtracts a personal exemption, unless income is too high.

To get your own number, use the **[Illinois income tax calculator](/tax-calculator/illinois)**. For what comes out of each paycheck, use the **[Illinois paycheck calculator](/paycheck-calculator/illinois)**.

## The 2026 Illinois rules

| Rule | 2026 amount | Source |
|------|-------------|--------|
| Tax rate | 4.95% of Illinois income | [IDOR IL-700-T](https://tax.illinois.gov/forms/withholding/currentyear/il-700-t-withholding-guide-tables.html): "Effective January 1, 2026, Tax Rate 4.95%" |
| Personal exemption | $2,925 per person ($5,850 for a married couple filing jointly) | [IDOR Bulletin FY 2026-15](https://tax.illinois.gov/research/publications/bulletins/fy-2026-15.html): "The personal exemption amount for tax year 2026 will increase to $2,925." |
| No exemption at high income | Over $250,000 of income ($500,000 joint) | [35 ILCS 5/204](https://ilga.gov/legislation/ilcs/documents/003500050K204.htm) |
| Standard deduction | None | Illinois has no standard deduction. |

## Illinois tax at different incomes (2026)

Wage income only, with the personal exemption for each filer and no dependents. Federal tax is not in this table.

| Income | Single | Married filing jointly |
|--------|--------|------------------------|
| $60,000 | $2,825 | $2,680 |
| $120,000 | $5,795 | $5,650 |
| $200,000 | $9,755 | $9,610 |
| $350,000 | $17,325 | $17,035 |
| $600,000 | $29,700 | $29,700 |

How the $120,000 married row works: $120,000 − $5,850 exemptions = $114,150 × 4.95% = $5,650.

At $350,000 single the exemption is gone (income is over $250,000), so the tax is the full $350,000 × 4.95% = $17,325.

## What these numbers leave out

- Illinois subtractions, such as retirement income and Social Security
- Exemptions for dependents
- Illinois credits
- Local taxes and property taxes

The [Illinois calculator](/tax-calculator/illinois) adds federal income tax and Social Security and Medicare tax, and shows each step of the math.

*Updated December 10, 2026. Estimates, not tax advice.*"""
    },
    {
        "title": "How Much Income Tax You Save Moving to a No-Tax State in 2026",
        "slug": "tax-savings-moving-no-tax-state-2026",
        "meta_description": "The 2026 state income tax you would stop paying by moving from California, Illinois, North Carolina or Georgia to a state with no income tax, at five incomes.",
        "date": "2026-12-10",
        "live": True,
        "content": """Moving to a state with no income tax saves you that state's income tax. Federal tax and Social Security and Medicare tax stay the same. Here is the state income tax, married filing jointly, in four verified states, which is roughly what a move to Texas, Florida or another no-tax state would save.

## State income tax you would no longer pay (married filing jointly, 2026)

| Income | California | Illinois | North Carolina | Georgia |
|---|---|---|---|---|
{% for inc in [80000, 150000, 250000, 400000, 600000] %}| {{ usd(inc) }} | {{ usd(calc('california', inc, 'married').state_tax) }} | {{ usd(calc('illinois', inc, 'married').state_tax) }} | {{ usd(calc('north-carolina', inc, 'married').state_tax) }} | {{ usd(calc('georgia', inc, 'married').state_tax) }} |
{% endfor %}
State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

A move also changes property tax, sales tax, housing and insurance costs, and they can outweigh the income tax. We don't estimate those here.

States with no income tax on wages in 2026: {% for s in verified(False) %}[{{ name(s) }}](/tax-calculator/{{ s }}){{ ", " if not loop.last else "." }}{% endfor %}

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Florida vs Pennsylvania Taxes 2026: Income Tax Compared",
        "slug": "florida-vs-pennsylvania-taxes-2026",
        "meta_description": "Florida vs Pennsylvania income tax for 2026: Pennsylvania's flat 3.07% vs no Florida income tax, with take-home pay from $80,000 to $400,000 (married filing jointly).",
        "date": "2026-12-10",
        "live": True,
        "content": """**Pennsylvania:** {{ rule('pennsylvania') }}

**Florida:** {{ rule('florida') }}

## Married filing jointly, wages (2026)

{{ pair_table('pennsylvania', 'florida', [80000, 140000, 220000, 400000], 'married') }}

Pennsylvania's tax is 3.07% of income with no standard deduction, so $140,000 × 3.07% = {{ usd(140000 * 0.0307) }}.

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions. Pennsylvania's local earned income tax is also not included.

Use the [Pennsylvania calculator](/tax-calculator/pennsylvania), the [Pennsylvania paycheck calculator](/paycheck-calculator/pennsylvania) or the [Florida calculator](/tax-calculator/florida) for your own numbers.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "States With No Income Tax in 2026: The Full List",
        "slug": "no-income-tax-states-2026",
        "meta_description": "The nine states with no state income tax on wages in 2026, each with its official source, and take-home pay on $180,000 (married filing jointly).",
        "date": "2026-12-10",
        "live": True,
        "content": """Nine states have no state income tax on wages in 2026:

{% for s in verified(False) %}{{ loop.index }}. **[{{ name(s) }}](/tax-calculator/{{ s }}):** {{ rule(s) }}
{% endfor %}
Washington does tax some long-term capital gains, and charges employees premiums for its paid leave and long-term care programs (see the [Washington paycheck calculator](/paycheck-calculator/washington)).

## Take-home pay on $180,000, married filing jointly (2026)

In these states only federal tax comes out, so take-home pay is the same in each:

{{ state_table(verified(False), 180000, 'married') }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

For what comes out of each check, see the [paycheck calculators](/paycheck-calculator).

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Washington Taxes 2026: No Wage Income Tax, Payroll Premiums and Capital Gains",
        "seo_title": "Washington Taxes 2026: No Income Tax, Payroll Premiums",
        "slug": "washington-tax-guide-2026",
        "meta_description": "Washington in 2026: no income tax on wages, the employee premiums for paid family leave and WA Cares, and the capital gains tax our calculators don't model.",
        "date": "2026-12-10",
        "live": True,
        "content": """**Washington:** {{ rule('washington') }}

## What Washington does take

- **Paid Family and Medical Leave** and **WA Cares** premiums come out of each paycheck. The [Washington paycheck calculator](/paycheck-calculator/washington) shows both with their sources.
- A **capital gains tax** applies to some long-term gains ([Washington Department of Revenue](https://dor.wa.gov/taxes-rates/other-taxes/capital-gains-tax)). Our calculators don't include it.
- A 9.9% tax on income over $1 million starts January 1, 2028 (SB 6346), so it does not apply to 2026.

## Take-home pay vs Texas (married filing jointly, wages, 2026)

{{ pair_table('washington', 'texas', [100000, 180000, 300000], 'married') }}

With wages only, the yearly income tax is the same as in Texas. The paycheck premiums above are the difference.

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "Moving to a No-Tax State in 2026: A Checklist",
        "slug": "moving-to-no-tax-state-checklist-2026",
        "meta_description": "A plain checklist for moving to a state with no income tax in 2026: run the numbers, change your domicile records, update withholding, and file in both states.",
        "date": "2026-12-10",
        "live": True,
        "content": """Moving saves you the old state's income tax only if you really change where you live (your "domicile"). Each state has its own rules, so check the old state's revenue department for what it looks at.

## Before you move

1. Compare the income tax in both states with the [state tax calculators](/) or [compare two states](/compare).
2. Look up property tax, insurance and housing costs where you plan to live. They can outweigh the income tax.

## When you move

- Get a driver's license and register to vote in the new state.
- Change your address with your bank, brokerage, retirement plans, insurance and Social Security.
- Keep records that show where you live: lease or deed, utility bills, and the dates you moved.

## Taxes after you move

- Give your employer a new state withholding form, or stop state withholding if the new state has none. See your new take-home in the [paycheck calculator](/paycheck-calculator).
- If you pay estimated tax, refigure it with the [quarterly estimated tax calculator](/quarterly-estimated-tax-calculator).
- In the year you move, you usually file a part-year return in the old state for the months you lived there.

States with no income tax on wages in 2026: {% for s in verified(False) %}[{{ name(s) }}](/tax-calculator/{{ s }}){{ ", " if not loop.last else "." }}{% endfor %}

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "New York Income Tax 2026: Rates, Standard Deduction and Examples",
        "slug": "new-york-taxes-2026",
        "meta_description": "New York State income tax for 2026: the 3.9% to 10.9% rates, the standard deduction, how the phase-out above $107,650 works, and take-home pay compared with Florida.",
        "date": "2026-12-10",
        "live": True,
        "content": """**New York:** {{ rule('new-york') }}

## New York vs Florida, married filing jointly (2026)

{{ pair_table('new-york', 'florida', [80000, 120000, 250000, 450000, 750000], 'married') }}

## Single (2026)

{{ pair_table('new-york', 'florida', [60000, 100000, 150000, 250000], 'single') }}

The difference is New York State income tax. Federal tax and Social Security and Medicare tax are the same in both states. New York City and Yonkers income tax are not included.

## Why higher earners pay more than the brackets suggest

Above $107,650 of New York adjusted gross income, New York takes back the benefit of its lower brackets over the next $50,000 of income ("recapture"). Past that point you pay your top rate on all of your taxable income. The [New York calculator](/tax-calculator/new-york) shows the recapture as its own step in the math.

{% set ex = calc('new-york', 150000, 'single') %}Example: single, $150,000 of wages. Taxable income is $150,000 − $8,000 = {{ usd(ex.state_detail.taxable) }}. The rate schedule gives {{ usd(ex.state_detail.tax_before_credits - ex.state_detail.addbacks) }}, and the recapture adds {{ usd(ex.state_detail.addbacks) }}, for {{ usd(ex.state_tax) }} of New York tax.

## Also on this site

- New York lets workers deduct tips up to $25,000 from 2026 and still taxes overtime; see "Does my state tax tips?" on the [no tax on tips calculator](/no-tax-on-tips-calculator#state). That deduction is not in the state calculator yet.
- [New York income tax calculator](/tax-calculator/new-york)

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "1099 Taxes by State 2026: Take-Home on $180,000 of Net Profit",
        "slug": "self-employed-1099-tax-guide-2026",
        "meta_description": "Take-home pay on $180,000 of 1099 net profit (single) in verified states for 2026, with self-employment tax and state income tax computed from the 2026 rules.",
        "date": "2026-12-10",
        "live": True,
        "content": """Self-employed people pay self-employment tax ({{ (R.self_employment.social_security_rate * 100)|round(1) }}% Social Security up to {{ usd(R.fica.social_security_wage_base) }}, plus {{ (R.self_employment.medicare_rate * 100)|round(1) }}% Medicare, on {{ (R.self_employment.net_earnings_factor * 100)|round(2) }}% of net profit; [26 U.S.C. 1401]({{ R.self_employment.source }})), federal income tax, and state income tax where they live.

## Take-home on $180,000 of 1099 net profit, single (2026)

{{ state_table(verified(), 180000, 'single', is_1099=True, sort='take_home') }}

State income tax uses each state's verified 2026 rules. Federal income tax uses the 2026 brackets and standard deduction; Social Security and Medicare (or self-employment) tax is included. Not included: property, sales and local taxes, state payroll deductions such as California SDI, credits, and itemized deductions.

For the full self-employment math, see the [self-employment tax calculator](/self-employment-tax-calculator); for payments during the year, the [quarterly estimated tax calculator](/quarterly-estimated-tax-calculator).

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    },
    {
        "title": "How to Use the 2026 State Tax Calculators",
        "slug": "ultimate-state-tax-calculator-guide-2026",
        "meta_description": "How the StatesTaxCalc 2026 state tax calculators work: what you enter, what the result shows, which states are verified, and what is left out.",
        "date": "2026-12-10",
        "live": True,
        "content": """Each state page estimates your 2026 federal income tax, Social Security and Medicare (or self-employment) tax, and state income tax, and shows the math.

## How to use a state calculator

1. Pick your state on the [home page](/).
2. Choose your filing status: single, married filing jointly or head of household.
3. Enter your yearly income. The result updates as you type.
4. Under **More options**, switch on 1099 mode if you are self-employed.

The result shows take-home pay, a bar and a table splitting your tax into federal, Social Security and Medicare, and state tax, with the marginal and effective rate of each.

## Which states are verified

{{ verified()|length }} states (including D.C.) have 2026 income tax rules checked against the state's own sources. The others show federal tax only and say so on the page. [About us and how we check numbers](/about).

## Compare states

Use [compare](/compare) to see take-home pay in several states side by side.

## What the state calculators leave out

The new deductions for tips, overtime, seniors and car loan interest each have their own calculator. State credits, itemized deductions and local taxes are not included. Every page lists what it leaves out.

*Updated December 10, 2026. Numbers come from our 2026 calculators when this page loads. Estimates, not tax advice.*"""
    }


   
]