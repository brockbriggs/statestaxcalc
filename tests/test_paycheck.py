"""Paycheck engine (Pub. 15-T 2026 Worksheet 1A). Each expected number is
worked out by hand in the comment."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
import taxcalc  # noqa: E402
from taxcalc import paycheck, RULES  # noqa: E402


def _rows_from_brackets(start, brackets, halve=False):
    """Rebuild a Pub. 15-T table: 0% up to `start`, then each 2026 bracket
    (bracket edges halved for the Step 2 checkbox table)."""
    f = 0.5 if halve else 1.0
    rows, base, lower = [[0, 0, 0]], 0.0, 0.0
    for upper, rate in brackets:
        rows.append([start + lower * f, round(base, 2), rate])
        if upper is None:
            break
        base += (upper - lower) * f * rate
        lower = upper
    return rows


@pytest.mark.parametrize('filing', ['single', 'married', 'hoh'])
def test_pub15t_tables_match_2026_brackets(filing):
    # STANDARD table starts at standard deduction - line 1g ($32,200 - $12,900 =
    # $19,300 MFJ; $16,100 - $8,600 = $7,500 single; $24,150 - $8,600 = $15,550 HOH)
    w = RULES['withholding_pub15t']
    brackets = RULES['federal_brackets'][filing]
    start = RULES['standard_deduction'][filing] - w['step1g_adjustment'][filing]
    assert _rows_from_brackets(start, brackets) == w['standard'][filing]
    # Checkbox table: half the standard deduction, half-width brackets
    half = RULES['standard_deduction'][filing] / 2
    built = _rows_from_brackets(half, brackets, halve=True)
    printed = w['step2_checkbox'][filing]
    for b, p in zip(built, printed):
        assert abs(b[0] - p[0]) <= 0.5 and abs(b[1] - p[1]) <= 0.5 and b[2] == p[2]


def test_biweekly_single_salary():
    # $60,000 / 26 = 2,307.69; x 26 = 59,999.94; - 8,600 = 51,399.94
    # row 19,900: 1,240 + 31,499.94 x 12% = 5,019.99; / 26 = 193.08
    r = paycheck('biweekly', 'single', salary=60000)
    assert r['gross'] == 2307.69
    assert r['worksheet']['adjusted_annual_wage'] == 51399.94
    assert r['federal_withholding'] == 193.08
    # SS 2,307.69 x 6.2% = 143.08; Medicare x 1.45% = 33.46
    assert r['social_security'] == 143.08 and r['medicare'] == 33.46
    assert r['net'] == round(2307.69 - 193.08 - 143.08 - 33.46, 2)  # 1,938.07


def test_weekly_married_hourly_with_overtime():
    # $25 x 40 = 1,000 + 5 h x 37.50 = 187.50 -> 1,187.50 a week
    # x 52 = 61,750 - 12,900 = 48,850; row 44,100: 2,480 + 4,750 x 12% = 3,050
    # / 52 = 58.65
    r = paycheck('weekly', 'married', hourly_rate=25, hours=40, overtime_hours=5)
    assert r['gross'] == 1187.50
    assert r['federal_withholding'] == 58.65
    # with $2,000 Step 3 credits: 2,000 / 52 = 38.46 -> 58.65 - 38.46 = 20.19
    r2 = paycheck('weekly', 'married', hourly_rate=25, hours=40, overtime_hours=5, step3=2000)
    assert r2['federal_withholding'] == 20.19


def test_semimonthly_hoh_with_401k():
    # $90,000 / 24 = 3,750; 401(k) $200 -> 3,550 x 24 = 85,200 - 8,600 = 76,600
    # row 33,250: 1,770 + 43,350 x 12% = 6,972; / 24 = 290.50
    r = paycheck('semimonthly', 'hoh', salary=90000, pretax_401k=200)
    assert r['federal_withholding'] == 290.50
    # 401(k) is still subject to FICA: 3,750 x 6.2% = 232.50, x 1.45% = 54.375
    assert r['social_security'] == 232.50
    assert abs(r['medicare'] - 54.38) <= 0.01
    assert r['fica_wages'] == 3750.00 and r['income_tax_wages'] == 3550.00


def test_monthly_single_step2_with_health():
    # $5,000 - $150 health (section 125) = 4,850 x 12 = 58,200; Step 2 -> 1g = 0
    # checkbox row 33,250: 2,900 + 24,950 x 22% = 8,389; / 12 = 699.08
    r = paycheck('monthly', 'single', salary=60000, pretax_health=150, step2=True)
    assert r['federal_withholding'] == 699.08
    # health premiums are FICA-exempt: 4,850 x 6.2% = 300.70; x 1.45% = 70.325
    assert r['social_security'] == 300.70
    assert abs(r['medicare'] - 70.33) <= 0.01


def test_low_wage_withholds_zero_and_step4():
    # $500 biweekly single: 13,000 - 8,600 = 4,400 < 7,500 -> $0
    r = paycheck('biweekly', 'single', salary=13000)
    assert r['federal_withholding'] == 0.0
    # Step 4(c) extra $25 a check is added on top
    assert paycheck('biweekly', 'single', salary=13000, step4c=25)['federal_withholding'] == 25.0


def test_annual_wage_base_and_additional_medicare():
    # $260,000 salary: SS stops at $184,500 x 6.2% = 11,439;
    # Additional Medicare withholding 0.9% x (260,000 - 200,000) = 540
    r = paycheck('biweekly', 'single', salary=260000)
    assert r['annual']['social_security'] == 11439.00
    assert r['annual']['additional_medicare'] == 540.00
    assert r['hits_wage_base'] and r['over_additional_medicare']


def test_every_frequency_in_rules():
    assert set(taxcalc.PAY_FREQUENCIES) == set(RULES['withholding_pub15t']['pay_periods'])
