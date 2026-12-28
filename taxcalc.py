"""Tax engine for statestaxcalc.com. Pure functions, no Flask.

All federal values come from data/rules_2026.json, which cites a primary
source for every rule. Change numbers there, not here.
"""
import json
import math
import os

_HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(_HERE, 'data', 'rules_2026.json')) as f:
    RULES = json.load(f)
with open(os.path.join(_HERE, 'data', 'rules_2027.json')) as f:
    RULES_2027 = json.load(f)

FILING_STATUSES = ('single', 'married', 'hoh')


def _r(x):
    return round(x + 0.0, 2)


def tax_rules(year=2026):
    """Federal income-tax rules for a tax year: 2026 = rules_2026.json; 2027 =
    rules_2026.json with the 2027 brackets, standard deduction, 65+ extra,
    FICA wage base and child tax credit amounts from rules_2027.json (Rev.
    Proc. 2026-35, SSA). Statutory items (tips, overtime, senior and car loan
    deductions for 2025-2028, phase-outs, QBI) stay as in 2026."""
    if int(year) == 2026:
        return RULES
    if int(year) != 2027:
        raise ValueError(f'no tax rules for {year}')
    r27 = RULES_2027
    out = dict(RULES)
    out['tax_year'] = 2027
    out['federal_brackets'] = r27['federal_brackets']
    out['standard_deduction'] = r27['standard_deduction']
    a = r27['additional_standard_deduction_65']
    out['additional_standard_deduction_65'] = dict(
        a, per_person={'single': a['unmarried'], 'married': a['married'], 'hoh': a['unmarried']})
    out['fica'] = dict(RULES['fica'], **{k: v for k, v in r27['fica'].items()
                                         if k != 'additional_medicare_threshold'})
    ctc = dict(RULES['child_tax_credit'])
    ctc.update({k: r27['child_tax_credit'][k] for k in ('per_child', 'refundable_max_per_child',
                                                         'source', 'source_name', 'quotes')})
    out['child_tax_credit'] = ctc
    return out


def bracket_tax(taxable, brackets):
    """Federal-style brackets: [[upper, rate], ...], upper None = no cap."""
    tax, lower = 0.0, 0.0
    for upper, rate in brackets:
        top = taxable if upper is None else min(taxable, upper)
        if top > lower:
            tax += (top - lower) * rate
        if upper is None or taxable <= upper:
            break
        lower = upper
    return tax


def marginal_rate(taxable, filing='single'):
    """Federal bracket rate on the next dollar of taxable income."""
    for upper, rate in RULES['federal_brackets'].get(filing, RULES['federal_brackets']['single']):
        if upper is None or taxable < upper:
            return rate
    return RULES['federal_brackets']['single'][-1][1]


def state_bracket_tax(taxable, brackets):
    """State data format: [[low, high, rate], ...]."""
    tax = 0.0
    for low, high, rate in brackets:
        if taxable > low:
            tax += (min(taxable, high) - low) * rate
    return tax


def state_federal_tax_deduction(agi, filing, federal_income_tax, rule):
    """Missouri-style deduction for part of federal income tax: a percentage
    chosen by AGI tier ([[upper or None, pct], ...]; agi <= upper), capped by
    filing status."""
    pct = 0.0
    for upper, rate in rule['tiers']:
        if upper is None or agi <= upper:
            pct = rate
            break
    return min(max(0.0, federal_income_tax) * pct, rule['cap'][filing])


def state_table_tax(taxable, rows):
    """Official 'income x rate - subtraction' tables (e.g. New Jersey):
    [[over, not_over or None, rate, subtract], ...]. Uses the state's printed
    subtraction amounts exactly, which can differ by cents from stacking."""
    if taxable <= 0:
        return 0.0
    for low, high, rate, subtract in rows:
        if taxable > low and (high is None or taxable <= high):
            return max(0.0, taxable * rate - subtract)
    return 0.0


def state_std_deduction(agi, filing, state):
    """State standard deduction, reduced at higher AGI when the state sets
    std_deduction_phaseout: {"tiers": {status: [[start, end or None, rate]]},
    "max_reduction_pct": 1.0, "round_down_to": 0}. Each tier removes
    rate x (AGI between start and end); the total cut is capped at
    max_reduction_pct of the full deduction (Minnesota 80%)."""
    full = float((state.get('std_deduction') or {}).get(filing, 0))
    rule = state.get('std_deduction_phaseout')
    if not rule or full <= 0:
        return full
    cut = 0.0
    for start, end, rate in rule['tiers'].get(filing, []):
        top = agi if end is None else min(agi, end)
        if top > start:
            cut += (top - start) * rate
    cut = min(cut, full * rule.get('max_reduction_pct', 1.0))
    ded = max(0.0, full - cut)
    step = rule.get('round_down_to')
    if step:
        ded = math.floor((ded + 1e-6) / step) * step
    return ded


def _steps_over(amount, start, step):
    """Whole steps of `step` (a part of a step counts as a full one) by
    which amount exceeds start; 0 when not over."""
    if amount <= start:
        return 0
    return math.ceil((amount - start) / step - 1e-9)


def state_stepped_phaseout_factor(agi, rule):
    """Share of the standard deduction and exemptions still allowed under a
    stepped phase-out (Rhode Island): rule = {"start", "end", "step",
    "factors"}. Over start, (AGI - start) / step is rounded UP to a whole
    number n and factors[n-1] applies; over end nothing is allowed."""
    if not rule or agi <= rule['start']:
        return 1.0
    if agi > rule['end']:
        return 0.0
    n = math.ceil((agi - rule['start']) / rule['step'] - 1e-9)
    factors = rule['factors']
    return factors[n - 1] if n <= len(factors) else 0.0


def state_income_tax(agi, filing, state, federal_income_tax=0.0,
                     federal_taxable_income=None):
    """State tax on state taxable income for a verified state record from
    data/states.json: AGI - state standard deduction - personal exemptions
    (one per filer, no dependents modeled), taxed at the state brackets,
    minus a flat nonrefundable personal credit when the state has one
    (e.g. California's exemption credit). Exemptions are dropped entirely
    above exemption_agi_limit when a state sets one (e.g. Illinois)."""
    zero = {'agi': agi, 'deduction': 0.0, 'exemptions': 0.0,
            'federal_tax_deduction': 0.0, 'exclusion': 0.0, 'taxable': 0.0,
            'addbacks': 0.0, 'tax_before_credits': 0.0, 'credits': 0.0, 'tax': 0.0,
            'county': None}
    if not state or not state.get('has_income_tax'):
        return zero
    if state.get('starting_point') == 'federal_taxable_income':
        # North Dakota, Montana: start from federal taxable income, so the
        # federal standard deduction and other federal deductions carry over
        # and the state has no deduction or exemption of its own.
        fti = agi if federal_taxable_income is None else federal_taxable_income
        taxable = max(0.0, fti)
        before = state_bracket_tax(taxable, state.get('brackets', {}).get(filing, []))
        rule = state.get('low_income')
        if rule:  # Iowa Code 422.5(2): net income (AGI before deductions) tests, under 65
            net = agi
            limit = rule['no_tax_at_or_below'][filing]
            if net <= limit:
                before = 0.0
            else:
                if filing in rule['alternate_filing']:  # 422.5(2)(b) alternate tax
                    before = min(before, (net - rule['alternate_over']) * rule['alternate_rate'])
                before = min(before, net - limit)  # tax may not drop net income below the floor
        credit = min(before, float((state.get('personal_credit') or {}).get(filing, 0)))
        return dict(zero, deduction=max(0.0, agi - taxable), taxable=taxable,
                    tax_before_credits=before, credits=credit, state_only_tax=before - credit,
                    tax=before - credit)
    deduction = state_std_deduction(agi, filing, state)
    filers = 2 if filing == 'married' else 1
    if state.get('exemption'):  # per-return amounts by filing status (e.g. Mississippi)
        exemptions = float(state['exemption'].get(filing, 0))
    else:
        exemptions = float(state.get('exemption_per_person', 0)) * filers
    limit = (state.get('exemption_agi_limit') or {}).get(filing)
    if limit is not None and agi > limit:
        exemptions = 0.0
    rule = state.get('exemption_phaseout')
    if rule and exemptions:
        exemptions = max(0.0, exemptions - _steps_over(agi, rule['start'][filing], rule['step'])
                         * rule['per_step'])
    factor = state_stepped_phaseout_factor(agi, state.get('deduction_exemption_phaseout'))
    deduction *= factor
    exemptions *= factor
    fed_ded = 0.0
    if state.get('federal_tax_deduction'):
        fed_ded = state_federal_tax_deduction(agi, filing, federal_income_tax,
                                              state['federal_tax_deduction'])
    # Low-income exclusion of earned income (e.g. West Virginia: up to
    # $10,000 when federal AGI is $10,000 or less). Calculator income is
    # all earned income (wages or self-employment).
    exclusion = 0.0
    rule = state.get('earned_income_exclusion')
    if rule and agi <= rule['agi_at_or_below'][filing]:
        exclusion = min(agi, float(rule['max']))
    taxable = max(0.0, agi - deduction - exemptions - fed_ded - exclusion)
    if state.get('tax_table'):
        before = state_table_tax(taxable, state['tax_table'][filing])
    else:
        before = state_bracket_tax(taxable, state.get('brackets', {}).get(filing, []))
    # Connecticut: extra tax that phases out the low bracket and recaptures
    # its benefit at higher incomes. Each tier adds per_step for every step
    # (or part of one) of AGI over start, up to max.
    addbacks = 0.0
    for tier in state.get('tax_addbacks') or []:
        addbacks += min(_steps_over(agi, tier['start'][filing], tier['step'][filing])
                        * tier['per_step'][filing], tier['max'][filing])
    county = None
    rule = state.get('county_tax')
    if rule:  # Indiana: county rate x the same taxable amount as the state rate (CT-40 line 1 = IT-40 line 7)
        slug = state.get('county') if state.get('county') in rule['rates'] else rule['default']
        c = rule['rates'][slug]
        county = {'slug': slug, 'name': c['name'], 'rate': c['rate'], 'tax': taxable * c['rate']}
        addbacks += county['tax']
    rule = state.get('ny_recapture')
    if rule:  # New York: Tax Law 601(d-5) tax computation worksheets (IT-2105-I 2026)
        recaptured = ny_recapture_tax(agi, taxable, filing, before, rule)
        addbacks += recaptured - before
    before += addbacks
    credit = min(before, float((state.get('personal_credit') or {}).get(filing, 0)))
    rule = state.get('dependent_credit')
    if rule and state.get('dependents'):  # California R&TC 17054(d): flat credit per dependent
        credit = min(before, credit + rule['per_dependent'] * int(state['dependents']))
    pct_rows = (state.get('personal_credit_pct') or {}).get(filing)
    if pct_rows:  # Connecticut: credit is a percentage of tax, chosen by AGI
        pct = next((p for over, not_over, p in pct_rows
                    if agi > over and (not_over is None or agi <= not_over)), 0.0)
        credit = before * pct
    rule = state.get('taxpayer_credit')
    if rule:  # Utah: % of the federal standard deduction, cut by % of taxable income over a base
        fed_std = float(RULES['standard_deduction'][filing])
        credit = max(0.0, fed_std * rule['rate']
                     - max(0.0, taxable - rule['phaseout_start'][filing]) * rule['phaseout_rate'])
        credit = min(before, credit)
    nyc = None
    if state.get('nyc_tax') and state.get('nyc'):  # New York City resident tax (IT-2105-I 2026)
        nyc = nyc_tax(taxable, agi, filing, state['nyc_tax'])
    return {'agi': agi, 'deduction': deduction, 'exemptions': exemptions,
            'federal_tax_deduction': fed_ded, 'exclusion': exclusion,
            'taxable': taxable, 'addbacks': addbacks, 'tax_before_credits': before,
            'credits': credit, 'state_only_tax': before - credit,
            'tax': before - credit + (nyc['tax'] if nyc else 0.0),
            'county': county, 'nyc': nyc}


def _printed_rows_tax(x, rows):
    """[[over, base, rate], ...] as printed: base + rate x (x - over)."""
    if x <= 0:
        return 0.0
    over, base, rate = [r for r in rows if x > r[0]][-1]
    return base + rate * (x - over)


def nyc_tax(nyc_taxable, income, filing, rule):
    """New York City resident tax (IT-2105-I 2026 page 10) on NYC taxable
    income (= NYS taxable income), minus the NYC school tax credit: rate
    reduction amount (income $500,000 or less) and fixed amount ($125 joint /
    $63 others, income $250,000 or less). income = federal AGI. The city tax
    stops at $0 (the refundable part of the fixed credit is not shown)."""
    f = filing if filing in rule['schedule'] else 'single'
    gross = _printed_rows_tax(nyc_taxable, rule['schedule'][f])
    rr = rule['school_rate_reduction']
    reduction = _printed_rows_tax(nyc_taxable, rr['rows'][f]) if income <= rr['income_limit'] else 0.0
    fx = rule['school_credit_fixed']
    fixed = float(fx[f]) if income <= fx['income_limit'] else 0.0
    credits = min(gross, reduction + fixed)
    return {'taxable': nyc_taxable, 'tax_before_credits': gross,
            'rate_reduction': reduction, 'fixed_credit': fixed,
            'credits': credits, 'tax': gross - credits}


def ny_recapture_tax(agi, taxable, filing, table_tax, rule):
    """New York tax for NYAGI over $107,650 (Tax Law 601(d-5); 2026 IT-2105-I
    tax computation worksheets). Over $25,000,000 NYAGI: taxable x 10.9%.
    Taxable income above a band start: table tax + recapture base +
    incremental benefit x (lesser of NYAGI - band start or $50,000) / $50,000.
    Otherwise: table tax + (taxable x first-band rate - table tax) x
    (NYAGI - $107,650) / $50,000, the fraction capped at 1. Fractions are
    rounded to four decimals, as the worksheets say."""
    if agi <= rule['agi_start']:
        return table_tax
    if agi > rule['flat_over_agi']:
        return taxable * rule['flat_rate']
    window = rule['window']
    for start, base, incremental in reversed(rule['bands'][filing]):
        if taxable > start:
            frac = round(min(agi - start, window) / window, 4)
            return table_tax + base + incremental * frac
    frac = min(1.0, round((agi - rule['agi_start']) / window, 4))
    return table_tax + (taxable * rule['first_rate'][filing] - table_tax) * frac


def _phaseout_per_1000(amount, magi, start, per_1000):
    excess = magi - start
    if excess <= 0:
        return amount
    return max(0.0, amount - math.floor(excess / 1000) * per_1000)


def senior_deduction_per_person(magi, filing='single'):
    """26 USC 151(d)(5)(C): $6,000 per qualified individual, reduced (not below
    zero) by 6% of MAGI over $75,000 ($150,000 joint)."""
    s = RULES['senior_deduction']
    return max(0.0, s['amount_per_person']
               - max(0.0, magi - s['phaseout_start'][filing]) * s['phaseout_rate'])


def qualified_overtime_premium(rate, overtime_hours):
    """26 U.S.C. 225(c): only the premium above the regular rate counts --
    the 'half' of FLSA time-and-a-half (0.5 x regular rate x hours over 40)."""
    return round(max(0.0, rate) * 0.5 * max(0.0, overtime_hours), 2)


def overtime_pay(rate, regular_hours, overtime_hours, double_hours=0.0):
    """One week of pay: FLSA time-and-a-half on hours over 40 (29 U.S.C.
    207(a)(1)); double time is employer/state policy, not federal law."""
    f = RULES['flsa_overtime']
    rate = max(0.0, rate)
    regular = round(rate * max(0.0, regular_hours), 2)
    ot = round(rate * f['multiplier'] * max(0.0, overtime_hours), 2)
    dt = round(rate * 2 * max(0.0, double_hours), 2)
    return {'regular': regular, 'overtime': ot, 'double': dt,
            'total': round(regular + ot + dt, 2),
            'ot_rate': round(rate * f['multiplier'], 4), 'dt_rate': round(rate * 2, 4),
            'qualified_premium': qualified_overtime_premium(rate, overtime_hours)}


def weighted_overtime(rates_hours):
    """29 CFR 778.115: with two or more rates in one workweek, the regular
    rate is the weighted average -- total straight-time pay / total hours.
    Straight time already covers every hour, so each hour over 40 adds
    one-half that regular rate (29 CFR 778.110(b) example). The half is
    also the qualified overtime premium for 26 U.S.C. 225(c).
    rates_hours: list of (rate, hours) for the week."""
    f = RULES['flsa_overtime']
    rows = [(max(0.0, r), max(0.0, h)) for r, h in rates_hours if h and h > 0]
    hours = sum(h for _, h in rows)
    straight = round(sum(r * h for r, h in rows), 2)
    reg_rate = straight / hours if hours else 0.0
    ot_hours = max(0.0, hours - f['weekly_hours'])
    premium = round(reg_rate * (f['multiplier'] - 1) * ot_hours, 2)
    return {'rows': [{'rate': r, 'hours': h, 'pay': round(r * h, 2)} for r, h in rows],
            'hours': hours, 'straight': straight, 'regular_rate': reg_rate,
            'ot_hours': ot_hours, 'premium': premium,
            'total': round(straight + premium, 2), 'qualified_premium': premium}


def early_withdrawal(amount, age, account='plan', separated_55=False):
    """26 U.S.C. 72(t): 10% additional tax on the taxable part of a
    withdrawal before age 59 1/2, unless an exception applies. The age-55
    separation-from-service exception is for employer plans, not IRAs.
    Also returns the federal withholding the payer will take: 20% mandatory
    on a plan distribution paid to you, 10% default for an IRA."""
    e = RULES['early_withdrawal']
    amount = max(0.0, amount)
    early = age < e['age']
    excepted = early and account == 'plan' and separated_55
    penalty = round(amount * e['additional_tax_rate'], 2) if early and not excepted else 0.0
    wh_rate = e['plan_withholding'] if account == 'plan' else e['ira_default_withholding']
    return {'early': early, 'excepted': excepted, 'penalty': penalty,
            'withholding_rate': wh_rate, 'withholding': round(amount * wh_rate, 2)}


def car_loan_interest_deduction(interest, magi, filing):
    """26 U.S.C. 163(h)(4); 26 CFR 1.163-16(h). Up to $10,000 per return,
    cut $200 for each $1,000 OR PORTION of MAGI over the threshold (rounded
    UP, unlike the tips/overtime deductions)."""
    c = RULES['car_loan_interest']
    amount = min(max(0.0, float(interest or 0)), c['cap'])
    excess = magi - c['phaseout_start'].get(filing, c['phaseout_start']['single'])
    if excess <= 0:
        return amount
    return max(0.0, amount - math.ceil(excess / 1000) * c['phaseout_per_1000'])


def cap_to_tax(allowed, tax_before_credits):
    """Nonrefundable credit limit: the part of a credit that can be used is at
    most the income tax before credits (never below zero). Shared by the child
    tax credit and the education credits."""
    return min(float(allowed or 0), max(0.0, float(tax_before_credits or 0)))


def child_tax_credit(filing, magi, children, other_dependents=0, earned_income=0.0,
                     tax_before_credits=0.0, social_security_taxes=None, eic=0.0, year=2026):
    """2026 child tax credit + $500 credit for other dependents (26 U.S.C. 24,
    Rev. Proc. 2025-32 sec. 4.05), in Schedule 8812 order: phase-out, then the
    part that cuts tax, then the refundable part (additional child tax credit) =
    the smallest of the unused credit, $1,700 per qualifying child, and 15% of
    earned income over $2,500. With 3 or more qualifying children the
    earned-income amount is the larger of that 15% figure and the alternative
    in 26 U.S.C. 24(d)(1)(B)(ii) / Schedule 8812 Part II-B: social security
    taxes (employee Social Security + Medicare withheld, plus half of any
    self-employment tax; 24(d)(2)) minus the earned income credit. Pass
    social_security_taxes (and eic) to use it; None skips it. year=2027 uses
    the Rev. Proc. 2026-35 amounts ($2,300 / $1,800, tax_rules)."""
    c = tax_rules(year)['child_tax_credit']
    if filing not in FILING_STATUSES:
        filing = 'single'
    children = max(0, int(children or 0))
    other_dependents = max(0, int(other_dependents or 0))
    full = children * c['per_child'] + other_dependents * c['other_dependent']
    start = c['phaseout_start'][filing]
    excess = max(0.0, float(magi or 0) - start)
    units = math.ceil(excess / 1000) if excess > 0 else 0   # "or fraction thereof"
    reduction = min(full, units * c['phaseout_per_1000'])
    allowed = full - reduction
    nonrefundable = cap_to_tax(allowed, tax_before_credits)
    unused = allowed - nonrefundable
    refundable_cap = children * c['refundable_max_per_child']
    earned_formula = max(0.0, float(earned_income or 0) - c['earned_income_threshold']) \
        * c['refundable_rate']
    alt = None
    if children >= 3 and social_security_taxes is not None:
        alt = max(0.0, float(social_security_taxes) - max(0.0, float(eic or 0)))
    earned_amount = max(earned_formula, alt) if alt is not None else earned_formula
    refundable = min(unused, refundable_cap, earned_amount)
    return {
        'children': children, 'other_dependents': other_dependents,
        'full': _r(full), 'phaseout_start': start, 'excess': _r(excess),
        'units': units, 'reduction': _r(reduction), 'allowed': _r(allowed),
        'tax_before_credits': _r(tax_before_credits),
        'nonrefundable': _r(nonrefundable), 'unused': _r(unused),
        'refundable_cap': _r(refundable_cap), 'earned_formula': _r(earned_formula),
        'refundable': _r(refundable), 'total': _r(nonrefundable + refundable),
        'lost': _r(unused - refundable),
        'tax_after_credits': _r(max(0.0, float(tax_before_credits or 0)) - nonrefundable),
        'three_plus': children >= 3,
        'alt_amount': _r(alt) if alt is not None else None,
        'social_security_taxes': _r(social_security_taxes) if social_security_taxes is not None else None,
        'eic': _r(eic or 0), 'earned_amount': _r(earned_amount),
        'alt_used': alt is not None and alt > earned_formula,
    }


def payroll_tax(income, filing, is_1099, year=2026):
    """FICA for W-2 wages or SE tax for 1099 net profit."""
    fica = tax_rules(year)['fica']
    addl_thr = fica['additional_medicare_threshold'][filing]
    if is_1099:
        se = RULES['self_employment']
        base = income * se['net_earnings_factor']
        if base < se['minimum_net_earnings']:  # 1402(b)(2): under $400, no SE tax
            base = 0.0
        ss = min(base, fica['social_security_wage_base']) * se['social_security_rate']
        med = base * se['medicare_rate']
        addl = max(0.0, base - addl_thr) * fica['additional_medicare_rate']
        deductible = (ss + med) * se['deductible_share']
    else:
        base = income
        ss = min(income, fica['social_security_wage_base']) * fica['social_security_rate']
        med = income * fica['medicare_rate']
        addl = max(0.0, income - addl_thr) * fica['additional_medicare_rate']
        deductible = 0.0
    return {'base': base, 'social_security': ss, 'medicare': med,
            'additional_medicare': addl, 'total': ss + med + addl,
            'se_deduction': deductible}


def taxable_social_security(benefits, magi, filing):
    """26 U.S.C. 86. magi = AGI figured without any Social Security benefits.
    Returns (taxable amount, provisional income)."""
    ss = RULES['social_security_benefits']
    benefits = max(0.0, benefits)
    if benefits <= 0:
        return 0.0, magi
    base = ss['base_amount'][filing]
    adj = ss['adjusted_base_amount'][filing]
    provisional = magi + benefits * 0.5
    if provisional <= base:
        return 0.0, provisional
    tier1 = min(benefits * ss['tier1_rate'], (provisional - base) * ss['tier1_rate'])
    if provisional <= adj:
        return tier1, provisional
    tier2 = min(ss['tier2_rate'] * (provisional - adj)
                + min(tier1, (adj - base) * ss['tier1_rate']),
                ss['tier2_rate'] * benefits)
    return tier2, provisional


def qbi_deduction(qbi, taxable_before, filing, w2_wages=0.0):
    """Section 199A deduction for one non-service business with no qualified
    property. 20% of QBI, limited to 20% of taxable income before this
    deduction. Above the threshold the W-2 wage limit (50% of W-2 wages paid
    by the business, 199A(b)(2)(B)) phases in across the range (b)(3)(B):
    the excess of 20% of QBI over the wage limit is cut in proportion to how
    far taxable income is into the range. A 1099 gig worker has $0 of W-2
    wages, so the 20% shrinks to $0. Never below the $400 minimum when QBI is
    at least $1,000 (199A(i), from 2026)."""
    q = RULES['qbi_deduction']
    if qbi <= 0:
        return 0.0
    tentative = qbi * q['rate']
    wage_limit = max(0.0, w2_wages) * RULES['s_corp']['qbi_wage_limit_rate']
    over = taxable_before - q['threshold'][filing]
    ded = tentative
    if over > 0 and tentative > wage_limit:
        ratio = min(1.0, over / q['phase_in_range'][filing])
        ded = tentative - (tentative - wage_limit) * ratio
    ded = min(ded, max(0.0, taxable_before) * q['taxable_income_limit_rate'])
    if qbi >= q['minimum_qbi']:
        ded = max(ded, float(q['minimum_deduction']))
    return ded


def calculate(income, filing='single', is_1099=False, state=None,
              overtime_premium=0.0, tips=0.0, seniors=0,
              other_income=0.0, ss_benefits=0.0, car_loan_interest=0.0,
              tax_exempt_interest=0.0, year=2026, state_payroll=False):
    """Return a full breakdown. year=2027 uses tax_rules(2027) brackets,
    standard deduction and FICA wage base (W-4 calculator, R59). income = gross W-2 wages or 1099 net profit,
    including any overtime and tips. overtime_premium = only the 'half' of
    time-and-a-half. seniors = number of filers age 65+ (0-2).
    other_income = fully taxable income with no payroll tax (pensions, IRA
    withdrawals, taxable interest). ss_benefits = Social Security benefits
    received (taxed under 26 U.S.C. 86). car_loan_interest = interest paid on
    a qualifying new-vehicle loan (26 U.S.C. 163(h)(4)). tax_exempt_interest
    counts only in the Social Security test (86(b)(2)(B)); it is not taxed.
    state_payroll=True (state tax pages, R60) also subtracts the state's
    employee-paid payroll premiums on W-2 wages (state_payroll_annual)."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    income = max(0.0, float(income or 0))
    overtime_premium = min(max(0.0, float(overtime_premium or 0)), income)
    tips = min(max(0.0, float(tips or 0)), income)
    seniors = max(0, min(int(seniors or 0), 2 if filing == 'married' else 1))
    other_income = max(0.0, float(other_income or 0))
    ss_benefits = max(0.0, float(ss_benefits or 0))
    gross = income + other_income + ss_benefits

    TR = tax_rules(year)
    pay = payroll_tax(income, filing, is_1099, year)
    agi_before_ss = income + other_income - pay['se_deduction']
    tax_exempt_interest = max(0.0, float(tax_exempt_interest or 0))
    taxable_ss, provisional = taxable_social_security(ss_benefits, agi_before_ss + tax_exempt_interest, filing)
    agi = agi_before_ss + taxable_ss
    magi = agi

    std = TR['standard_deduction'][filing]
    addl_std = TR['additional_standard_deduction_65']['per_person'][filing] * seniors

    t = RULES['no_tax_on_tips']
    tips_ded = _phaseout_per_1000(min(tips, t['cap']), magi,
                                  t['phaseout_start'][filing], t['phaseout_per_1000'])

    o = RULES['no_tax_on_overtime']
    ot_ded = _phaseout_per_1000(min(overtime_premium, o['cap'][filing]), magi,
                                o['phaseout_start'][filing], o['phaseout_per_1000'])

    senior_ded = senior_deduction_per_person(magi, filing) * seniors

    car_ded = car_loan_interest_deduction(car_loan_interest, magi, filing)

    # QBI deduction (199A) for 1099 net profit, reduced by the deductible
    # half of self-employment tax (Form 8995 instructions).
    qbi = (income - pay['se_deduction']) if is_1099 else 0.0
    before_qbi = max(0.0, agi - std - addl_std - tips_ded - ot_ded - senior_ded - car_ded)
    qbi_ded = qbi_deduction(qbi, before_qbi, filing)
    taxable = max(0.0, before_qbi - qbi_ded)
    income_tax = bracket_tax(taxable, TR['federal_brackets'][filing])

    # Savings from the new deductions, for the overtime/tips/senior pages.
    no_new_before = max(0.0, agi - std - addl_std)
    no_new = max(0.0, no_new_before - qbi_deduction(qbi, no_new_before, filing))
    new_law_savings = bracket_tax(no_new, TR['federal_brackets'][filing]) - income_tax

    state_agi = agi
    if state and state.get('subtracts_schedule_1a'):
        # Arizona 2026 Form 140, page 6 items T, U, V: subtract the federal
        # Schedule 1-A tips, overtime and senior deduction amounts.
        state_agi = max(0.0, agi - tips_ded - ot_ded - senior_ded)
    st = state_income_tax(state_agi, filing, state, income_tax, taxable)
    state_tax = st['tax']

    federal_total = income_tax + pay['total']
    sp = state_payroll_annual(income, state.get('slug')) if (state_payroll and state and not is_1099) \
        else {'items': [], 'total': 0.0}
    total = federal_total + state_tax + sp['total']

    return {
        'filing_status': filing,
        'income': _r(income),
        'is_1099': bool(is_1099),
        'other_income': _r(other_income),
        'ss_benefits': _r(ss_benefits),
        'gross_income': _r(gross),
        'payroll': {k: _r(v) for k, v in pay.items()},
        'provisional_income': _r(provisional),
        'taxable_ss': _r(taxable_ss),
        'agi': _r(agi),
        'standard_deduction': _r(std),
        'additional_standard_deduction': _r(addl_std),
        'tips_deduction': _r(tips_ded),
        'overtime_deduction': _r(ot_ded),
        'senior_deduction': _r(senior_ded),
        'car_loan_deduction': _r(car_ded),
        'qbi': _r(qbi),
        'qbi_deduction': _r(qbi_ded),
        'taxable_income': _r(taxable),
        'federal_income_tax': _r(income_tax),
        'new_law_savings': _r(new_law_savings),
        'state_tax': _r(state_tax),
        'state_detail': {k: (_r(v) if isinstance(v, (int, float)) else v) for k, v in st.items()},
        'federal_total': _r(federal_total),
        'state_payroll': sp,
        'total_tax': _r(total),
        'effective_rate': _r(total / gross * 100) if gross else 0.0,
        'take_home': _r(gross - total),
    }


def state_payroll_annual(wages, slug, year=2026):
    """Employee-paid state payroll premiums for a year of W-2 wages (R60):
    wages (to the item's wage cap) x rate x employee share; a weekly maximum
    (NY DBL) caps the year at 52 weeks. Rates from rules_2026.json
    state_payroll (same data the paycheck pages use)."""
    items = (_year_rules(year).get('state_payroll', {}) or {}).get(slug) or []
    if not isinstance(items, list):
        items = []
    out = []
    wages = max(0.0, float(wages or 0))
    for it in items:
        base = wages if it.get('wage_cap') is None else min(wages, it['wage_cap'])
        amt = base * it['rate'] * it.get('employee_share', 1.0)
        if it.get('weekly_max') is not None:
            amt = min(amt, it['weekly_max'] * 52)
        out.append({'key': it['key'], 'name': it['name'], 'short': it.get('short', it['name']),
                    'rate': it['rate'], 'employee_share': it.get('employee_share', 1.0),
                    'wage_cap': it.get('wage_cap'), 'weekly_max': it.get('weekly_max'),
                    'base': _r(base), 'amount': _r(amt),
                    'source': it.get('source'), 'source_name': it.get('source_name')})
    return {'items': out, 'total': _r(sum(i['amount'] for i in out))}


def savers_credit(filing, agi, contrib_you=0.0, contrib_spouse=0.0):
    """2026 Saver's Credit (26 U.S.C. 25B, Form 8880): AGI tier rate (50/20/10/0%)
    x contributions up to $2,000 per person (spouse only on a joint return),
    limited to federal income tax on the AGI (standard deduction, no other
    credits; nonrefundable). Not modeled: the reduction for retirement
    distributions received (Form 8880 line 4), dependents and students."""
    c = RULES['savers_credit']
    if filing not in FILING_STATUSES:
        filing = 'single'
    agi = max(0.0, float(agi or 0))
    rate = next((rt for top, rt in c['tiers'][filing] if agi <= top), 0.0)
    cap = c['contribution_cap_per_person']
    you = min(max(0.0, float(contrib_you or 0)), cap)
    sp = min(max(0.0, float(contrib_spouse or 0)), cap) if filing == 'married' else 0.0
    tentative = rate * (you + sp)
    tax = calculate(0.0, filing, other_income=agi)['federal_income_tax']
    credit = min(tentative, tax)
    return {'filing': filing, 'agi': _r(agi), 'rate': rate, 'counted_you': _r(you),
            'counted_spouse': _r(sp), 'tentative': _r(tentative), 'tax': _r(tax),
            'credit': _r(credit), 'limited': credit < tentative - 0.005}


def savers_match(filing, magi, contrib_you=0.0, contrib_spouse=0.0):
    """2027 Saver's Match (26 U.S.C. 6433): 50% reduced by
    floor(50 x (MAGI - applicable amount) / phaseout range) whole points, x
    contributions up to $2,000 per person; deposited into the retirement
    account, not limited by tax owed."""
    m = RULES_2027['savers_match']
    if filing not in FILING_STATUSES:
        filing = 'single'
    magi = max(0.0, float(magi or 0))
    start, rng = m['applicable_dollar_amount'][filing], m['phaseout_range'][filing]
    excess = max(0.0, magi - start)
    cut = min(50, math.floor(50 * excess / rng + 1e-9)) if excess > 0 else 0
    pct = max(0, 50 - cut)
    cap = m['contribution_cap_per_person']
    you = min(max(0.0, float(contrib_you or 0)), cap)
    sp = min(max(0.0, float(contrib_spouse or 0)), cap) if filing == 'married' else 0.0
    return {'filing': filing, 'magi': _r(magi), 'start': start, 'range': rng,
            'end': start + rng, 'excess': _r(excess), 'cut': cut, 'pct': pct,
            'counted_you': _r(you), 'counted_spouse': _r(sp),
            'match_you': _r(you * pct / 100), 'match_spouse': _r(sp * pct / 100),
            'match': _r((you + sp) * pct / 100)}


def contribution_tax_saved(wages, contribution, filing='single', age=40, year=2026):
    """Federal income tax saved by a pre-tax 401(k) contribution (R65): the
    engine run on wages and on wages minus the contribution (capped at the
    year's elective deferral limit plus the catch-up for the age: 50+, or
    the higher 60-63 amount). Social Security and Medicare still apply to
    401(k) money, so only income tax changes. Limits: contribution_limits in
    rules_2026.json / rules_2027.json."""
    year = 2027 if int(year) == 2027 else 2026
    lim = _year_rules(year)['contribution_limits']
    age = int(age)
    catch = lim['catch_up_60_63'] if 60 <= age <= 63 else (lim['catch_up_50'] if age >= 50 else 0)
    limit = lim['deferral'] + catch
    wages = max(0.0, float(wages or 0))
    c = min(max(0.0, float(contribution or 0)), limit, wages)
    without = calculate(wages, filing, year=year)
    with_c = calculate(wages - c, filing, year=year)
    saved = without['federal_income_tax'] - with_c['federal_income_tax']
    return {'year': year, 'age': age, 'limit': limit, 'catch_up': catch,
            'asked': _r(float(contribution or 0)), 'contribution': _r(c),
            'capped': float(contribution or 0) > c + 0.005,
            'tax_without': without['federal_income_tax'], 'tax_with': with_c['federal_income_tax'],
            'taxable_without': without['taxable_income'], 'taxable_with': with_c['taxable_income'],
            'saved': _r(saved), 'net_cost': _r(c - saved),
            'rate': marginal_rate(without['taxable_income'], filing) if year == 2026 else
                    next(rt for up, rt in tax_rules(year)['federal_brackets'][filing]
                         if up is None or without['taxable_income'] < up)}


def gambling_tax(wages, winnings, losses, filing='single', other_itemized=0.0,
                 withheld=0.0):
    """2026 federal income tax on gambling winnings (rules_2026.json gambling).
    Losses: 90% of losses, only up to winnings, and only if itemizing
    (26 USC 165(d) as amended by P.L. 119-21 sec. 70114). Compares the tax
    with and without the gambling; also shows the pre-2026 (100%) rule."""
    g = RULES['gambling']
    brackets = RULES['federal_brackets'][filing]
    std = RULES['standard_deduction'][filing]
    wages, winnings, losses = max(0.0, wages), max(0.0, winnings), max(0.0, losses)
    other_itemized = max(0.0, other_itemized)
    allowed = min(losses * g['loss_pct'], winnings)
    old_allowed = min(losses, winnings)

    def tax_for(gross, itemized):
        ded = max(std, itemized)
        taxable = max(0.0, gross - ded)
        return ded, taxable, bracket_tax(taxable, brackets)

    ded_without, taxable_without, tax_without = tax_for(wages, other_itemized)
    ded, taxable_with, tax_with = tax_for(wages + winnings, other_itemized + allowed)
    itemizes = other_itemized + allowed > std
    _, _, tax_old = tax_for(wages + winnings, other_itemized + old_allowed)
    extra = tax_with - tax_without
    return {
        'filing': filing, 'wages': _r(wages), 'winnings': _r(winnings), 'losses': _r(losses),
        'other_itemized': _r(other_itemized), 'standard_deduction': std,
        'loss_pct': g['loss_pct'], 'ninety_pct_losses': _r(losses * g['loss_pct']),
        'allowed_losses': _r(allowed), 'old_allowed_losses': _r(old_allowed),
        'itemizes': itemizes, 'losses_used': _r(allowed if itemizes else 0.0),
        'itemized_total': _r(other_itemized + allowed),
        'deduction': _r(ded), 'deduction_without': _r(ded_without),
        'taxable_without': _r(taxable_without),
        'tax_without': _r(tax_without), 'taxable_with': _r(taxable_with),
        'tax_with': _r(tax_with),
        'taxable_gambling': _r(winnings - (allowed if itemizes else 0.0)),
        'extra_tax': _r(extra), 'old_rule_extra_tax': _r(tax_old - tax_without),
        'cost_of_90_rule': _r(tax_with - tax_old),
        'withheld': _r(max(0.0, withheld)), 'still_owed': _r(extra - max(0.0, withheld)),
    }


def employer_fica(wages):
    """Employer half of FICA on W-2 wages (26 U.S.C. 3111): 6.2% Social
    Security up to the wage base + 1.45% Medicare. No Additional Medicare."""
    fica = RULES['fica']
    wages = max(0.0, wages)
    return (min(wages, fica['social_security_wage_base']) * fica['social_security_rate']
            + wages * fica['medicare_rate'])


def contractor_take_home(contract_pay, filing='single', expenses=0.0):
    """1099 pay minus business expenses minus SE tax and federal income tax
    (with the QBI deduction), via calculate()."""
    profit = max(0.0, contract_pay - max(0.0, expenses))
    r = calculate(profit, filing, is_1099=True)
    return r['take_home'], r


def w2_vs_1099(w2_pay, contract_pay, filing='single', expenses=0.0):
    """Same work as an employee (W-2) vs. a contractor (1099): federal income
    tax + FICA vs. self-employment tax (QBI deduction applied), take-home, the
    employer FICA a contractor pays for themselves, and the break-even
    contract pay. Benefits and state tax are not included."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    w2_pay, contract_pay = max(0.0, w2_pay), max(0.0, contract_pay)
    expenses = max(0.0, expenses)
    w2 = calculate(w2_pay, filing)
    c_take, c = contractor_take_home(contract_pay, filing, expenses)
    target = w2['take_home']
    lo, hi = 0.0, max(1000.0, 3 * w2_pay + expenses)
    for _ in range(80):  # bisection: contract pay whose take-home = W-2 take-home
        mid = (lo + hi) / 2
        if contractor_take_home(mid, filing, expenses)[0] < target:
            lo = mid
        else:
            hi = mid
    break_even = hi
    return {
        'filing': filing, 'w2_pay': _r(w2_pay), 'contract_pay': _r(contract_pay),
        'expenses': _r(expenses), 'w2': w2, 'c': c,
        'w2_take_home': w2['take_home'], 'c_take_home': _r(c_take),
        'difference': _r(c_take - w2['take_home']),
        'employer_fica': _r(employer_fica(w2_pay)),
        'break_even': _r(break_even),
        'break_even_pct': _r((break_even / w2_pay - 1) * 100) if w2_pay else 0.0,
    }


def schedule_se(profit, w2_wages=0.0, filing='single'):
    """2026 Schedule SE Part I, line by line, plus the self-employment part
    of the 0.9% Additional Medicare Tax (Form 8959 Part II).
    profit = Schedule C net profit (line 2/3). w2_wages = social security
    wages and tips from W-2 boxes 3 + 7 (line 8a), also used as Medicare
    wages for the Form 8959 threshold reduction."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    se = RULES['self_employment']
    fica = RULES['fica']
    profit = max(0.0, float(profit or 0))
    w2 = max(0.0, float(w2_wages or 0))
    l4a = profit * se['net_earnings_factor']
    owes = l4a >= se['minimum_net_earnings']
    l6 = l4a if owes else 0.0
    l7 = fica['social_security_wage_base']
    l9 = max(0.0, l7 - w2)
    l10 = min(l6, l9) * se['social_security_rate']
    l11 = l6 * se['medicare_rate']
    l12 = l10 + l11
    l13 = l12 * se['deductible_share']
    thr = fica['additional_medicare_threshold'][filing]
    reduced = max(0.0, thr - w2)
    addl = max(0.0, l6 - reduced) * fica['additional_medicare_rate']
    return {
        'filing': filing, 'line3': _r(profit), 'line4a': _r(l4a), 'owes': owes,
        'line6': _r(l6), 'line7': l7, 'line8a': _r(w2), 'line9': _r(l9),
        'ss_base': _r(min(l6, l9)), 'line10': _r(l10), 'line11': _r(l11),
        'line12': _r(l12), 'line13': _r(l13),
        'addl_threshold': thr, 'addl_reduced_threshold': _r(reduced),
        'addl_over': _r(max(0.0, l6 - reduced)), 'additional_medicare': _r(addl),
        'total': _r(l12 + addl),
        'effective_pct': _r((l12 + addl) / profit * 100) if profit else 0.0,
    }


def capital_gains_tax(other_income, long_term, short_term=0.0, filing='single'):
    """Federal income tax + net investment income tax on a capital gain.

    other_income = ordinary income before the gain (wages, pension, interest).
    long_term / short_term = net gains (losses not modeled; negatives -> 0).
    Follows the Qualified Dividends and Capital Gain Tax Worksheet: ordinary
    taxable income (including short-term gain) fills the brackets first, then
    long-term gain is stacked on top at 0% / 15% / 20% using the 2026
    Rev. Proc. 2025-32 sec. 4.03 amounts. NIIT (1411) = 3.8% of the lesser of
    the gains or AGI over the threshold (other_income is treated as wages,
    so it is not investment income). The 'tax on the gain' is the
    difference against the same return with no gain."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    cg = RULES['capital_gains']
    ni = RULES['net_investment_income_tax']
    brackets = RULES['federal_brackets'][filing]
    other = max(0.0, float(other_income or 0))
    lt = max(0.0, float(long_term or 0))
    st = max(0.0, float(short_term or 0))
    std = RULES['standard_deduction'][filing]

    agi = other + st + lt
    taxable = max(0.0, agi - std)
    lt_in = min(lt, taxable)             # long-term gain inside taxable income
    ordinary = taxable - lt_in           # taxed at regular brackets
    zero_top = cg['max_zero_rate_amount'][filing]
    fifteen_top = cg['max_15_rate_amount'][filing]
    at_0 = max(0.0, min(taxable, zero_top) - ordinary)
    at_15 = max(0.0, min(taxable, fifteen_top) - max(ordinary, zero_top))
    at_15 = min(at_15, lt_in - at_0)
    at_20 = max(0.0, lt_in - at_0 - at_15)
    ordinary_tax = bracket_tax(ordinary, brackets)
    lt_tax = at_15 * cg['rates'][1] + at_20 * cg['rates'][2]
    # Worksheet line: the smaller of the split method or regular tax on all.
    income_tax = min(ordinary_tax + lt_tax, bracket_tax(taxable, brackets))

    nii = lt + st
    over = max(0.0, agi - ni['threshold'][filing])
    niit = min(nii, over) * ni['rate']

    base_taxable = max(0.0, other - std)
    base_tax = bracket_tax(base_taxable, brackets)
    tax_on_gain = income_tax + niit - base_tax
    gain = lt + st
    st_tax = bracket_tax(max(0.0, min(other + st, agi) - std), brackets) - base_tax
    return {
        'filing': filing,
        'other_income': _r(other),
        'long_term': _r(lt),
        'short_term': _r(st),
        'agi': _r(agi),
        'standard_deduction': _r(std),
        'taxable_income': _r(taxable),
        'ordinary_taxable': _r(ordinary),
        'lt_in_taxable': _r(lt_in),
        'zero_top': zero_top,
        'fifteen_top': fifteen_top,
        'at_0': _r(at_0),
        'at_15': _r(at_15),
        'at_20': _r(at_20),
        'tax_at_15': _r(at_15 * cg['rates'][1]),
        'tax_at_20': _r(at_20 * cg['rates'][2]),
        'ordinary_tax': _r(ordinary_tax),
        'short_term_tax': _r(st_tax),
        'income_tax': _r(income_tax),
        'niit_threshold': ni['threshold'][filing],
        'niit_over': _r(over),
        'niit': _r(niit),
        'base_taxable': _r(base_taxable),
        'base_tax': _r(base_tax),
        'tax_on_gain': _r(tax_on_gain),
        'gain': _r(gain),
        'rate_on_gain': _r(tax_on_gain / gain * 100) if gain else 0.0,
        'keep': _r(gain - tax_on_gain),
    }


def estimated_tax_plan(current_tax, prior_tax=None, prior_agi=0.0, withholding=0.0):
    """Required estimated payments under 26 U.S.C. 6654 / Form 1040-ES.
    current_tax = this year's total tax (income tax + self-employment tax).
    prior_tax = last year's tax (Form 1040 line 24 less listed items), or
    None when no 12-month return was filed (then only the 90% test applies).
    prior_agi decides 100% vs 110%. Withholding counts as paid evenly on each
    due date (6654(g)), so it comes off the annual amount before splitting."""
    e = RULES['estimated_tax']
    current_tax = max(0.0, float(current_tax or 0))
    withholding = max(0.0, float(withholding or 0))
    by_current = current_tax * e['current_year_rate']
    prior_rate = None
    by_prior = None
    if prior_tax is not None:
        prior_rate = (e['prior_year_rate_high_agi'] if prior_agi > e['high_agi_threshold']
                      else e['prior_year_rate'])
        by_prior = max(0.0, float(prior_tax)) * prior_rate
    required = by_current if by_prior is None else min(by_current, by_prior)
    owed_after_withholding = current_tax - withholding
    needed = owed_after_withholding >= e['minimum_owed'] and required - withholding > 0
    to_pay = max(0.0, required - withholding) if needed else 0.0
    return {
        'current_tax': _r(current_tax),
        'by_current': _r(by_current),
        'prior_rate': prior_rate,
        'by_prior': None if by_prior is None else _r(by_prior),
        'used': 'current' if by_prior is None or by_current <= by_prior else 'prior',
        'required_annual': _r(required),
        'withholding': _r(withholding),
        'payments_needed': needed,
        'annual_to_pay': _r(to_pay),
        'installment': _r(to_pay * e['installment_share']),
    }


def s_corp_compare(profit, salary, filing='single', extra_costs=0.0):
    """One-owner business: taxes as a sole proprietor vs as an S corp paying
    the owner a salary. profit = business profit before any owner salary.
    S corp: employer FICA (3111) and FUTA (0.6% of first $7,000) are business
    costs; the rest (minus extra_costs) passes through on the K-1 and is not
    subject to employment tax. QBI excludes the salary (199A(c)(4)(A)) and the
    salary counts as W-2 wages for the wage limit."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    sc = RULES['s_corp']
    fica = RULES['fica']
    profit = max(0.0, float(profit or 0))
    salary = min(max(0.0, float(salary or 0)), profit)
    extra_costs = max(0.0, float(extra_costs or 0))

    sp = calculate(profit, filing, is_1099=True)
    sp_total = sp['payroll']['total'] + sp['federal_income_tax']

    er_ss = min(salary, fica['social_security_wage_base']) * sc['employer_social_security_rate']
    er_med = salary * sc['employer_medicare_rate']
    futa = min(salary, sc['futa_wage_base']) * sc['futa_net_rate']
    employer = er_ss + er_med + futa
    k1 = profit - salary - employer - extra_costs
    emp = payroll_tax(salary, filing, False)
    agi = salary + k1
    std = RULES['standard_deduction'][filing]
    before_qbi = max(0.0, agi - std)
    qbi_ded = qbi_deduction(max(0.0, k1), before_qbi, filing, w2_wages=salary)
    taxable = max(0.0, before_qbi - qbi_ded)
    income_tax = bracket_tax(taxable, RULES['federal_brackets'][filing])
    payroll_total = emp['total'] + er_ss + er_med + futa
    sc_total = payroll_total + income_tax
    q = RULES['qbi_deduction']
    return {
        'filing': filing,
        'profit': _r(profit),
        'salary': _r(salary),
        'extra_costs': _r(extra_costs),
        'sole_prop': sp,
        'sole_prop_total': _r(sp_total),
        'employer_ss': _r(er_ss),
        'employer_medicare': _r(er_med),
        'futa': _r(futa),
        'employee_fica': {k: _r(v) for k, v in emp.items()},
        'payroll_total': _r(payroll_total),
        'k1': _r(k1),
        'agi': _r(agi),
        'standard_deduction': _r(std),
        'before_qbi': _r(before_qbi),
        'qbi_deduction': _r(qbi_ded),
        'taxable_income': _r(taxable),
        'income_tax': _r(income_tax),
        's_corp_total': _r(sc_total),
        's_corp_total_with_costs': _r(sc_total + extra_costs),
        'savings': _r(sp_total - sc_total - extra_costs),
        'above_qbi_threshold': max(sp['taxable_income'] + sp['qbi_deduction'], before_qbi) > q['threshold'][filing],
    }


# ---------------------------------------------------------------------------
# Paycheck (withholding) engine. Not the year's tax: what the employer takes
# out of each check. IRS Pub. 15-T (2026) Worksheet 1A, Annual Percentage
# Method tables, Form W-4 2020 or later; FICA per Pub. 15 (2026).

PAY_FREQUENCIES = ('weekly', 'biweekly', 'semimonthly', 'monthly')


def _year_rules(year):
    """Rules file for a payroll year: 2026 (final) or 2027 (rules_2027.json;
    Pub. 15-T 2027 is a draft until marked final there)."""
    if int(year) == 2027:
        return RULES_2027
    if int(year) == 2026:
        return RULES
    raise ValueError(f'no payroll rules for {year}')


def withholding_per_period(taxable_wages, frequency='biweekly', filing='single',
                           step2=False, step3=0.0, step4a=0.0, step4b=0.0, step4c=0.0,
                           year=2026):
    """Pub. 15-T Worksheet 1A for one pay period. taxable_wages = wages this
    period after pre-tax deductions that are exempt from income tax withholding.
    year=2027 uses the 2027 tables in rules_2027.json."""
    w = _year_rules(year)['withholding_pub15t']
    periods = w['pay_periods'][frequency]
    line_1c = max(0.0, taxable_wages) * periods
    line_1e = line_1c + max(0.0, step4a)
    line_1g = 0.0 if step2 else w['step1g_adjustment'][filing]
    line_1h = max(0.0, step4b) + line_1g
    line_1i = max(0.0, line_1e - line_1h)
    table = w['step2_checkbox' if step2 else 'standard'][filing]
    row = [r for r in table if line_1i >= r[0]][-1]
    line_2g = row[1] + (line_1i - row[0]) * row[2]
    line_2h = line_2g / periods
    line_3b = max(0.0, step3) / periods
    line_3c = max(0.0, line_2h - line_3b)
    line_4b = line_3c + max(0.0, step4c)
    return {'periods': periods, 'annual_wages': _r(line_1c), 'line_1g': line_1g,
            'adjusted_annual_wage': _r(line_1i), 'row_at_least': row[0],
            'row_base': row[1], 'row_rate': row[2], 'annual_tentative': _r(line_2g),
            'tentative': _r(line_2h), 'credits_per_period': _r(line_3b),
            'withholding': _r(line_4b)}


def _ca_column(filing, allowances):
    """EDD Method B Tables 1 and 3 column for a federal-style filing key."""
    if filing == 'married':
        return 'married_2' if allowances >= 2 else 'married_01'
    return 'hoh' if filing == 'hoh' else 'single'


def _per_allowance_row(rows, n):
    """EDD Tables 2 and 4: rows for 0/1..10; above 10, one-allowance amount x n."""
    return rows[n] if n < len(rows) else rows[1] * n


def _indiana_county_rule():
    """Indiana county_tax block from data/states.json (92 county rates, DN #1)."""
    global _IN_COUNTY
    if _IN_COUNTY is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'states.json')
        with open(path, encoding='utf-8') as f:
            st = next(s for s in json.load(f)['states'] if s['slug'] == 'indiana')
        _IN_COUNTY = st['county_tax']
    return _IN_COUNTY


_IN_COUNTY = None


def nyc_withholding(wages, frequency, col, allowances, rule):
    """NYS-50-T-NYC (1/26) Method II: wages - (Table B deduction + allowances
    x Table C) = net wages; row of the pay-period table: (net - over) x rate,
    rounded to the cent (as in the p. 27 examples), + add."""
    allow = rule['table_b_deduction'][frequency][col] + allowances * rule['table_c_exemption'][frequency]
    net = max(0.0, wages - allow)
    rows = rule['rate_tables'][frequency]
    row = [r for r in rows if net > r[0] or r[0] == 0][-1]
    step = _r((net - row[0]) * row[1] + 1e-9)  # half-cents round up (p. 27: 95.625 -> 95.63)
    return {'table_a': _r(allow), 'net': _r(net), 'row_over': row[0], 'row_rate': row[1],
            'row_plus': row[2], 'step3': _r(net - row[0]), 'step4': step,
            'withholding': _r(step + row[2])}


def state_withholding(slug, wages, frequency='biweekly', filing='single',
                      allowances=0, extra_allowances=0, both_working=False, county=None,
                      year=2026, elected_rate=None, allowance_amount=None,
                      federal_wh=0.0):
    """State income tax withheld from one paycheck (rules_2026.json
    state_withholding). wages = this check's wages after pre-tax 401(k) and
    section 125 health. Returns None for states without a withholding rule.
    California: EDD 2026 Method B. Illinois: IL-700-T 2026 formula.
    North Carolina: NC-30 2026 percentage method. Georgia: 2026 Employer's
    Tax Guide percentage method (allowances = dependents; both_working picks
    Table E column 3 for married filing jointly). Virginia: withholding guide
    formula (allowances = VA-4 exemptions E1, extra_allowances = 65/blind E2).
    Missouri: Form 4282 formula (no allowances; both_working = spouse works).
    New York: NYS-50-T-NYS Method II (allowances = IT-2104 line 1).
    New Jersey: NJ-WT percentage method, Rate A/B (allowances = NJ-W4 allowances).
    Michigan: Form 446 4.25% after MI-W4 exemptions (allowances).
    Indiana: Departmental Notice #1 (allowances = WH-4 line 5 personal
    exemptions, extra_allowances = lines 6-7 dependent exemptions; county =
    data/states.json county_tax slug). Kentucky: 2026 Withholding Formula
    (no allowances). Kansas: KW-100 percentage method (allowances = K-4
    dependents). Hawaii: Booklet A annualized method (allowances = HW-4).
    Connecticut: TPG-211 2026 tables (CT-W4 code from filing status;
    both_working = married with a working spouse, Code A).
    Mississippi: DOR 2026 computer payroll formula (allowances = 89-350
    dependents, extra_allowances = age 65/blind boxes, both_working).
    North Dakota: 2026 booklet Section 2 annual method (W-4 status, no
    allowances). Rhode Island: 2026 percentage method (allowances = RI W-4
    exemptions). Alabama: yearly formula with federal withholding subtracted
    (federal_wh = this check's federal withholding; allowances = dependents). Iowa: 2026 formula (allowance_amount = IA W-4 dollars;
    both_working = married, spouse has earned income). Arizona: Form A-4 elected % of wages (elected_rate, default
    2.0%). Maryland: 2026 Withholding Guide percentage method, state +
    local (allowances = MW507 exemptions, county = rules counties key).
    Ohio: percentage method from Aug. 1, 2026 (allowances = IT-4
    exemptions). Oregon: 150-206-436 (Rev. 12-31-25) yearly formula with
    federal withholding subtracted (federal_wh = this check's federal
    withholding; allowances = OR-W-4 allowances). year=2027 uses rules_2027.json state_withholding (California
    EDD 2027 Method B, Missouri, New York, Connecticut (TPG-211 2027 = 2026 tables), Rhode Island (2027 booklet, new 6.99% band); South Carolina WH-1603F 2027 formula
    (2027 only: allowances = SC W-4 allowances, filing status unused));
    other states return None for 2027."""
    rule = _year_rules(year).get('state_withholding', {}).get(slug)
    if not rule:
        return None
    wages = max(0.0, wages)
    allowances = max(0, int(allowances))
    extra_allowances = max(0, int(extra_allowances))
    periods = RULES['withholding_pub15t']['pay_periods'][frequency]
    if rule['method'] == 'nc_percentage':
        # NC-30 2026 percentage method: wages - per-period standard deduction
        # - allowances x per-period allowance, x 4.09%, rounded to the dollar.
        col = 'hoh' if filing == 'hoh' else 'single_married'
        std = rule['standard_deduction'][col][frequency]
        allow = allowances * rule['allowance'][frequency]
        net = max(0.0, wages - std - allow)
        return {'method': 'nc_percentage', 'wages': _r(wages), 'periods': periods,
                'column': col, 'standard_deduction': std, 'allowance_each': rule['allowance'][frequency],
                'allowance_total': _r(allow), 'net': _r(net), 'rate': rule['rate'],
                'exact': _r(net * rule['rate']),
                'withholding': float(math.floor(net * rule['rate'] + 0.5))}
    if rule['method'] == 'ga_percentage':
        # GA 2026 Employer's Tax Guide p.51: wages - Table E standard deduction
        # - dependents x Table E column 4, x 4.99% (guide example rounds to cents).
        if filing == 'married':
            col = 'mfs_or_both_working' if both_working else 'mfj_one_working'
        else:
            col = 'single_hoh'
        std = rule['standard_deduction'][col][frequency]
        dep = allowances * rule['dependent'][frequency]
        net = max(0.0, wages - std - dep)
        return {'method': 'ga_percentage', 'wages': _r(wages), 'periods': periods,
                'column': col, 'standard_deduction': std, 'dependent_each': rule['dependent'][frequency],
                'dependent_total': _r(dep), 'net': _r(net), 'rate': rule['rate'],
                'withholding': _r(net * rule['rate'])}
    if rule['method'] == 'va_formula':
        # VA withholding guide p.22: T = G x P - (8,750 + E1 x 930 + E2 x 800);
        # yearly tax W from the 2/3/5/5.75% table (rounded to the dollar, as the
        # guide's own example does); W / P per check. T below zero -> $0.
        annual = wages * periods
        ex = allowances * rule['exemption'] + extra_allowances * rule['exemption_65_blind']
        taxable = max(0.0, annual - rule['standard_deduction'] - ex)
        row = [b for b in rule['brackets'] if taxable > b[0] or b[0] == 0][-1]
        exact = row[2] + (taxable - row[0]) * row[1]
        annual_tax = float(math.floor(exact + 0.5)) if rule.get('round_annual_to_dollar') else exact
        return {'method': 'va_formula', 'wages': _r(wages), 'periods': periods,
                'annual_wages': _r(annual), 'standard_deduction': rule['standard_deduction'],
                'exemption_each': rule['exemption'], 'exemption_65_each': rule['exemption_65_blind'],
                'exemption_total': _r(ex), 'taxable': _r(taxable), 'row_over': row[0],
                'row_rate': row[1], 'row_plus': row[2], 'annual_exact': _r(exact),
                'annual_tax': _r(annual_tax), 'withholding': _r(annual_tax / periods)}
    if rule['method'] == 'mo_formula':
        # MO Form 4282 (2026) formula: yearly wages - standard deduction for the
        # MO W-4 status, 2026 rate table, / periods, rounded to the dollar.
        if filing == 'married':
            col = 'spouse_works' if both_working else 'spouse_not_working'
        else:
            col = 'hoh' if filing == 'hoh' else 'single'
        annual = wages * periods
        std = rule['standard_deduction'][col]
        taxable = max(0.0, annual - std)
        bands, annual_tax = [], 0.0
        br = rule['brackets']
        for i, (lo, rate) in enumerate(br):
            hi = br[i + 1][0] if i + 1 < len(br) else None
            if taxable <= lo:
                break
            amt = (min(taxable, hi) if hi is not None else taxable) - lo
            bands.append({'over': lo, 'upto': hi, 'rate': rate, 'amount': _r(amt), 'tax': _r(amt * rate)})
            annual_tax += amt * rate
        exact = annual_tax / periods
        return {'method': 'mo_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'annual_wages': _r(annual), 'standard_deduction': std, 'taxable': _r(taxable),
                'bands': bands, 'annual_tax': _r(annual_tax), 'exact': _r(exact),
                'withholding': float(math.floor(exact + 0.5))}
    if rule['method'] == 'wi_formula':
        # WI Pub. W-166 alternate formula: yearly wages - sliding deduction
        # (single or married) - $400 x WT-4 exemptions, withholding rate
        # schedule, / periods (to the cent, as the guide's examples are).
        col = 'married' if filing == 'married' else 'single'
        d = rule['deduction'][col]
        annual = wages * periods
        ded = min(d['max'], max(0.0, d['max'] - d['rate'] * (annual - d['start'])))
        ex = allowances * rule['exemption']
        net = max(0.0, annual - ded - ex)
        row = [b for b in rule['brackets'] if net > b[0] or b[0] == 0][-1]
        annual_tax = row[2] + (net - row[0]) * row[1]
        return {'method': 'wi_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'annual_wages': _r(annual), 'deduction': _r(ded), 'deduction_max': d['max'],
                'deduction_start': d['start'], 'deduction_rate': d['rate'],
                'exemption_each': rule['exemption'], 'exemption_total': _r(ex), 'net': _r(net),
                'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'annual_tax': _r(annual_tax), 'withholding': _r(annual_tax / periods)}
    if rule['method'] == 'ut_formula':
        # UT Pub. 14 schedule (lines 1-7): wages x 4.45% minus (base allowance
        # - 1.3% of wages over the phase-out start, not below 0), not below 0;
        # rounded to the dollar (matches the guide's example and its tables).
        col = 'married' if filing == 'married' else 'single'
        line2 = wages * rule['rate']
        base = rule['base_allowance'][frequency][col]
        start = rule['phaseout_start'][frequency][col]
        line4 = max(0.0, wages - start)
        line5 = line4 * rule['phaseout_rate']
        line6 = max(0.0, base - line5)
        exact = max(0.0, line2 - line6)
        return {'method': 'ut_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'rate': rule['rate'], 'line2': _r(line2), 'base_allowance': base,
                'phaseout_start': start, 'phaseout_rate': rule['phaseout_rate'],
                'line4': _r(line4), 'line5': _r(line5), 'line6': _r(line6), 'exact': _r(exact),
                'withholding': float(math.floor(exact + 0.5))}
    if rule['method'] == 'pa_flat':
        # 61 Pa. Code 113.3(a)(1)(i): compensation x 3.07%, no allowances.
        # Caller passes wages with 401(k) deferrals added back (taxes_401k).
        return {'method': 'pa_flat', 'wages': _r(wages), 'periods': periods,
                'rate': rule['rate'], 'withholding': _r(wages * rule['rate'])}
    if rule['method'] == 'ny_exact':
        # NYS-50-T-NYS (1/26) Method II: wages - Table A (deduction + IT-2104
        # line 1 allowances; over 10 adds Table C per allowance) = net wages;
        # row of the pay-period table: (net - over) x rate + plus, to the cent.
        col = 'married' if filing == 'married' else 'single'
        ta = rule['table_a'][frequency][col]
        if allowances <= 10:
            allow = ta[allowances]
        else:
            allow = ta[0] + allowances * rule['exemption_value'][frequency]
        net = max(0.0, wages - allow)
        rows = rule['rate_tables'][col][frequency]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        out = {'method': 'ny_exact', 'wages': _r(wages), 'periods': periods, 'column': col,
               'table_a': _r(allow), 'net': _r(net), 'row_over': row[0], 'row_rate': row[1],
               'row_plus': row[2], 'step3': _r(net - row[0]),
               'step4': _r((net - row[0]) * row[1]),
               'method_iii': net >= rule['method_iii_start'][col][frequency],
               'withholding': _r((net - row[0]) * row[1] + row[2])}
        if county == 'nyc':  # New York City resident: NYS-50-T-NYC (1/26) Method II
            city = nyc_withholding(wages, frequency, col, allowances, rule['nyc'])
            out.update(city=city, state_tax=out['withholding'], city_tax=city['withholding'],
                       withholding=_r(out['withholding'] + city['withholding']))
        return out
    if rule['method'] == 'ma_formula':
        # Circular M (Rev. 12/25) percentage method. Step 1 FICA subtraction,
        # capped at $2,000 a year: min(7.65% of wages, $2,000 / periods), the
        # way DOR's wage-bracket tables are built (matches every cell checked).
        # Step 2 exemptions at the annual amounts ($4,400; $1,000 x n + $3,400).
        # Steps 3-5: x periods, 5% (9% over the surtax line), / periods.
        # Steps 6-7: head of household and blind amounts off the tax
        # (extra_allowances = blind persons). No withholding under the floor.
        fica = min(wages * rule['fica_rate_for_subtraction'], rule['fica_subtraction_cap'] / periods)
        ex = rule['exemption_annual']
        exempt = 0 if allowances == 0 else ex['first'] + (allowances - 1) * ex['each_additional']
        annual = max(0.0, (wages - fica) * periods - exempt)
        thr = rule['surtax_threshold']
        annual_tax = min(annual, thr) * rule['rate'] + max(0.0, annual - thr) * rule['surtax_rate']
        per = annual_tax / periods
        hoh = rule['hoh_credit'][frequency] if filing == 'hoh' else 0.0
        blind = extra_allowances * rule['blind_credit'][frequency]
        below = allowances >= 1 and wages < rule['no_withholding_below'][frequency]
        wh = 0.0 if below else max(0.0, _r(per) - hoh - blind)
        return {'method': 'ma_formula', 'wages': _r(wages), 'periods': periods,
                'fica_sub': _r(fica), 'exemption_annual': exempt, 'annual_wages': _r(annual),
                'annual_tax': _r(annual_tax), 'surtax': annual > thr, 'per_check': _r(per),
                'hoh_credit': hoh, 'blind_credit': _r(blind), 'below_floor': below,
                'floor': rule['no_withholding_below'][frequency], 'withholding': _r(wh)}
    if rule['method'] == 'mi_flat':
        # Form 446 (2026): 4.25% of compensation after the personal and
        # dependency exemption allowance ($5,900 each, split over the year's checks).
        ex_each = rule['exemption'] / periods
        ex = allowances * ex_each
        net = max(0.0, wages - ex)
        return {'method': 'mi_flat', 'wages': _r(wages), 'periods': periods,
                'exemption_each': _r(ex_each), 'exemption_total': _r(ex), 'net': _r(net),
                'rate': rule['rate'], 'withholding': _r(net * rule['rate'])}
    if rule['method'] == 'mn_formula':
        # MN 2026 withholding booklet p. 34: wages x periods - W-4MN allowances
        # x $5,300; single (also head of household) or married annual chart;
        # / periods, rounded to the dollar (as the booklet's wage tables are).
        col = 'married' if filing == 'married' else 'single'
        annual = wages * periods
        allow = allowances * rule['allowance']
        net = max(0.0, annual - allow)
        rows = rule['annual_tables'][col]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        annual_tax = row[2] + (net - row[0]) * row[1]
        exact = annual_tax / periods
        return {'method': 'mn_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'annual_wages': _r(annual), 'allowance_each': rule['allowance'],
                'allowance_total': _r(allow), 'net': _r(net), 'row_over': row[0],
                'row_rate': row[1], 'row_plus': row[2], 'annual_tax': _r(annual_tax),
                'exact': _r(exact), 'withholding': float(math.floor(_r(exact) + 0.5))}
    if rule['method'] == 'ok_percentage':
        # Packet OW-2 (2026) percentage method: wages - OK-W-4 allowances x
        # per-period allowance; single (also head of household) or married
        # table: base + rate x (net - row start); rounded to the whole dollar.
        col = 'married' if filing == 'married' else 'single'
        allow = _r(allowances * rule['allowance'][frequency])
        net = max(0.0, wages - allow)
        rows = rule['rate_tables'][col][frequency]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        exact = row[2] + (net - row[0]) * row[1]
        return {'method': 'ok_percentage', 'wages': _r(wages), 'periods': periods, 'column': col,
                'allowance_each': rule['allowance'][frequency], 'allowance_total': allow,
                'net': _r(net), 'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'exact': _r(exact), 'withholding': float(math.floor(_r(exact) + 0.5))}
    if rule['method'] == 'mt_percentage':
        # MT Employer Guide (V4 Nov 2025) 2026 percentage method, per pay
        # period: W = A + B x (G - C) from the MW-4 status table; no allowances
        # (the federal standard deduction is built into C). Single table also
        # for married filing separately and married with both spouses working.
        # Rounded to the nearest dollar, as the guide's two examples are.
        if filing == 'married' and not both_working:
            col = 'married'
        else:
            col = 'hoh' if filing == 'hoh' else 'single'
        rows = rule['rate_tables'][col][frequency]
        row = [r for r in rows if wages >= r[0] or r[0] == 0][-1]
        exact = row[2] + (wages - row[0]) * row[1] if wages > row[0] else 0.0
        return {'method': 'mt_percentage', 'wages': _r(wages), 'periods': periods, 'column': col,
                'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'zero_up_to': rows[1][0], 'exact': _r(exact),
                'withholding': float(math.floor(_r(exact) + 0.5))}
    if rule['method'] == 'nm_percentage':
        # FYI-104 (Rev. 11/2025, wages paid on/after Jan 1, 2026): per-period
        # tables = annual Table 7 / periods (row starts to the dollar, base
        # amounts to the cent; this reproduces printed Table 1); base + rate x
        # (wages - row start), to the cent. Status from the federal W-4.
        col = filing if filing in ('single', 'married', 'hoh') else 'single'
        rows = [[int(math.floor(o / periods + 0.5)), rate, _r(base / periods)]
                for o, rate, base in rule['annual_tables'][col]]
        row = [r for r in rows if wages > r[0] or r[0] == 0][-1]
        exact = row[2] + (wages - row[0]) * row[1] if wages > row[0] else 0.0
        return {'method': 'nm_percentage', 'wages': _r(wages), 'periods': periods, 'column': col,
                'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'zero_up_to': rows[1][0], 'withholding': _r(exact)}
    if rule['method'] == 'wv_percentage':
        # IT-100.2A (March 2026, SB 392 rates): wages - $2,000/yr per IT-104
        # exemption (per-period amounts as printed); two earner/two jobs table
        # by default, optional one earner/one job table when IT-104 line 5 is
        # checked (passed as both_working=True here); base + rate x excess;
        # rounded to the nearest dollar (Tax Division help page, Method II).
        col = 'one_earner' if both_working else 'two_earner'
        ex = _r(allowances * rule['exemption'][frequency])
        net = max(0.0, wages - ex)
        rows = rule['rate_tables'][col][frequency]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        exact = row[2] + (net - row[0]) * row[1]
        return {'method': 'wv_percentage', 'wages': _r(wages), 'periods': periods, 'column': col,
                'exemption_each': rule['exemption'][frequency], 'exemption_total': ex,
                'net': _r(net), 'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'exact': _r(exact), 'withholding': float(math.floor(_r(exact) + 0.5))}
    if rule['method'] == 'de_formula':
        # DE Employer's Guide sec. 17 (annualized wages): wages x periods -
        # standard deduction ($6,500 married filing jointly, else $3,250);
        # tax table; - $110 x allowances (not below $0); / periods, to the cent.
        col = 'married' if filing == 'married' else 'single'
        annual = wages * periods
        std = rule['standard_deduction'][col]
        taxable = max(0.0, annual - std)
        row = [b for b in rule['brackets'] if taxable > b[0] or b[0] == 0][-1]
        tax = row[2] + (taxable - row[0]) * row[1]
        credit = allowances * rule['personal_credit']
        annual_tax = max(0.0, tax - credit)
        return {'method': 'de_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'annual_wages': _r(annual), 'standard_deduction': std, 'taxable': _r(taxable),
                'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2], 'tax': _r(tax),
                'credit_each': rule['personal_credit'], 'credit': _r(credit),
                'annual_tax': _r(annual_tax),
                'withholding': math.floor(_r(annual_tax) / periods * 100 + 0.5) / 100}
    if rule['method'] == 'ks_percentage':
        # KW-100 percentage method: wages - (single/joint exemption + $2,320
        # head of household + $2,320 x dependents) / periods (guide's per-period
        # amounts, to the cent); single (also HOH) or married table; rounded to
        # the dollar (as the guide's example: $41.44 -> $41).
        col = 'married' if filing == 'married' else 'single'
        ex = rule['exemption']
        base = ex['married'] if col == 'married' else ex['single']
        hoh = ex['hoh_extra'] if filing == 'hoh' else 0
        personal = _r((base + hoh) / periods)
        dependent = _r(allowances * ex['dependent'] / periods)
        net = max(0.0, wages - personal - dependent)
        rows = rule['rate_tables'][col][frequency]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        exact = row[2] + (net - row[0]) * row[1]
        return {'method': 'ks_percentage', 'wages': _r(wages), 'periods': periods, 'column': col,
                'personal_total': personal, 'hoh': filing == 'hoh',
                'dependent_each': _r(ex['dependent'] / periods), 'dependent_total': dependent,
                'net': _r(net), 'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'exact': _r(exact), 'withholding': float(math.floor(_r(exact) + 0.5))}
    if rule['method'] == 'ct_tpg211':
        # TPG-211 (Rev. 12/25) steps 1-13: annualize; Table A exemption by
        # CT-W4 code; Table B tax on the rest; + Table C add-back + Table D
        # recapture (both by annualized salary); x (1 - Table E credit);
        # / periods (no rounding step; we keep cents). Codes: single F, HOH B,
        # married C, married with a working spouse A.
        key = 'married_both_working' if filing == 'married' and both_working else filing
        code = rule['codes'].get(key, 'F')

        def look(rows, x):
            return next(v for up, v in rows if up is None or x <= up)
        annual = wages * periods
        exemption = look(rule['table_a_exemption'][code], annual)
        taxable = max(0.0, annual - exemption)
        group_b = 'ADF' if code in ('A', 'D', 'F') else code
        group_c = 'AD' if code in ('A', 'D') else code
        initial = addback = recapture = credit = 0.0
        if taxable > 0:
            row = [r for r in rule['table_b_initial_tax'][group_b] if taxable > r[0] or r[0] == 0][-1]
            initial = row[1] + (taxable - row[0]) * row[2]
            addback = look(rule['table_c_phaseout_addback'][group_c], annual)
            recapture = look(rule['table_d_recapture'][group_b], annual)
            credit = look(rule['table_e_credit'][code], annual)
        total = initial + addback + recapture
        annual_tax = total * (1 - credit)
        return {'method': 'ct_tpg211', 'wages': _r(wages), 'periods': periods, 'code': code,
                'annual_wages': _r(annual), 'exemption': exemption, 'taxable': _r(taxable),
                'initial_tax': _r(initial), 'addback': addback, 'recapture': recapture,
                'total': _r(total), 'credit': credit, 'annual_tax': _r(annual_tax),
                'withholding': _r(annual_tax / periods)}
    if rule['method'] == 'ms_formula':
        # MS DOR computer payroll formula (periods in 2026): wages x periods -
        # (Form 89-350 exemptions + standard deduction); 4% over $10,000;
        # / periods, rounded to whole dollars. both_working = married, spouse
        # employed ($2,300 deduction; we assume a $6,000 exemption split).
        if filing == 'married':
            col = 'married_both_working' if both_working else 'married'
        else:
            col = filing if filing in ('single', 'hoh') else 'single'
        annual = wages * periods
        std = rule['standard_deduction'][col]
        ex = rule['exemption'][col] + allowances * rule['dependent'] + extra_allowances * rule['age_blind']
        ti = max(0.0, annual - ex - std)
        annual_tax = max(0.0, ti - rule['zero_band']) * rule['rate']
        exact = annual_tax / periods
        return {'method': 'ms_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'annual_wages': _r(annual), 'standard_deduction': std,
                'base_exemption': rule['exemption'][col], 'exemption_total': ex, 'taxable': _r(ti),
                'zero_band': rule['zero_band'], 'rate': rule['rate'], 'annual_tax': _r(annual_tax),
                'exact': _r(exact), 'withholding': float(math.floor(_r(exact) + 0.5))}
    if rule['method'] == 'hi_annual':
        # Booklet A (2026) annualized method p. 20: wages x periods - HW-4
        # allowances x $1,144 - $4,350 extra lump sum; single (also unmarried
        # head of household) or married annual table; / periods, to the cent
        # (the booklet's example: $497.99 / 52 = $9.58).
        col = 'married' if filing == 'married' else 'single'
        annual = wages * periods
        allow = allowances * rule['allowance']
        net = max(0.0, annual - allow - rule['extra_lump_sum'])
        rows = rule['annual_tables'][col]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        annual_tax = row[2] + (net - row[0]) * row[1] if net > 0 else 0.0
        return {'method': 'hi_annual', 'wages': _r(wages), 'periods': periods, 'column': col,
                'annual_wages': _r(annual), 'allowance_each': rule['allowance'],
                'allowance_total': _r(allow), 'extra_lump_sum': rule['extra_lump_sum'],
                'net': _r(net), 'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'annual_tax': _r(annual_tax), 'withholding': _r(annual_tax / periods)}
    if rule['method'] == 'nd_annual':
        # ND 2026 withholding booklet, Section 2 (Forms W-4 2020+): wages x
        # periods, annual table for the W-4 Step 1(c) status, / periods,
        # rounded to the nearest dollar. No allowances.
        col = filing if filing in ('single', 'married', 'hoh') else 'single'
        rows = rule['annual_tables'][col]
        annual = wages * periods
        row = [r for r in rows if annual > r[0] or r[0] == 0][-1]
        annual_tax = row[2] + (annual - row[0]) * row[1] if annual > row[0] else 0.0
        exact = annual_tax / periods
        return {'method': 'nd_annual', 'wages': _r(wages), 'periods': periods, 'column': col,
                'annual_wages': _r(annual), 'row_over': row[0], 'row_rate': row[1],
                'row_plus': row[2], 'zero_up_to': rows[1][0], 'annual_tax': _r(annual_tax),
                'exact': _r(exact), 'withholding': float(math.floor(_r(exact) + 0.5))}
    if rule['method'] == 'ri_percentage':
        # RI 2026/2027 withholding booklet (2027 adds a 6.99% band), percentage method: wages - RI W-4
        # exemptions x per-period amount (none if yearly wages > $290,800),
        # one table for all filing statuses, base + rate x excess, to the cent.
        each = rule['exemption'][frequency]
        phased_out = wages * periods > rule['exemption_phaseout_wages']
        allow = 0.0 if phased_out else allowances * each
        net = max(0.0, wages - allow)
        rows = rule['rate_tables'][frequency]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        exact = row[2] + (net - row[0]) * row[1]
        return {'method': 'ri_percentage', 'wages': _r(wages), 'periods': periods,
                'exemption_each': each, 'exemption_total': _r(allow), 'phased_out': phased_out,
                'net': _r(net), 'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'withholding': _r(exact)}
    if rule['method'] == 'or_formula':
        # Oregon 150-206-436 (Rev. 12-31-25) yearly formula: BASE = wages -
        # federal tax withheld (capped at $8,750, phased out from $125k single /
        # $250k married) - standard deduction; WH = plus + (BASE - minus) x rate
        # - $263 x allowances (none over $100k single / $200k married); not
        # below $0; / periods. Column: married, or single with 3+ allowances,
        # uses the married formula; head of household = single (FAQ 2).
        status = 'married' if filing == 'married' else 'single'
        col = 'married' if (status == 'married' or allowances >= 3) else 'single'
        annual = wages * periods
        cap = rule['federal_subtraction_max']
        if annual >= rule['high_wage_threshold']:
            for lim, amt in rule['federal_subtraction_phase_out'][status]:
                if annual >= lim:
                    cap = amt
        fed_annual = max(0.0, federal_wh) * periods
        fed = min(fed_annual, cap)
        std = rule['standard_deduction'][col]
        base = max(0.0, annual - fed - std)
        high = annual >= rule['high_wage_threshold']
        rows = rule['brackets_high' if high else 'brackets_low'][col]
        row = [r for r in rows if base >= r[0]][-1]
        tax = row[2] + (base - row[3]) * row[1]
        allow_used = 0 if annual > rule['allowances_zero_over'][status] else allowances
        credit = allow_used * rule['allowance_credit']
        annual_tax = max(0.0, tax - credit)
        return {'method': 'or_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'status': status, 'annual_wages': _r(annual), 'high': high,
                'federal_annual': _r(fed_annual), 'federal_cap': cap, 'federal_subtracted': _r(fed),
                'standard_deduction': std, 'base': _r(base), 'row_over': row[0],
                'row_rate': row[1], 'row_plus': row[2], 'row_minus': row[3],
                'excess': _r(base - row[3]), 'excess_tax': _r((base - row[3]) * row[1]),
                'tax': _r(tax), 'allowances_used': allow_used,
                'credit_each': rule['allowance_credit'], 'credit': _r(credit),
                'annual_tax': _r(annual_tax),
                'withholding': _r(annual_tax / periods + 1e-9)}
    if rule['method'] == 'al_formula':
        # Alabama booklet (rev. Jan 2026) formula: yearly gross - standard
        # deduction (status, income steps) - yearly federal withholding
        # (federal_wh this check x periods) - personal exemption - dependents;
        # 2% / 4% / 5%; / periods, to the cent. allowances = dependents.
        st = 'M' if filing == 'married' else ('H' if filing == 'hoh' else 'S')
        gi = wages * periods
        sd = rule['standard_deduction'][st]
        if gi < sd['start']:
            std = sd['max']
        else:
            steps = int((gi - sd['start']) // sd['step']) + 1
            std = max(sd['min'], sd['max'] - steps * sd['cut'])
        fed = max(0.0, federal_wh) * periods
        pers = rule['personal_exemption'][st]
        per_dep = next(v for lim, v in rule['dependent_exemption'] if lim is None or gi <= lim)
        deps = allowances * per_dep
        taxable = max(0.0, gi - std - fed - pers - deps)
        rows = rule['brackets'][st]
        tax = 0.0
        for i, (lo, rate) in enumerate(rows):
            hi = rows[i + 1][0] if i + 1 < len(rows) else float('inf')
            if taxable > lo:
                tax += (min(taxable, hi) - lo) * rate
        return {'method': 'al_formula', 'wages': _r(wages), 'periods': periods, 'status': st,
                'gross_annual': _r(gi), 'standard_deduction': std, 'federal_annual': _r(fed),
                'personal_exemption': pers, 'dependents': allowances, 'dependent_each': per_dep,
                'dependent_total': deps, 'taxable': _r(taxable), 'annual_tax': _r(tax),
                'withholding': _r(tax / periods + 1e-9)}
    if rule['method'] == 'ia_formula':
        # Iowa 2026 formula, per pay period: T1 = wages - deduction (column
        # A/B/C by status); T2 = T1 x 3.8% (cents); T3 = T2 - W / P (cents).
        # W = IA W-4 total allowance amount in dollars (allowance_amount), or
        # allowances x $40 (older forms).
        col = 'B' if filing == 'hoh' else ('C' if filing == 'married' and not both_working else 'A')
        d = rule['deduction'][col][frequency]
        w = allowance_amount if allowance_amount is not None else allowances * rule['allowance_old_form_each']
        w = max(0.0, float(w))
        t1 = max(0.0, wages - d)
        t2 = _r(t1 * rule['rate'] + 1e-9)
        per = _r(w / periods + 1e-9)
        return {'method': 'ia_formula', 'wages': _r(wages), 'periods': periods, 'column': col,
                'deduction': d, 't1': _r(t1), 'rate': rule['rate'], 't2': t2,
                'allowance_amount': w, 'allowance_per_period': per,
                'withholding': max(0.0, _r(t2 - per))}
    if rule['method'] == 'az_elected':
        # Arizona: Form A-4 elected percentage x gross taxable wages (federal
        # 3401 wages); 2.0% when no A-4 is on file.
        rate = elected_rate if elected_rate in rule['rates'] else rule['default_rate']
        return {'method': 'az_elected', 'wages': _r(wages), 'periods': periods,
                'rate': rate, 'withholding': _r(wages * rate + 1e-9)}
    if rule['method'] == 'md_percentage':
        # 2026 Maryland Withholding Guide percentage method: wages - standard
        # deduction - MW507 exemptions (per-period amounts), x periods = yearly
        # taxable wages; table = state rate + local table rate on every row
        # (local rate rounded up to the next table rate, as the guide says);
        # yearly tax / periods, to the cent. No withholding under $5,000 a year.
        c = county if county in rule['counties'] else rule['default_county']
        local = rule['counties'][c]['rate']
        table_local = min(t for t in rule['table_local_rates'] if t >= local - 1e-9)
        std = rule['standard_deduction'][frequency]
        each = rule['exemption'][frequency]
        out = {'method': 'md_percentage', 'wages': _r(wages), 'periods': periods,
               'county': c, 'county_label': rule['counties'][c]['name'], 'local_rate': local,
               'table_local_rate': table_local, 'standard_deduction': std,
               'exemption_each': each, 'exemption_total': _r(allowances * each),
               'threshold': rule['no_withholding_under'][frequency]}
        if wages < rule['no_withholding_under'][frequency]:
            out.update({'exempt': True, 'net': 0.0, 'annual_taxable': 0.0, 'annual_tax': 0.0,
                        'state_tax': 0.0, 'county_tax': 0.0, 'withholding': 0.0})
            return out
        net = max(0.0, wages - std - allowances * each)
        annual = net * periods
        rows = rule['state_rates']['married' if filing in ('married', 'hoh') else 'single']
        state_annual, local_annual = 0.0, annual * table_local
        for i, (lo, rate) in enumerate(rows):
            hi = rows[i + 1][0] if i + 1 < len(rows) else float('inf')
            if annual > lo:
                state_annual += (min(annual, hi) - lo) * rate
        top = [r for r in rows if annual > r[0] or r[0] == 0][-1]
        state_tax = _r(state_annual / periods)
        county_tax = _r(local_annual / periods)
        out.update({'exempt': False, 'net': _r(net), 'annual_taxable': _r(annual),
                    'row_rate': top[1] + table_local, 'state_annual': _r(state_annual),
                    'local_annual': _r(local_annual), 'annual_tax': _r(state_annual + local_annual),
                    'state_tax': state_tax, 'county_tax': county_tax,
                    'withholding': _r((state_annual + local_annual) / periods)})
        return out
    if rule['method'] == 'oh_percentage':
        # Ohio percentage method (Rev. 07/26, wages paid from Aug. 1, 2026):
        # wages - IT-4 exemptions x per-period amount; row plus + rate x
        # (taxable - row start), to the cent. Filing status is not used.
        each = rule['exemption'][frequency]
        allow = allowances * each
        net = max(0.0, wages - allow)
        rows = rule['rate_tables'][frequency]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        return {'method': 'oh_percentage', 'wages': _r(wages), 'periods': periods,
                'exemption_each': each, 'exemption_total': _r(allow), 'net': _r(net),
                'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'withholding': _r(row[2] + (net - row[0]) * row[1] + 1e-9)}
    if rule['method'] == 'sc_formula':
        # SC WH-1603F 2027: wages x periods - $2,250 per allowance - SCIAD
        # (10% of wages up to $3,750, only with 1+ allowances); 1.99% under
        # $19,000, else $378.10 + 5.21% over $19,000; / periods, to the cent
        # (the form's example: $1,550.35 / 52 = $29.81). Filing status unused.
        annual = wages * periods
        allow = allowances * rule['allowance']
        sciad = min(annual * rule['sciad_rate'], rule['sciad_max']) if allowances >= 1 else 0.0
        taxable = max(0.0, annual - allow - sciad)
        row = [t for t in rule['rate_table'] if taxable >= t[0]][-1]
        annual_tax = row[2] + (taxable - row[0]) * row[1]
        return {'method': 'sc_formula', 'wages': _r(wages), 'periods': periods,
                'annual_wages': _r(annual), 'allowance_each': rule['allowance'],
                'allowance_total': _r(allow), 'sciad': _r(sciad), 'taxable': _r(taxable),
                'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'annual_tax': _r(annual_tax), 'withholding': _r(annual_tax / periods + 1e-9)}
    if rule['method'] == 'ky_formula':
        # KY 2026 Withholding Formula: wages x periods - $3,360 standard
        # deduction, x 3.5%, / periods (to the cent, as the monthly example).
        annual = wages * periods
        taxable = max(0.0, annual - rule['standard_deduction'])
        annual_tax = taxable * rule['rate']
        return {'method': 'ky_formula', 'wages': _r(wages), 'periods': periods,
                'annual_wages': _r(annual), 'standard_deduction': rule['standard_deduction'],
                'taxable': _r(taxable), 'rate': rule['rate'], 'annual_tax': _r(annual_tax),
                'withholding': _r(annual_tax / periods)}
    if rule['method'] == 'in_county':
        # DN #1 (R47 / 10-26): exemption constants = annual amount / pay periods
        # (Tables A and B, to the cent); state 2.95% and county rate on the same
        # taxable income, each rounded to the cent (notice's worked example).
        ct = _indiana_county_rule()
        c = county if county in ct['rates'] else ct['default']
        c_rate = rule.get('county_rate_overrides', {}).get(c, ct['rates'][c]['rate'])
        personal = _r(allowances * rule['personal_exemption'] / periods)
        dependent = _r(extra_allowances * rule['dependent_exemption'] / periods)
        net = max(0.0, wages - personal - dependent)
        state_tax, county_tax = _r(net * rule['rate']), _r(net * c_rate)
        return {'method': 'in_county', 'wages': _r(wages), 'periods': periods,
                'personal_total': personal, 'dependent_total': dependent, 'net': _r(net),
                'rate': rule['rate'], 'state_tax': state_tax, 'county': c,
                'county_name': ct['rates'][c]['name'], 'county_rate': c_rate,
                'county_tax': county_tax, 'withholding': _r(state_tax + county_tax)}
    if rule['method'] == 'nj_percentage':
        # NJ-WT: wages - NJ-W4 allowances x per-period value; Rate A (single)
        # or Rate B (married/civil union joint, head of household); row fixed
        # amount + rate x (wages - row start), to the cent.
        table = 'A' if filing == 'single' else 'B'
        allow = allowances * rule['allowance'][frequency]
        net = max(0.0, wages - allow)
        rows = rule['rate_tables'][table][frequency]
        row = [r for r in rows if net > r[0] or r[0] == 0][-1]
        return {'method': 'nj_percentage', 'wages': _r(wages), 'periods': periods, 'table': table,
                'allowance_each': rule['allowance'][frequency], 'allowance_total': _r(allow),
                'net': _r(net), 'row_over': row[0], 'row_rate': row[1], 'row_plus': row[2],
                'withholding': _r(row[2] + (net - row[0]) * row[1])}
    if rule['method'] == 'il_formula':
        allowance_total = allowances * rule['line1_allowance'] + extra_allowances * rule['line2_allowance']
        per_period = allowance_total / periods
        base = max(0.0, wages - per_period)
        return {'method': 'il_formula', 'wages': _r(wages), 'periods': periods,
                'allowance_total': _r(allowance_total), 'allowance_per_period': _r(per_period),
                'base': _r(base), 'rate': rule['rate'],
                'withholding': _r(base * rule['rate'])}
    # California Method B
    col = _ca_column(filing, allowances)
    table = 'married' if filing == 'married' else ('hoh' if filing == 'hoh' else 'single')
    low = rule['low_income'][frequency][col]
    out = {'method': 'ca_method_b', 'wages': _r(wages), 'periods': periods,
           'column': col, 'table': table, 'low_income': low}
    if wages <= low:
        out.update({'exempt': True, 'withholding': 0.0})
        return out
    est = (_per_allowance_row([0] + rule['estimated_deduction'][frequency], extra_allowances)
           if extra_allowances else 0)
    std = rule['standard_deduction'][frequency][col]
    taxable = max(0.0, wages - est - std)
    rows = rule['rate_tables'][frequency][table]
    row = [r for r in rows if taxable > r[0] or r[0] == 0][-1]
    computed = row[2] + (taxable - row[0]) * row[1]
    credit = _per_allowance_row(rule['exemption_allowance'][frequency], allowances)
    out.update({'exempt': False, 'estimated_deduction': est, 'standard_deduction': std,
                'taxable': _r(taxable), 'row_over': row[0], 'row_rate': row[1],
                'row_plus': row[2], 'computed': _r(computed), 'credit': _r(credit),
                'withholding': _r(max(0.0, computed - credit))})
    return out


def paycheck(frequency='biweekly', filing='single', salary=None, hourly_rate=0.0,
             hours=40.0, overtime_hours=0.0, pretax_401k=0.0, pretax_health=0.0,
             step2=False, step3=0.0, step4a=0.0, step4b=0.0, step4c=0.0,
             state_items=None, state_wh=None, year=2026):
    """One paycheck. year=2027 uses 2027 federal withholding tables and the
    2027 Social Security wage base (rules_2027.json); state income tax uses the
    state's 2027 method when stored there, else 2026 (state_wh_year says which);
    state_items are whatever the caller passes. state_wh = {'slug', 'allowances', 'extra_allowances'}
    adds state income tax withholding (state_withholding). Either salary (yearly) or hourly_rate x weekly hours
    (+ overtime at 1.5x, FLSA). Deductions are per paycheck.
    401(k) deferrals: exempt from income tax withholding, subject to FICA.
    Health premiums (section 125): exempt from both (Pub. 15 section 15)."""
    yr = _year_rules(year)
    w = yr['withholding_pub15t']
    fica = yr['fica']
    pd = RULES['payroll_deductions']
    periods = w['pay_periods'][frequency]
    if salary is not None:
        gross = max(0.0, salary) / periods
        weekly = None
    else:
        weekly = overtime_pay(hourly_rate, hours, overtime_hours)
        gross = weekly['total'] * 52 / periods
    gross = _r(gross)
    k401 = min(max(0.0, pretax_401k), gross)
    health = min(max(0.0, pretax_health), gross - k401)
    income_tax_wages = gross - k401 - health
    fica_wages = gross - health
    wh = withholding_per_period(income_tax_wages, frequency, filing, step2,
                                step3, step4a, step4b, step4c, year=year)
    ss = _r(fica_wages * fica['social_security_rate'])
    med = _r(fica_wages * fica['medicare_rate'])
    annual_fica_wages = fica_wages * periods
    # Employee-paid state payroll premiums (rules_2026.json state_payroll):
    # wages x rate x employee share; the yearly amount stops at the wage cap.
    state_lines = []
    for it in state_items or []:
        eff = it['rate'] * it['employee_share']
        cap = it.get('wage_cap')
        yearly_wages = annual_fica_wages if cap is None else min(annual_fica_wages, cap)
        amount, annual = fica_wages * eff, yearly_wages * eff
        # NY DBL: capped per week (52 weeks spread over the year's checks).
        wk = it.get('weekly_max')
        check_max = wk * 52 / periods if wk is not None else None
        if wk is not None:
            amount, annual = min(amount, check_max), min(annual, wk * 52)
        state_lines.append({
            'key': it['key'], 'name': it['name'], 'rate': it['rate'],
            'employee_share': it['employee_share'], 'effective_rate': eff,
            'wage_cap': cap, 'amount': _r(amount), 'annual': _r(annual),
            'weekly_max': wk, 'check_max': _r(check_max) if check_max is not None else None,
            'hits_weekly_max': wk is not None and fica_wages * eff > check_max,
            'hits_cap': cap is not None and annual_fica_wages > cap,
        })
    state_total = _r(sum(s['amount'] for s in state_lines))
    swh = None
    state_wh_year = None
    if state_wh:
        # 2027: the state's 2027 method when rules_2027.json has it, else its
        # 2026 method (the page says so). R6.
        r27 = RULES_2027.get('state_withholding', {}).get(state_wh['slug'])
        # New York City needs the NYC block too; without a 2027 NYC edition
        # the city page keeps 2026 state + city tables (rules_2027 slug_note).
        state_wh_year = 2027 if (int(year) == 2027 and r27 and
                                 (state_wh.get('county') != 'nyc' or 'nyc' in r27)) else 2026
        st_rule = RULES.get('state_withholding', {}).get(state_wh['slug'], {})
        st_wages = income_tax_wages + (k401 if st_rule.get('taxes_401k') else 0.0)
        swh = state_withholding(state_wh['slug'], st_wages, frequency, filing,
                                state_wh.get('allowances', 0), state_wh.get('extra_allowances', 0),
                                state_wh.get('both_working', False), state_wh.get('county'),
                                elected_rate=state_wh.get('elected_rate'),
                                allowance_amount=state_wh.get('allowance_amount'),
                                federal_wh=wh['withholding'], year=state_wh_year)
    state_income_tax = swh['withholding'] if swh else 0.0
    net = _r(gross - wh['withholding'] - ss - med - k401 - health - state_total - state_income_tax)
    thr = pd['additional_medicare_withholding_threshold']
    return {
        'year': int(year), 'frequency': frequency, 'periods': periods, 'gross': gross,
        'weekly': weekly, 'pretax_401k': _r(k401), 'pretax_health': _r(health),
        'income_tax_wages': _r(income_tax_wages), 'fica_wages': _r(fica_wages),
        'federal_withholding': wh['withholding'], 'worksheet': wh,
        'social_security': ss, 'medicare': med, 'net': net,
        'state_lines': state_lines, 'state_total': state_total,
        'state_withholding': swh, 'state_income_tax': _r(state_income_tax),
        'state_wh_year': state_wh_year,
        'annual': {
            'gross': _r(gross * periods), 'net': _r(net * periods),
            'federal_withholding': _r(wh['withholding'] * periods),
            'state_income_tax': _r(state_income_tax * periods),
            # Social security stops once the year's wages reach the wage base.
            'social_security': _r(min(annual_fica_wages, fica['social_security_wage_base'])
                                  * fica['social_security_rate']),
            'medicare': _r(annual_fica_wages * fica['medicare_rate']),
            'additional_medicare': _r(max(0.0, annual_fica_wages - thr)
                                      * fica['additional_medicare_rate']),
        },
        'hits_wage_base': annual_fica_wages > fica['social_security_wage_base'],
        'over_additional_medicare': annual_fica_wages > thr,
    }


def schedule_1a(filing, magi, tips=0.0, overtime=0.0, car_interest=0.0, seniors=0):
    """Schedule 1-A (Form 1040), 2026, line by line (IRS draft created 6/16/26;
    line numbers in RULES['schedule_1a']). magi = line 3. tips = line 8,
    overtime = line 20, car_interest = line 29, seniors = filers who qualify
    for line 42a/42b (0-2). Returns {line: amount}. Same rules as the
    tips/overtime/car-loan/senior functions above; the test checks they agree."""
    f = filing if filing in FILING_STATUSES else 'single'
    t, o = RULES['no_tax_on_tips'], RULES['no_tax_on_overtime']
    c, s = RULES['car_loan_interest'], RULES['senior_deduction']
    L = {'3': magi}
    # Part II, tips
    L['8'] = max(0.0, tips)
    L['9'] = min(L['8'], t['cap'])
    L['10'] = magi
    L['11'] = t['phaseout_start'][f]
    L['12'] = max(0.0, L['10'] - L['11'])
    L['13'] = math.floor(L['12'] / 1000)
    L['14'] = L['13'] * t['phaseout_per_1000']
    L['15'] = L['9'] if L['12'] <= 0 else max(0.0, L['9'] - L['14'])
    # Part III, overtime
    L['20'] = max(0.0, overtime)
    L['21'] = min(L['20'], o['cap'][f])
    L['22'] = magi
    L['23'] = o['phaseout_start'][f]
    L['24'] = max(0.0, L['22'] - L['23'])
    L['25'] = math.floor(L['24'] / 1000)
    L['26'] = L['25'] * o['phaseout_per_1000']
    L['27'] = L['21'] if L['24'] <= 0 else max(0.0, L['21'] - L['26'])
    # Part IV, car loan interest (rounds UP)
    L['29'] = max(0.0, car_interest)
    L['30'] = min(L['29'], c['cap'])
    L['31'] = magi
    L['32'] = c['phaseout_start'][f]
    L['33'] = max(0.0, L['31'] - L['32'])
    L['34'] = math.ceil(L['33'] / 1000)
    L['35'] = L['34'] * c['phaseout_per_1000']
    L['36'] = L['30'] if L['33'] <= 0 else max(0.0, L['30'] - L['35'])
    # Part V, seniors
    n = max(0, min(int(seniors or 0), 2 if f == 'married' else 1))
    L['37'] = magi
    L['38'] = s['phaseout_start'][f]
    L['39'] = max(0.0, L['37'] - L['38'])
    L['40'] = round(L['39'] * s['phaseout_rate'], 2)
    L['41'] = max(0.0, s['amount_per_person'] - L['40'])
    L['42a'] = L['41'] if n >= 1 else 0.0
    L['42b'] = L['41'] if n >= 2 else 0.0
    L['43'] = L['42a'] + L['42b']
    # Part VI
    L['44'] = L['15'] + L['27'] + L['36'] + L['43']
    return L


def trump_account(birth_year, family=0.0, employer=0.0, rate_pct=0.0):
    """Trump account (26 U.S.C. 530A) projection. One deposit per year at the
    END of each year, from 2026 (first contributions July 4, 2026) or the birth
    year, through the year before the child turns 18 (end of the growth
    period). The $1,000 pilot deposit goes in the first year for children born
    2025-2028. Employer money is capped at $2,500 and counts toward the $5,000
    yearly limit; family money fills the rest. rate_pct = the user's yearly
    return; we assume none. Returns the yearly table and totals."""
    t = RULES['trump_account']
    birth_year = int(birth_year)
    pilot_ok = t['pilot_born_after_year'] < birth_year < t['pilot_born_before_year']
    employer = min(max(0.0, float(employer or 0)), t['employer_limit'])
    family = min(max(0.0, float(family or 0)), t['annual_limit'] - employer)
    r = max(-0.99, float(rate_pct or 0) / 100.0)
    first = max(t['first_year'], birth_year)
    last = birth_year + t['growth_period_ends_age'] - 1
    rows, bal = [], 0.0
    tot = {'pilot': 0.0, 'family': 0.0, 'employer': 0.0}
    for y in range(first, last + 1):
        growth = bal * r
        pilot = t['pilot_amount'] if (pilot_ok and y == first) else 0.0
        bal = bal + growth + pilot + family + employer
        tot['pilot'] += pilot; tot['family'] += family; tot['employer'] += employer
        rows.append({'year': y, 'age_end': y - birth_year, 'growth': _r(growth),
                     'pilot': pilot, 'family': family, 'employer': employer, 'balance': _r(bal)})
    put_in = tot['pilot'] + tot['family'] + tot['employer']
    return {'birth_year': birth_year, 'pilot_eligible': pilot_ok, 'family': family,
            'employer': employer, 'rate_pct': rate_pct, 'first_year': first, 'last_year': last,
            'years': len(rows), 'rows': rows, 'balance': _r(bal),
            'total_pilot': tot['pilot'], 'total_family': _r(tot['family']),
            'total_employer': _r(tot['employer']), 'total_in': _r(put_in),
            'growth': _r(bal - put_in), 'basis': _r(tot['family'])}


FORM_1099_KINDS = ('services', 'rent_other', 'royalties', 'app', 'card')


def form_1099_check(kind, amount, transactions=0):
    """Will one payer have to send a 2026 Form 1099 for this money?
    rules_2026.json form_1099_thresholds. 1099-NEC/-MISC: $2,000 or more
    (26 USC 6041(a), 6041A(a)); royalties $10 or more; 1099-K from a payment
    app or marketplace: more than $20,000 AND more than 200 transactions
    (26 USC 6050W(e)); card payments: no threshold."""
    t = RULES['form_1099_thresholds']
    amount = max(0.0, float(amount))
    transactions = max(0, int(transactions))
    if kind not in FORM_1099_KINDS:
        kind = 'services'
    if kind in ('services', 'rent_other'):
        thr = t['nec_misc']['threshold']
        return {'kind': kind, 'form': '1099-NEC' if kind == 'services' else '1099-MISC',
                'amount': _r(amount), 'threshold': thr, 'expected': amount >= thr,
                'short_by': _r(max(0.0, thr - amount))}
    if kind == 'royalties':
        thr = t['royalties']['threshold']
        return {'kind': kind, 'form': '1099-MISC', 'amount': _r(amount), 'threshold': thr,
                'expected': amount >= thr, 'short_by': _r(max(0.0, thr - amount))}
    if kind == 'app':
        k = t['k_tpso']
        over_amount = amount > k['amount']
        over_count = transactions > k['transactions']
        return {'kind': kind, 'form': '1099-K', 'amount': _r(amount), 'threshold': k['amount'],
                'transactions': transactions, 'count_threshold': k['transactions'],
                'over_amount': over_amount, 'over_count': over_count,
                'expected': over_amount and over_count}
    return {'kind': kind, 'form': '1099-K', 'amount': _r(amount), 'threshold': 0,
            'expected': amount > 0}


def care_credit_rate(agi, filing='single'):
    """26 U.S.C. 21(a)(2) as amended by P.L. 119-21 (2026+): 50%, minus 1 point
    per $2,000 (or fraction) of AGI over $15,000, not below 35%; then minus 1
    point per $2,000 ($4,000 joint) (or fraction) over $75,000 ($150,000
    joint), not below 20%. Returns whole percentage points."""
    d = RULES['dependent_care']
    agi = max(0.0, float(agi or 0))
    top = round(d['max_rate'] * 100)
    mid = round(d['mid_floor'] * 100)
    low = round(d['min_rate'] * 100)
    rate = max(mid, top - _ceil_steps(agi - d['first_threshold'], d['first_step']))
    thr = d['second_threshold'][filing]
    rate = max(low, rate - _ceil_steps(agi - thr, d['second_step'][filing]))
    return rate


def _ceil_steps(excess, step):
    return math.ceil(excess / step) if excess > 0 else 0


def dependent_care(filing, wages, children, expenses, fsa=0.0):
    """Dependent care FSA vs. child and dependent care credit, 2026.
    wages = household W-2 wages (= AGI here) before any FSA money.
    Compares (A) credit only, no FSA, with (B) FSA money (excluded from income
    and Social Security/Medicare tax, 26 U.S.C. 129; SSA handbook 1339) plus the
    credit on whatever dollar limit is left (21(c) last sentence). The credit
    cannot exceed income tax (26 U.S.C. 26(a)). Assumes both spouses work and
    each earns more than the care costs, and the FSA paycheck is under the
    Social Security wage base."""
    d = RULES['dependent_care']
    fica = RULES['fica']
    if filing not in ('single', 'hoh', 'married'):
        filing = 'single'
    wages = max(0.0, float(wages or 0))
    expenses = max(0.0, float(expenses or 0))
    children = 2 if int(children or 0) >= 2 else 1
    limit = d['expense_limit']['two_or_more' if children >= 2 else 'one']
    fsa_used = min(max(0.0, float(fsa or 0)), d['fsa_limit'], expenses, wages)
    fica_rate = fica['social_security_rate'] + fica['medicare_rate']

    def scenario(fsa_amt):
        base = calculate(wages - fsa_amt, filing)
        agi = base['agi']
        rate = care_credit_rate(agi, filing)
        left_limit = max(0.0, limit - fsa_amt)
        creditable = min(max(0.0, expenses - fsa_amt), left_limit)
        tentative = creditable * rate / 100
        tax = base['federal_income_tax']
        credit = min(tentative, tax)
        return {'fsa': _r(fsa_amt), 'agi': _r(agi), 'rate': rate,
                'left_limit': _r(left_limit), 'creditable': _r(creditable),
                'tentative': _r(tentative), 'tax_before_credit': _r(tax),
                'credit': _r(credit), 'capped': tentative > tax + 0.005,
                'tax_after_credit': _r(tax - credit),
                'fica': _r((wages - fsa_amt) * fica_rate)}

    none = calculate(wages, filing)
    base_tax = none['federal_income_tax'] + wages * fica_rate
    a = scenario(0.0)
    b = scenario(fsa_used)
    for s in (a, b):
        s['total'] = _r(s['tax_after_credit'] + s['fica'])
        s['saved'] = _r(base_tax - s['tax_after_credit'] - s['fica'])
    b['income_tax_saved'] = _r(none['federal_income_tax'] - b['tax_before_credit'])
    b['fica_saved'] = _r(fsa_used * fica_rate)
    best = 'fsa' if b['saved'] > a['saved'] + 0.005 else ('tie' if abs(b['saved'] - a['saved']) <= 0.005 else 'credit')
    return {'filing': filing, 'wages': _r(wages), 'children': children,
            'expenses': _r(expenses), 'limit': limit, 'fsa_asked': _r(max(0.0, float(fsa or 0))),
            'fsa_used': _r(fsa_used), 'fica_rate': fica_rate,
            'tax_no_help': _r(none['federal_income_tax']), 'credit_only': a, 'with_fsa': b,
            'best': best, 'difference': _r(abs(b['saved'] - a['saved']))}


def charitable_deduction(filing, agi, cash_gifts, other_itemized=0.0):
    """2026 charitable deduction (P.L. 119-21), cash gifts to public charities.
    Standard-deduction path: 26 U.S.C. 170(p), up to $1,000 ($2,000 joint),
    taken after AGI. Itemizing path: gifts count only above 0.5% of AGI
    (170(b)(1)(I)); then 26 U.S.C. 68 cuts total itemized deductions by 2/37
    of the lesser of the itemized total or income over where the 37% bracket
    starts. Federal income tax each way, with and without the gifts."""
    c = RULES['charitable']
    if filing not in FILING_STATUSES:
        filing = 'single'
    agi = max(0.0, float(agi or 0))
    gifts = max(0.0, float(cash_gifts or 0))
    other = max(0.0, float(other_itemized or 0))
    std = RULES['standard_deduction'][filing]
    brackets = RULES['federal_brackets'][filing]
    top_start = brackets[-2][0]
    num, den = c['sec68_fraction']

    def itemized_after_68(total):
        cut = num / den * min(total, max(0.0, agi - top_start))
        return total - cut, cut

    def best(g):
        nonitem = min(g, c['non_itemizer_cap'][filing])
        tax_std = bracket_tax(max(0.0, agi - std - nonitem), brackets)
        floor = c['floor_rate'] * agi
        charity = max(0.0, g - floor)
        net, cut = itemized_after_68(other + charity)
        tax_item = bracket_tax(max(0.0, agi - net), brackets)
        return {'nonitem': nonitem, 'tax_std': tax_std, 'floor': floor, 'charity': charity,
                'itemized': other + charity, 'cut68': cut, 'itemized_net': net,
                'tax_item': tax_item, 'itemize': tax_item < tax_std,
                'tax': min(tax_std, tax_item)}

    w, wo = best(gifts), best(0.0)
    return {'filing': filing, 'agi': _r(agi), 'gifts': _r(gifts), 'other': _r(other),
            'standard': std, 'cap': c['non_itemizer_cap'][filing], 'top_start': top_start,
            'nonitem': _r(w['nonitem']), 'tax_std': _r(w['tax_std']),
            'floor': _r(w['floor']), 'charity_itemized': _r(w['charity']),
            'itemized': _r(w['itemized']), 'cut68': _r(w['cut68']),
            'itemized_net': _r(w['itemized_net']), 'tax_item': _r(w['tax_item']),
            'itemize': w['itemize'], 'tax': _r(w['tax']), 'tax_without': _r(wo['tax']),
            'itemize_without': wo['itemize'], 'saved': _r(max(0.0, wo['tax'] - w['tax'])),
            'deduction_used': _r(w['itemized_net'] if w['itemize'] else w['nonitem'])}


def scholarship_credit(filing, agi, gift_you=0.0, gift_spouse=0.0, state_credit=0.0):
    """Federal scholarship tax credit for 2027 gifts to a scholarship granting
    organization (26 U.S.C. 25F, R64): up to $1,700 per person (each spouse on
    a joint return), minus any state credit for the same gifts (25F(b)(2));
    nonrefundable, limited here to 2027 federal income tax on the AGI
    (standard deduction, no other credits); the rest carries forward up to 5
    years (25F(f)). Compared with the same gifts as a charitable deduction
    (2026 rules, taxcalc.charitable_deduction) -- a gift that gets the credit
    can't also be deducted (25F(e))."""
    sc = RULES_2027['scholarship_credit']
    if filing not in FILING_STATUSES:
        filing = 'single'
    agi = max(0.0, float(agi or 0))
    cap = sc['cap_per_person']
    you = max(0.0, float(gift_you or 0))
    sp = max(0.0, float(gift_spouse or 0)) if filing == 'married' else 0.0
    before_state = min(you, cap) + min(sp, cap)
    st = min(max(0.0, float(state_credit or 0)), before_state)
    credit = before_state - st
    tax = calculate(0.0, filing, other_income=agi, year=2027)['federal_income_tax']
    used = min(credit, tax)
    ded = charitable_deduction(filing, agi, you + sp)
    return {'filing': filing, 'agi': _r(agi), 'gift_you': _r(you), 'gift_spouse': _r(sp),
            'gifts': _r(you + sp), 'counted': _r(before_state), 'state_credit': _r(st),
            'credit': _r(credit), 'tax': _r(tax), 'used': _r(used),
            'carryforward': _r(credit - used), 'over_cap': _r(you + sp - before_state),
            'deduction_saved': ded['saved'], 'deduction': ded}


def salt_deduction(filing, magi, salt_paid, other_itemized=0.0):
    """2026 SALT deduction (26 U.S.C. 164(b)(6)-(7), P.L. 119-21): cap
    $40,400, reduced by 30% of MAGI over $505,000, never below $10,000.
    Then itemized (allowed SALT + other itemized) vs. the 2026 standard
    deduction, with federal income tax both ways (AGI taken = MAGI)."""
    s = RULES['salt']
    if filing not in FILING_STATUSES:
        filing = 'single'
    magi = max(0.0, float(magi or 0))
    salt_paid = max(0.0, float(salt_paid or 0))
    other = max(0.0, float(other_itemized or 0))
    excess = max(0.0, magi - s['threshold'])
    reduction = excess * s['phasedown_rate']
    cap = max(s['floor'], s['cap'] - reduction)
    allowed = min(salt_paid, cap)
    itemized = allowed + other
    std = RULES['standard_deduction'][filing]
    itemize = itemized > std
    brackets = RULES['federal_brackets'][filing]
    tax_std = bracket_tax(max(0.0, magi - std), brackets)
    tax_item = bracket_tax(max(0.0, magi - itemized), brackets)
    return {'filing': filing, 'magi': _r(magi), 'salt_paid': _r(salt_paid),
            'other_itemized': _r(other), 'excess': _r(excess), 'reduction': _r(reduction),
            'cap': _r(cap), 'floored': s['cap'] - reduction < s['floor'],
            'allowed': _r(allowed), 'lost': _r(salt_paid - allowed),
            'itemized': _r(itemized), 'standard': std, 'itemize': itemize,
            'deduction': _r(max(itemized, std)), 'tax_standard': _r(tax_std),
            'tax_itemized': _r(tax_item), 'tax_saved': _r(max(0.0, tax_std - tax_item)),
            'marginal': marginal_rate(max(0.0, magi - max(itemized, std)), filing)}


def underpayment_penalty(current_tax, prior_tax=None, prior_agi=0.0, withholding=0.0,
                         payments=(0.0, 0.0, 0.0, 0.0)):
    """Form 2210-style regular method for 2026 (26 U.S.C. 6654). Required
    installment = 25% of the required annual payment (estimated_tax_plan).
    Withholding counts in equal parts on each due date (6654(g)(1)); each
    estimated payment is taken as paid on its due date. Payments go to the
    oldest unpaid installment first (6654(b)(3)); an underpayment runs from its
    due date until paid or the end of the known-rate period. Simple interest
    (6622(b)) at each quarter's IRS rate, days/365. Rates are known through
    March 31, 2027; the April 1-15, 2027 days are not counted yet."""
    from datetime import date
    e = RULES['estimated_tax']
    u = RULES['underpayment_penalty']
    plan = estimated_tax_plan(current_tax, prior_tax, prior_agi, 0.0)
    withholding = max(0.0, float(withholding or 0))
    pays = [max(0.0, float(p or 0)) for p in (list(payments) + [0, 0, 0, 0])[:4]]
    small = max(0.0, float(current_tax or 0)) - withholding < e['minimum_owed']
    req = plan['required_annual'] * e['installment_share']
    dues = [date.fromisoformat(d) for d in e['due_dates_2026']]
    stop = date.fromisoformat(u['rates'][-1]['end'])   # day after known_through
    rates = [(date.fromisoformat(r['start']), date.fromisoformat(r['end']), r['rate']) for r in u['rates']]

    def interest(amount, start, end):
        total, parts = 0.0, []
        for a, b, rate in rates:
            lo, hi = max(a, start), min(b, end)
            days = (hi - lo).days
            if days > 0:
                amt = amount * rate * days / u['day_basis']
                parts.append({'from': lo.isoformat(), 'days': days, 'rate': rate, 'amount': _r(amt)})
                total += amt
        return total, parts

    open_chunks, credit, rows, chunks = [], 0.0, [], []
    for i, due in enumerate(dues):
        paid_now = pays[i] + withholding / 4 + credit
        credit = 0.0
        # Pay off older underpayments first (6654(b)(3)); their period ends today.
        for ch in open_chunks:
            if paid_now <= 0:
                break
            take = min(ch['left'], paid_now)
            if take > 0:
                chunks.append({'installment': ch['installment'], 'amount': take,
                               'start': ch['start'], 'end': due})
                ch['left'] -= take
                paid_now -= take
        open_chunks = [c for c in open_chunks if c['left'] > 0.005]
        short = max(0.0, req - paid_now)
        credit = max(0.0, paid_now - req)
        if short > 0.005:
            open_chunks.append({'installment': i + 1, 'left': short, 'start': due})
        rows.append({'n': i + 1, 'due': due.isoformat(), 'required': _r(req),
                     'paid': _r(pays[i] + withholding / 4), 'short': _r(short)})
    for ch in open_chunks:
        chunks.append({'installment': ch['installment'], 'amount': ch['left'],
                       'start': ch['start'], 'end': stop})
    total = 0.0
    out_chunks = []
    for ch in chunks:
        amt, parts = interest(ch['amount'], ch['start'], ch['end'])
        total += amt
        out_chunks.append({'installment': ch['installment'], 'amount': _r(ch['amount']),
                           'start': ch['start'].isoformat(), 'end': ch['end'].isoformat(),
                           'open': ch['end'] == stop, 'days': (ch['end'] - ch['start']).days,
                           'parts': parts, 'penalty': _r(amt)})
    for r in rows:
        r['penalty'] = _r(sum(c['penalty'] for c in out_chunks if c['installment'] == r['n']))
    if small:
        total = 0.0
    return {'plan': plan, 'installment': _r(req), 'withholding': _r(withholding),
            'payments': [_r(p) for p in pays], 'rows': rows, 'chunks': out_chunks,
            'small': small, 'penalty': 0.0 if small else _r(total),
            'still_open': _r(sum(c['amount'] for c in out_chunks if c['open']))}


def brackets_2027_compare(income, filing='single'):
    """Federal income tax on the same gross income (wages and other ordinary
    income, standard deduction, no other deductions or credits) under 2026
    rules (Rev. Proc. 2025-32) and 2027 rules (Rev. Proc. 2026-35)."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    income = max(0.0, float(income or 0))
    out = {'filing': filing, 'income': _r(income)}
    for yr, rules in (('2026', RULES), ('2027', RULES_2027)):
        std = rules['standard_deduction'][filing]
        taxable = max(0.0, income - std)
        br = rules['federal_brackets'][filing]
        out['std_' + yr] = std
        out['taxable_' + yr] = _r(taxable)
        out['tax_' + yr] = _r(bracket_tax(taxable, br))
        out['rate_' + yr] = next(r for up, r in br if up is None or taxable <= up)
    out['difference'] = _r(out['tax_2026'] - out['tax_2027'])
    return out


def home_office(net_profit, office_sqft, home_sqft, home_expenses, filing='single'):
    """Home office deduction for a self-employed person (rules_2026.json
    home_office). net_profit = Schedule C profit before the home office
    (gross income minus other business expenses: the income limit).
    Simplified: $5 x office sq ft (max 300), capped at net profit, no carryover.
    Regular (Form 8829): office / home area x yearly home expenses, capped at
    net profit; the excess carries over. Tax saved is figured through the
    engine (income tax + self-employment tax, 1099 mode)."""
    h = RULES['home_office']
    net_profit = max(0.0, float(net_profit or 0))
    office = max(0.0, float(office_sqft or 0))
    home = max(0.0, float(home_sqft or 0))
    office = min(office, home) if home else 0.0
    expenses = max(0.0, float(home_expenses or 0))
    simple_area = min(office, h['simplified_max_sqft'])
    simple_full = simple_area * h['simplified_rate']
    simple = min(simple_full, net_profit)
    pct = office / home if home else 0.0
    regular_full = expenses * pct
    regular = min(regular_full, net_profit)
    carryover = regular_full - regular
    best = 'regular' if regular > simple else 'simplified'
    deduction = max(regular, simple)
    base = calculate(net_profit, filing, is_1099=True)
    after = calculate(net_profit - deduction, filing, is_1099=True)
    saved_income = base['federal_income_tax'] - after['federal_income_tax']
    saved_se = base['payroll']['total'] - after['payroll']['total']
    return {'net_profit': _r(net_profit), 'office_sqft': office, 'home_sqft': home,
            'simple_area': simple_area, 'simple_full': _r(simple_full), 'simple': _r(simple),
            'pct': pct, 'expenses': _r(expenses), 'regular_full': _r(regular_full),
            'regular': _r(regular), 'carryover': _r(carryover), 'best': best,
            'deduction': _r(deduction), 'saved_income_tax': _r(saved_income),
            'saved_se_tax': _r(saved_se), 'saved_total': _r(saved_income + saved_se),
            'tax_before': base, 'tax_after': after}


def mileage_deduction(miles_h1, miles_h2, profit_before=0.0, filing='single'):
    """2026 business standard mileage deduction for the self-employed
    (rules_2026.json standard_mileage_rate): miles driven Jan. 1-June 30 x
    72.5 cents + miles driven July 1-Dec. 31 x 76 cents. Tax saved is figured
    through the engine (income tax + self-employment tax, 1099 mode) on
    profit_before (Schedule C profit before car costs); the deduction is not
    capped at profit here (a Schedule C loss is allowed), but tax saved can't
    go below zero tax."""
    m = RULES['standard_mileage_rate']
    h1 = max(0.0, float(miles_h1 or 0))
    h2 = max(0.0, float(miles_h2 or 0))
    d1 = _r(h1 * m['business_jan_jun'])
    d2 = _r(h2 * m['business_jul_dec'])
    deduction = _r(d1 + d2)
    profit_before = max(0.0, float(profit_before or 0))
    base = calculate(profit_before, filing, is_1099=True)
    after = calculate(max(0.0, profit_before - deduction), filing, is_1099=True)
    saved_income = base['federal_income_tax'] - after['federal_income_tax']
    saved_se = base['payroll']['total'] - after['payroll']['total']
    return {'miles_h1': h1, 'miles_h2': h2, 'miles': h1 + h2,
            'rate_h1': m['business_jan_jun'], 'rate_h2': m['business_jul_dec'],
            'deduction_h1': d1, 'deduction_h2': d2, 'deduction': deduction,
            'profit_before': _r(profit_before), 'profit_after': _r(max(0.0, profit_before - deduction)),
            'saved_income_tax': _r(saved_income), 'saved_se_tax': _r(saved_se),
            'saved_total': _r(saved_income + saved_se), 'tax_before': base, 'tax_after': after}


def eitc(earned, filing='single', children=0, other_income=0.0, investment_income=0.0, year=2026):
    """Earned income credit (26 USC 32): 2026 from Rev. Proc. 2025-32 sec. 4.06,
    year=2027 from Rev. Proc. 2026-35 sec. 3.06 (rules_2027.json).
    Credit = credit % x earned income up to the earned income amount (= the
    maximum credit), minus phaseout % x (the larger of AGI and earned income
    over the phaseout start). None if investment income is over the limit.
    Exact formula; the IRS EIC table uses $50 income bands, so a return can
    differ by a few dollars."""
    e = (RULES_2027 if int(year) == 2027 else RULES)['eitc']
    k = str(max(0, min(3, int(children or 0))))
    row = e['by_children'][k]
    col = 'married' if filing == 'married' else 'other'
    earned = max(0.0, float(earned or 0))
    other_income = max(0.0, float(other_income or 0))
    investment_income = max(0.0, float(investment_income or 0))
    agi = earned + other_income
    phase_income = max(agi, earned)
    start = row['phaseout_start'][col]
    tentative = min(row['credit_pct'] * earned, row['max_credit'])
    reduction = max(0.0, phase_income - start) * row['phaseout_pct']
    blocked = investment_income > e['investment_income_limit']
    credit = 0.0 if blocked else max(0.0, tentative - reduction)
    if phase_income >= row['phaseout_end'][col]:
        credit = 0.0
    stage = ('phase-in' if row['credit_pct'] * earned < row['max_credit'] and phase_income <= start
             else 'plateau' if phase_income <= start else 'phase-out')
    return {'children': int(k), 'filing': filing, 'col': col, 'earned': _r(earned), 'agi': _r(agi),
            'phase_income': _r(phase_income), 'tentative': _r(tentative), 'reduction': _r(reduction),
            'credit': _r(credit), 'blocked': blocked, 'stage': stage, 'row': row,
            'start': start, 'end': row['phaseout_end'][col]}


def transfer_tax(amount):
    """26 U.S.C. 2001(c) rate schedule (estate and gift tax), rows from rules_2026.json."""
    amount = max(0.0, float(amount or 0))
    row = [r for r in RULES['gift_tax']['rate_table'] if amount > r[0] or r[0] == 0][-1]
    return row[1] + (amount - row[0]) * row[2]


def gift_tax(amount, recipients=1, split=False, prior_used=0.0):
    """2026 federal gift tax on gifts of `amount` (present interest, not to a
    spouse) to each of `recipients` people. split: gift splitting with a spouse
    (2513), each spouse treated as giving half, so each gets an annual
    exclusion per recipient. prior_used: taxable gifts you made in earlier
    years (lifetime exclusion already used). Tax per 2502(a): 2001(c) tax on
    all taxable gifts to date minus the same on prior gifts, less the 2505
    credit left (tax on the $15,000,000 basic exclusion minus credit used)."""
    g = RULES['gift_tax']
    amount = max(0.0, float(amount or 0))
    recipients = max(1, int(recipients or 1))
    prior = max(0.0, float(prior_used or 0))
    ex = g['annual_exclusion']
    excl_each = ex * (2 if split else 1)
    taxable_each = max(0.0, amount - excl_each)
    total_given = amount * recipients
    taxable_total = taxable_each * recipients
    yours = taxable_total / 2 if split else taxable_total
    bea = g['basic_exclusion']
    cumulative = prior + yours
    credit_total = transfer_tax(bea)
    credit_left = max(0.0, credit_total - transfer_tax(min(prior, bea)))
    tentative = transfer_tax(cumulative) - transfer_tax(prior)
    tax = max(0.0, tentative - credit_left)
    return {'amount': _r(amount), 'recipients': recipients, 'split': bool(split), 'prior': _r(prior),
            'total_given': _r(total_given), 'exclusion_each': excl_each,
            'excluded_total': _r(min(amount, excl_each) * recipients),
            'taxable_each': _r(taxable_each), 'taxable_total': _r(taxable_total),
            'yours': _r(yours), 'spouse_share': _r(taxable_total / 2) if split else 0.0,
            'file_709': bool(split) or amount > ex,
            'cumulative': _r(cumulative), 'lifetime_left': _r(max(0.0, bea - cumulative)),
            'credit_total': _r(credit_total), 'credit_left': _r(credit_left),
            'tentative': _r(tentative), 'tax': _r(tax), 'basic_exclusion': bea,
            'annual_exclusion': ex}


def roth_conversion(conversion, filing='single', wages=0.0, other_income=0.0,
                    ss_benefits=0.0, seniors=0):
    """Extra 2026 federal income tax from converting a pre-tax (traditional)
    IRA to a Roth IRA. 408A(d)(3)(A): the converted amount is included in
    gross income as if distributed; 72(t) 10% tax does not apply. Runs the
    full engine with and without the conversion (other_income), so taxable
    Social Security (86) and the senior deduction phase-out (151(d)(5)) move
    with it. Assumes no after-tax basis in any traditional IRA."""
    conversion = max(0.0, float(conversion or 0))
    kw = dict(filing=filing, seniors=seniors, ss_benefits=ss_benefits)
    base = calculate(wages, other_income=other_income, **kw)
    conv = calculate(wages, other_income=other_income + conversion, **kw)
    extra = conv['federal_income_tax'] - base['federal_income_tax']
    return {'conversion': _r(conversion), 'filing': base['filing_status'],
            'base': base, 'with': conv, 'extra_tax': _r(extra),
            'rate_on_conversion': (extra / conversion) if conversion else 0.0,
            'extra_taxable_ss': _r(conv['taxable_ss'] - base['taxable_ss']),
            'lost_senior': _r(base['senior_deduction'] - conv['senior_deduction']),
            'agi_increase': _r(conv['agi'] - base['agi']),
            'marginal_after': marginal_rate(conv['taxable_income'], base['filing_status'])}


def w4_plan(frequency='biweekly', filing='single', pay=0.0, pretax=0.0,
            step2=False, step3=0.0, step4a=0.0, step4b=0.0, step4c=0.0,
            overtime_premium=0.0, tips=0.0, seniors=0, other_income=0.0,
            children=0, other_dependents=0, target_refund=0.0, year=2026):
    """W-4 check-up for a full 2026 or 2027 (year=) year of equal paychecks (R41).
    pay = gross pay per check; pretax = 401(k) + section 125 health per check
    (not in income tax wages). Current withholding = Pub. 15-T Worksheet 1A
    with the W-4 entries given (step2..step4c). Tax = calculate() on the year's
    income tax wages (+ other_income, overtime/tips/senior deductions), minus
    the child tax credit (nonrefundable part; refundable part adds to the
    refund). Recommendation: if the projected refund is below target_refund,
    raise Step 4(c) by the gap / checks, rounded up to the dollar; if above,
    first lower Step 4(c), then add expected child/dependent credits
    to Step 3, then add a Step 4(b) deduction amount (rounded down
    to $100 so the refund stays at or above the target). Not modeled: EITC
    and other credits, Additional Medicare Tax, itemizing, MFS."""
    year = 2027 if int(year) == 2027 else 2026
    w = _year_rules(year)['withholding_pub15t']
    if filing not in FILING_STATUSES:
        filing = 'single'
    periods = w['pay_periods'][frequency]
    pay, pretax = max(0.0, float(pay)), max(0.0, float(pretax))
    wh_wages = max(0.0, pay - pretax)
    wages = wh_wages * periods
    r = calculate(wages, filing, overtime_premium=overtime_premium, tips=tips,
                  seniors=seniors, other_income=other_income, year=year)
    ctc = child_tax_credit(filing, r['agi'], children, other_dependents, earned_income=wages,
                           tax_before_credits=r['federal_income_tax'], year=year)
    liability = r['federal_income_tax'] - ctc['nonrefundable'] - ctc['refundable']

    def year_wh(s4b, s4c, s3=step3):
        return withholding_per_period(wh_wages, frequency, filing, step2, s3, step4a,
                                      s4b, s4c, year=year)['withholding'] * periods

    withheld = year_wh(step4b, step4c)
    refund_now = withheld - liability
    gap = float(target_refund) - refund_now
    new3, new4b, new4c = float(step3), float(step4b), float(step4c)
    if gap > 0.005:
        new4c = step4c + math.ceil(gap / periods)
    elif gap < -0.005:
        cut = -gap
        lower_c = min(step4c, math.floor(cut / periods))
        new4c = step4c - lower_c
        # then claim credits not yet on Step 3 (the child/other dependent
        # credit this plan expects), whole dollars
        room = max(0.0, ctc['total'] - step3)
        if room > 0:
            new3 = step3 + math.floor(min(room, cut - lower_c * periods))
        left = cut - (withheld - year_wh(step4b, new4c, new3))
        if left > 0 and year_wh(step4b, new4c, new3) > 0:
            lo, hi = float(step4b), float(step4b) + 2_000_000.0
            for _ in range(60):   # bisection: withholding falls as 4(b) rises
                mid = (lo + hi) / 2
                if year_wh(step4b, new4c, new3) - year_wh(mid, new4c, new3) > left:
                    hi = mid
                else:
                    lo = mid
            new4b = float(math.floor(lo / 100) * 100)
    withheld_new = year_wh(new4b, new4c, new3)
    return {
        'year': year, 'frequency': frequency, 'filing': filing, 'periods': periods, 'pay': _r(pay),
        'wh_wages': _r(wh_wages), 'wages': _r(wages), 'calc': r, 'ctc': ctc,
        'income_tax': r['federal_income_tax'], 'liability': _r(liability),
        'withheld': _r(withheld), 'per_check': _r(withheld / periods),
        'refund_now': _r(refund_now), 'target': _r(target_refund), 'gap': _r(gap),
        'step3': _r(step3), 'new3': _r(new3),
        'step4b': _r(step4b), 'step4c': _r(step4c), 'new4b': _r(new4b), 'new4c': _r(new4c),
        'withheld_new': _r(withheld_new), 'per_check_new': _r(withheld_new / periods),
        'refund_new': _r(withheld_new - liability),
        'change': 'more' if new4c > step4c else ('less' if (new4b > step4b or new4c < step4c or new3 > step3) else 'none'),
    }


def refund_estimate(filing='single', wages=0.0, withheld=0.0, children=0, other_dependents=0,
                    overtime_premium=0.0, tips=0.0, seniors=0, other_income=0.0,
                    investment_income=0.0):
    """2026 federal refund or balance due (R42). wages = W-2 box 1, withheld =
    W-2 box 2 (all jobs). Tax = calculate() with the overtime, tips and senior
    deductions and the standard deduction; then the child tax credit (incl. the
    3+ children Social Security method, FICA from the engine) and the earned
    income credit (taxcalc.eitc on wages, other income in AGI). Refund =
    withheld - (tax - nonrefundable credit) + refundable credits."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    wages, withheld = max(0.0, float(wages or 0)), max(0.0, float(withheld or 0))
    r = calculate(wages, filing, overtime_premium=overtime_premium, tips=tips,
                  seniors=seniors, other_income=other_income)
    e = eitc(wages, filing, children, other_income=other_income,
             investment_income=investment_income)
    ctc = child_tax_credit(filing, r['agi'], children, other_dependents, earned_income=wages,
                           tax_before_credits=r['federal_income_tax'],
                           social_security_taxes=r['payroll']['total'] if int(children or 0) >= 3 else None,
                           eic=e['credit'])
    tax_after = r['federal_income_tax'] - ctc['nonrefundable']
    refundable = ctc['refundable'] + e['credit']
    refund = withheld - tax_after + refundable
    return {'filing': filing, 'wages': _r(wages), 'withheld': _r(withheld), 'calc': r,
            'ctc': ctc, 'eitc': e, 'income_tax': r['federal_income_tax'],
            'tax_after_credits': _r(tax_after), 'refundable': _r(refundable),
            'refund': _r(refund)}


def bonus_tax(bonus, salary=0.0, filing='single', prior_supplemental=0.0, year=2026):
    """Bonus paid separately from regular wages, 2026 (R49). Federal
    withholding: Pub. 15 sec. 7 flat 22%, and 37% on supplemental wages over
    $1,000,000 for the year (prior_supplemental = bonuses already paid this
    year). FICA: Social Security up to the wage base (salary counts first),
    Medicare 1.45%, plus 0.9% Additional Medicare withholding on wages over
    $200,000. Actual tax at filing: calculate(salary + bonus) - calculate(salary)
    (standard deduction, no other income) vs the 22%/37% withheld."""
    TR = tax_rules(year)   # R78: 2027 wage base and brackets
    s = RULES_2027['supplemental_wages'] if int(year) == 2027 else RULES['supplemental_wages']
    fica = TR['fica']
    pd = RULES['payroll_deductions']
    if filing not in FILING_STATUSES:
        filing = 'single'
    bonus, salary = max(0.0, float(bonus or 0)), max(0.0, float(salary or 0))
    prior = max(0.0, float(prior_supplemental or 0))
    room = max(0.0, s['mandatory_threshold'] - prior)
    at_22 = min(bonus, room)
    at_37 = bonus - at_22
    fed = at_22 * s['flat_rate'] + at_37 * s['mandatory_rate']
    wb = fica['social_security_wage_base']
    before = salary + prior
    ss_wages = max(0.0, min(before + bonus, wb) - min(before, wb))
    ss = ss_wages * fica['social_security_rate']
    med = bonus * fica['medicare_rate']
    thr = pd['additional_medicare_withholding_threshold']
    addl_wages = max(0.0, before + bonus - max(before, thr))
    addl = addl_wages * fica['additional_medicare_rate']
    with_b = calculate(salary + prior + bonus, filing, year=year)
    without = calculate(salary + prior, filing, year=year)
    actual = with_b['federal_income_tax'] - without['federal_income_tax']
    net = bonus - fed - ss - med - addl
    return {'bonus': _r(bonus), 'salary': _r(salary), 'filing': filing, 'prior': _r(prior),
            'at_22': _r(at_22), 'at_37': _r(at_37), 'federal_withheld': _r(fed),
            'ss_wages': _r(ss_wages), 'social_security': _r(ss), 'medicare': _r(med),
            'addl_medicare': _r(addl), 'net': _r(net),
            'actual_tax': _r(actual), 'difference': _r(fed - actual),
            'year': int(year), 'wage_base': wb,
            'marginal': next(r for up, r in TR['federal_brackets'][filing]
                             if up is None or with_b['taxable_income'] <= up)}


def amt(filing='single', income=0.0, itemized=0.0, salt=0.0, iso_spread=0.0, other_adjustments=0.0):
    """2026 alternative minimum tax (R53), Form 6251 order, all income ordinary.
    income = AGI. itemized = itemized deductions (0 = standard deduction);
    salt = state and local taxes inside them (Form 6251 line 2a adds them back;
    with the standard deduction, line 2a adds the standard deduction back).
    iso_spread = incentive stock option bargain element (line 2i).
    Exemption shrinks 50 cents per $1 of AMTI over the phase-out start
    (55(d)(2) after P.L. 119-21); 26% up to $244,500, 28% above (55(b)(1)).
    AMT = tentative minimum tax - regular tax, not below 0."""
    a = RULES['amt']
    if filing not in FILING_STATUSES:
        filing = 'single'
    income = max(0.0, float(income or 0))
    std = RULES['standard_deduction'][filing]
    itemized = max(0.0, float(itemized or 0))
    use_item = itemized > std
    ded = itemized if use_item else std
    taxable = max(0.0, income - ded)
    regular = bracket_tax(taxable, RULES['federal_brackets'][filing])
    addback = min(max(0.0, float(salt or 0)), itemized) if use_item else std
    amti = taxable + addback + max(0.0, float(iso_spread or 0)) + max(0.0, float(other_adjustments or 0))
    start = a['phaseout_start'][filing]
    reduction = max(0.0, amti - start) * a['phaseout_rate']
    exemption = max(0.0, a['exemption'][filing] - reduction)
    base = max(0.0, amti - exemption)
    brk = a['rate_break']
    tmt = min(base, brk) * a['rate_low'] + max(0.0, base - brk) * a['rate_high']
    return {'filing': filing, 'income': _r(income), 'itemize': use_item, 'deduction': _r(ded),
            'taxable': _r(taxable), 'regular_tax': _r(regular), 'addback': _r(addback),
            'iso': _r(max(0.0, float(iso_spread or 0))), 'other': _r(max(0.0, float(other_adjustments or 0))),
            'amti': _r(amti), 'phaseout_start': start, 'reduction': _r(reduction),
            'exemption_full': a['exemption'][filing], 'exemption': _r(exemption), 'base': _r(base),
            'tmt': _r(tmt), 'amt': _r(max(0.0, tmt - regular)), 'total': _r(max(tmt, regular))}


def kiddie_tax(unearned, earned=0.0, parent_taxable=0.0, parent_filing='married'):
    """Form 8615 (2026), lines 1-18, for one child who does not itemize and has
    no siblings filing Form 8615 (line 7 = 0). All unearned income is treated as
    ordinary (no qualified dividends / capital gains worksheet). Amounts from
    rules_2026.json kiddie_tax (Rev. Proc. 2025-32)."""
    k = RULES['kiddie_tax']
    br = RULES['federal_brackets']
    pf = parent_filing if parent_filing in br else 'married'
    unearned, earned, parent_taxable = max(0.0, unearned), max(0.0, earned), max(0.0, parent_taxable)
    sd = k['dependent_std_deduction']
    std = min(RULES['standard_deduction']['single'], max(sd['minimum'], earned + sd['earned_plus']))
    gross = unearned + earned
    taxable = max(0.0, gross - std)                       # line 4
    line3 = max(0.0, unearned - k['threshold'])           # lines 1-3
    nui = min(line3, taxable)                              # line 5
    line9 = bracket_tax(parent_taxable + nui, br[pf])     # lines 8-9
    line10 = bracket_tax(parent_taxable, br[pf])
    tentative = max(0.0, line9 - line10)                   # line 11 (= line 13, no siblings)
    rest = taxable - nui                                   # line 14
    rest_tax = bracket_tax(rest, br['single'])             # line 15
    line16 = tentative + rest_tax
    line17 = bracket_tax(taxable, br['single'])
    tax = max(line16, line17)                              # line 18
    return {'std_deduction': _r(std), 'gross': _r(gross), 'taxable': _r(taxable),
            'line3': _r(line3), 'nui': _r(nui), 'applies': nui > 0,
            'parent_with': _r(line9), 'parent_without': _r(line10), 'tentative': _r(tentative),
            'rest': _r(rest), 'rest_tax': _r(rest_tax), 'line16': _r(line16), 'line17': _r(line17),
            'tax': _r(tax), 'extra': _r(tax - line17), 'parent_filing': pf,
            'parent_rate': marginal_rate(parent_taxable + nui, pf) if nui > 0 else None}


def rmd_start_age(birth_year):
    """401(a)(9)(C)(v): 73 if born 1951-1959, 75 if born 1960 or later (statute
    dates read as birth years). Earlier birth years: already past 72/73 rules;
    treated as 73 for this calculator (RMDs already required)."""
    return 75 if int(birth_year) >= 1960 else 73


def rmd(balance, birth_year, filing='single', other_income=0.0, ss_benefits=0.0,
        spouse65=True, tax_year=2026):
    """Required minimum distribution for tax_year from a traditional IRA/401(k):
    prior Dec. 31 balance / Uniform Lifetime Table period for the age reached in
    the year (26 CFR 1.401(a)(9)-9(c)), plus the extra 2026 federal income tax
    on it (full engine with and without, like roth_conversion)."""
    R = RULES['rmd']
    balance = max(0.0, float(balance or 0))
    age = int(tax_year) - int(birth_year)   # age reached in the distribution year
    start = rmd_start_age(birth_year)
    period = R['uniform_table'].get(str(age))
    required = age >= start and period is not None
    amount = balance / period if required else 0.0
    seniors = (2 if spouse65 else 1) if filing == 'married' else 1
    t = roth_conversion(amount, filing=filing, other_income=other_income,
                        ss_benefits=ss_benefits, seniors=seniors)
    return {'balance': _r(balance), 'age': age, 'start_age': start, 'period': period,
            'required': required, 'amount': _r(amount), 'first_year': required and age == start,
            'extra_tax': t['extra_tax'], 'rate': t['rate_on_conversion'],
            'keep': _r(amount - t['extra_tax']), 'filing': t['filing'],
            'extra_taxable_ss': t['extra_taxable_ss'], 'lost_senior': t['lost_senior'],
            'penalty_25': _r(amount * R['excise_rate']), 'penalty_10': _r(amount * R['excise_rate_corrected'])}


SPT_YEAR = 2026
SPT_DAYS_IN_YEAR = {2026: 365, 2025: 365, 2024: 366}


def _frac_text(f):
    """Exact day count as text, e.g. Fraction(122, 3) -> '40 2/3' (no rounding)."""
    whole, rem = divmod(f.numerator, f.denominator)
    if rem == 0:
        return str(whole)
    return (f'{whole} ' if whole else '') + f'{rem}/{f.denominator}'


def substantial_presence(days_current, days_prior1, days_prior2,
                         exempt_current=0, exempt_prior1=0, exempt_prior2=0):
    """Substantial presence test for 2026 (current year), 2025 and 2024.
    rules_2026.json substantial_presence: 26 U.S.C. 7701(b)(3)(A): at least 31
    days in the current year AND current days x 1 + first prior year x 1/3 +
    second prior year x 1/6 >= 183. Treas. Reg. 301.7701(b)-1(c)(1): fractional
    days are not rounded, so the sum uses exact fractions. Exempt days
    (7701(b)(3)(D), (b)(5)) are subtracted from each year's days; nothing else
    (treaties, closer connection, first-year choice) changes the result."""
    from fractions import Fraction
    R = RULES['substantial_presence']
    years = [SPT_YEAR, SPT_YEAR - 1, SPT_YEAR - 2]
    raw = [days_current, days_prior1, days_prior2]
    ex = [exempt_current, exempt_prior1, exempt_prior2]
    mults = [Fraction(*R['multipliers'][k]) for k in ('current', 'first_prior', 'second_prior')]
    rows, total = [], Fraction(0)
    for y, d, e, m in zip(years, raw, ex, mults):
        cap = SPT_DAYS_IN_YEAR.get(y, 366)
        d = min(max(int(d or 0), 0), cap)
        e = min(max(int(e or 0), 0), d)
        counted = d - e
        w = counted * m
        total += w
        rows.append({'year': y, 'days': d, 'exempt': e, 'counted': counted,
                     'multiplier': _frac_text(m), 'weighted': w, 'weighted_text': _frac_text(w)})
    need31 = R['min_current_days']
    need183 = R['weighted_days_needed']
    current = rows[0]['counted']
    meets31 = current >= need31
    meets183 = total >= need183
    meets = meets31 and meets183
    return {'rows': rows, 'total': total, 'total_text': _frac_text(total),
            'total_float': float(total), 'meets_31': meets31, 'meets_183': meets183,
            'meets': meets, 'current_counted': current, 'min_current': need31,
            'needed': need183, 'short_by_text': _frac_text(max(Fraction(0), need183 - total)),
            'closer_connection_possible': meets and current < R['closer_connection_max_current_days']}


def education_credit(filing, magi, aotc_expenses=(), llc_expenses=0.0,
                     tax_before_credits=0.0, refundable_ok=True):
    """2026 American opportunity credit (AOTC) + lifetime learning credit (LLC),
    26 U.S.C. 25A, in Form 8863 order (rules_2026.json education_credits).
    aotc_expenses: qualified expenses per AOTC student (one number each).
    AOTC per student = 100% of the first $2,000 + 25% of the next $2,000
    (25A(b)(1)). LLC = 20% of up to $10,000 of expenses per return (25A(c)(1)),
    for students not claimed for the AOTC. Both are cut by the same ratio:
    (MAGI - $80,000) / $10,000, or ($160,000 / $20,000) on a joint return
    (25A(d)(1), not indexed since P.L. 116-260). 40% of the AOTC left after
    the cut is refundable (25A(i)), unless refundable_ok is False (a child to
    whom section 1(g) applies). The rest of the AOTC plus the LLC is
    nonrefundable, capped at income tax (cap_to_tax, as for the child tax
    credit). filing 'mfs' gets nothing (25A(g)(6))."""
    R = RULES['education_credits']
    a, l = R['aotc'], R['llc']
    exps = [min(max(0.0, float(e or 0)), 1e9) for e in (aotc_expenses or [])]
    students = []
    for e in exps:
        first = min(e, a['first_tier']) * a['first_rate']
        second = max(0.0, min(e, a['second_tier_top']) - a['first_tier']) * a['second_rate']
        students.append({'expenses': _r(e), 'first': _r(first), 'second': _r(second),
                         'credit': _r(first + second)})
    aotc_tent = sum(st['credit'] for st in students)
    llc_exp = max(0.0, float(llc_expenses or 0))
    llc_counted = min(llc_exp, l['expense_cap'])
    llc_tent = llc_counted * l['rate']
    mfs = filing == 'mfs'
    f = filing if filing in R['phaseout_start'] else 'single'
    start, rng = R['phaseout_start'][f], R['phaseout_range'][f]
    magi = max(0.0, float(magi or 0))
    excess = max(0.0, magi - start)
    cut_ratio = 1.0 if mfs else min(1.0, excess / rng)
    keep = 1.0 - cut_ratio
    aotc = aotc_tent * keep
    llc = llc_tent * keep
    refundable = aotc * a['refundable_rate'] if refundable_ok else 0.0
    aotc_nonref = aotc - refundable
    nonref_allowed = aotc_nonref + llc
    nonref_used = cap_to_tax(nonref_allowed, tax_before_credits)
    lost = nonref_allowed - nonref_used
    tax = max(0.0, float(tax_before_credits or 0))
    return {
        'filing': filing, 'mfs': mfs, 'magi': _r(magi), 'students': students,
        'aotc_tentative': _r(aotc_tent), 'llc_expenses': _r(llc_exp),
        'llc_counted': _r(llc_counted), 'llc_tentative': _r(llc_tent),
        'phaseout_start': start, 'phaseout_end': start + rng, 'phaseout_range': rng,
        'excess': _r(excess), 'cut_ratio': cut_ratio, 'keep_ratio': keep,
        'aotc': _r(aotc), 'llc': _r(llc), 'refundable': _r(refundable),
        'refundable_ok': refundable_ok, 'aotc_nonrefundable': _r(aotc_nonref),
        'nonrefundable_allowed': _r(nonref_allowed), 'nonrefundable': _r(nonref_used),
        'lost': _r(lost), 'tax_before_credits': _r(tax),
        'tax_after_credits': _r(tax - nonref_used),
        'total': _r(nonref_used + refundable),
    }


def education_credit_compare(expenses):
    """The same expenses for one student under each credit, before the income
    limit (for the AOTC vs LLC comparison): 25A(b)(1) vs 25A(c)(1)."""
    R = RULES['education_credits']
    e = max(0.0, float(expenses or 0))
    aotc = education_credit('single', 0, [e])['aotc_tentative']
    llc = min(e, R['llc']['expense_cap']) * R['llc']['rate']
    return {'expenses': _r(e), 'aotc': _r(aotc), 'llc': _r(llc),
            'aotc_refundable': _r(aotc * R['aotc']['refundable_rate'])}
