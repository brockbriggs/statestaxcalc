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

FILING_STATUSES = ('single', 'married', 'hoh')


def _r(x):
    return round(x + 0.0, 2)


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


def state_bracket_tax(taxable, brackets):
    """State data format: [[low, high, rate], ...]."""
    tax = 0.0
    for low, high, rate in brackets:
        if taxable > low:
            tax += (min(taxable, high) - low) * rate
    return tax


def _phaseout_per_1000(amount, magi, start, per_1000):
    excess = magi - start
    if excess <= 0:
        return amount
    return max(0.0, amount - math.floor(excess / 1000) * per_1000)


def payroll_tax(income, filing, is_1099):
    """FICA for W-2 wages or SE tax for 1099 net profit."""
    fica = RULES['fica']
    addl_thr = fica['additional_medicare_threshold'][filing]
    if is_1099:
        se = RULES['self_employment']
        base = income * se['net_earnings_factor']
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


def calculate(income, filing='single', is_1099=False, state=None,
              overtime_premium=0.0, tips=0.0, seniors=0):
    """Return a full breakdown. income = gross W-2 wages or 1099 net profit,
    including any overtime and tips. overtime_premium = only the 'half' of
    time-and-a-half. seniors = number of filers age 65+ (0-2)."""
    if filing not in FILING_STATUSES:
        filing = 'single'
    income = max(0.0, float(income or 0))
    overtime_premium = min(max(0.0, float(overtime_premium or 0)), income)
    tips = min(max(0.0, float(tips or 0)), income)
    seniors = max(0, min(int(seniors or 0), 2 if filing == 'married' else 1))

    pay = payroll_tax(income, filing, is_1099)
    agi = income - pay['se_deduction']
    magi = agi

    std = RULES['standard_deduction'][filing]

    t = RULES['no_tax_on_tips']
    tips_ded = _phaseout_per_1000(min(tips, t['cap']), magi,
                                  t['phaseout_start'][filing], t['phaseout_per_1000'])

    o = RULES['no_tax_on_overtime']
    ot_ded = _phaseout_per_1000(min(overtime_premium, o['cap'][filing]), magi,
                                o['phaseout_start'][filing], o['phaseout_per_1000'])

    s = RULES['senior_deduction']
    per_person = max(0.0, s['amount_per_person']
                     - max(0.0, magi - s['phaseout_start'][filing]) * s['phaseout_rate'])
    senior_ded = per_person * seniors

    taxable = max(0.0, agi - std - tips_ded - ot_ded - senior_ded)
    income_tax = bracket_tax(taxable, RULES['federal_brackets'][filing])

    # Savings from the new deductions, for the overtime/tips/senior pages.
    no_new = max(0.0, agi - std)
    new_law_savings = bracket_tax(no_new, RULES['federal_brackets'][filing]) - income_tax

    state_tax = 0.0
    if state and state.get('has_income_tax'):
        state_tax = state_bracket_tax(agi, state.get('brackets', {}).get(filing, []))

    federal_total = income_tax + pay['total']
    total = federal_total + state_tax

    return {
        'filing_status': filing,
        'income': _r(income),
        'is_1099': bool(is_1099),
        'payroll': {k: _r(v) for k, v in pay.items()},
        'agi': _r(agi),
        'standard_deduction': _r(std),
        'tips_deduction': _r(tips_ded),
        'overtime_deduction': _r(ot_ded),
        'senior_deduction': _r(senior_ded),
        'taxable_income': _r(taxable),
        'federal_income_tax': _r(income_tax),
        'new_law_savings': _r(new_law_savings),
        'state_tax': _r(state_tax),
        'federal_total': _r(federal_total),
        'total_tax': _r(total),
        'effective_rate': _r(total / income * 100) if income else 0.0,
        'take_home': _r(income - total),
    }
