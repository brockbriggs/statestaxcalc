"""2027 payroll data: draft Pub. 15-T (2027) Worksheet 1A tables and the
2027 Social Security wage base (SSA 2027 fact sheet). Hand-checked."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
import taxcalc  # noqa: E402
from taxcalc import RULES_2027, paycheck, withholding_per_period  # noqa: E402
from test_paycheck import _rows_from_brackets  # noqa: E402


@pytest.mark.parametrize('filing', ['single', 'married', 'hoh'])
def test_2027_tables_match_2027_brackets(filing):
    # STANDARD starts at std deduction - line 1g: $33,200 - $12,900 = $20,300
    # MFJ; $16,600 - $8,600 = $8,000 single; $24,925 - $8,600 = $16,325 HOH.
    w = RULES_2027['withholding_pub15t']
    br = RULES_2027['federal_brackets'][filing]
    sd = RULES_2027['standard_deduction'][filing]
    assert _rows_from_brackets(sd - w['step1g_adjustment'][filing], br) == w['standard'][filing]
    for b, p in zip(_rows_from_brackets(sd / 2, br, halve=True), w['step2_checkbox'][filing]):
        assert abs(b[0] - p[0]) <= 0.5 and abs(b[1] - p[1]) <= 0.5 and b[2] == p[2]
    assert w['status'] in ('draft', 'final')


def test_2027_row_edges_per_status():
    # Draft p15t: single row at $60,025 = $5,987.00 + 22%; MFJ $124,350 =
    # $11,974.00 + 22%; HOH $85,975 = $7,993.00 + 22%.
    w = RULES_2027['withholding_pub15t']['standard']
    assert [60025, 5987.0, 0.22] in w['single']
    assert [124350, 11974.0, 0.22] in w['married']
    assert [85975, 7993.0, 0.22] in w['hoh']


def test_2027_biweekly_single_salary():
    # $60,000 / 26 = 2,307.69; x 26 = 59,999.94; - 8,600 = 51,399.94
    # 2027 row 20,800: 1,280 + 30,599.94 x 12% = 4,951.99; / 26 = 190.46
    r = withholding_per_period(2307.69, 'biweekly', 'single', year=2027)
    assert r['adjusted_annual_wage'] == 51399.94
    assert r['withholding'] == 190.46
    # 2026 unchanged: 193.08 (tests/test_paycheck.py)
    assert withholding_per_period(2307.69, 'biweekly', 'single')['withholding'] == 193.08


def test_2027_social_security_wage_base():
    # 6.2% x $192,300 = $11,922.60 (2026: 6.2% x $184,500 = $11,439.00)
    assert RULES_2027['fica']['social_security_wage_base'] == 192300
    r = paycheck('monthly', 'single', salary=300000, year=2027)
    assert r['annual']['social_security'] == 11922.60
    assert r['hits_wage_base']
    assert paycheck('monthly', 'single', salary=300000)['annual']['social_security'] == 11439.00


def test_unknown_year_rejected():
    with pytest.raises(ValueError):
        taxcalc.withholding_per_period(1000, year=2025)
