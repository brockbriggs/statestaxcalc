"""Hand-checked cases. Each expected number is worked out in the comment."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
from taxcalc import calculate  # noqa: E402


def test_single_w2_150k():
    r = calculate(150000, 'single')
    # FICA: 150000*6.2% = 9300 + 150000*1.45% = 2175
    assert r['payroll']['total'] == 11475.00
    # 150000 - 16100 = 133900 taxable
    assert r['taxable_income'] == 133900.00
    # 1240 + 4560 + 12166 + (133900-105700)*24% = 6768
    assert r['federal_income_tax'] == 24734.00
    assert r['take_home'] == 150000 - 24734 - 11475


def test_mfj_1099_100k_se_tax_and_half_deduction():
    r = calculate(100000, 'married', is_1099=True)
    # net earnings 92350; SS 12.4% = 11451.40; Medicare 2.9% = 2678.15
    assert r['payroll']['total'] == 14129.55
    # AGI = 100000 - 14129.55/2
    assert r['agi'] == 92935.23
    # taxable 60735.225 -> 2480 + 35935.225*12% = 6792.23
    assert r['federal_income_tax'] == 6792.23


def test_social_security_wage_base_and_additional_medicare():
    r = calculate(300000, 'single')
    assert r['payroll']['social_security'] == 11439.00   # 184500 * 6.2%
    assert r['payroll']['medicare'] == 4350.00
    assert r['payroll']['additional_medicare'] == 900.00  # (300000-200000)*0.9%


def test_overtime_premium_deduction():
    r = calculate(80000, 'single', overtime_premium=5000)
    assert r['overtime_deduction'] == 5000
    # taxable 58900 -> 1240 + 4560 + 8500*22% = 7670
    assert r['federal_income_tax'] == 7670.00
    assert r['new_law_savings'] == 1100.00  # 5000 * 22%


def test_overtime_cap_single_vs_joint():
    assert calculate(100000, 'single', overtime_premium=20000)['overtime_deduction'] == 12500
    assert calculate(100000, 'married', overtime_premium=30000)['overtime_deduction'] == 25000


def test_tips_phaseout_rounds_down_per_1000():
    # MAGI 160500 -> excess 10500 -> 10 whole thousands -> -1000
    r = calculate(160500, 'single', tips=25000)
    assert r['tips_deduction'] == 24000


def test_senior_deduction_phaseout_joint():
    # MAGI 200000, threshold 150000 -> 6000 - 50000*6% = 3000 each
    r = calculate(200000, 'married', seniors=2)
    assert r['senior_deduction'] == 6000


def test_senior_count_capped_for_single():
    assert calculate(50000, 'single', seniors=2)['senior_deduction'] == 6000


def test_zero_income():
    r = calculate(0, 'single')
    assert r['total_tax'] == 0 and r['effective_rate'] == 0


def test_state_flat_tax_on_agi():
    az = {'has_income_tax': True, 'brackets': {'single': [[0, 999999999, 0.025]]}}
    assert calculate(100000, 'single', state=az)['state_tax'] == 2500.00


@pytest.mark.parametrize('filing', ['single', 'married', 'hoh'])
def test_monotonic_take_home(filing):
    prev = -1
    for inc in range(0, 1_000_001, 5000):
        th = calculate(inc, filing)['take_home']
        assert th >= prev
        prev = th


def test_overtime_phaseout_single_rounds_down_per_1000():
    # MAGI 160500 -> excess 10500 -> 10 whole thousands -> 12500 - 1000
    assert calculate(160500, 'single', overtime_premium=20000)['overtime_deduction'] == 11500


def test_overtime_phaseout_fully_gone_single():
    # 150000 + 12500/100*1000 = 275000 -> zero; 274999 -> 124 -> 100 left
    assert calculate(275000, 'single', overtime_premium=12500)['overtime_deduction'] == 0
    assert calculate(274999, 'single', overtime_premium=12500)['overtime_deduction'] == 100


def test_overtime_phaseout_joint_starts_at_300k():
    assert calculate(300000, 'married', overtime_premium=25000)['overtime_deduction'] == 25000
    # excess 10000 -> -1000
    assert calculate(310000, 'married', overtime_premium=25000)['overtime_deduction'] == 24000


def test_overtime_does_not_reduce_fica():
    a = calculate(70840, 'single')
    b = calculate(70840, 'single', overtime_premium=4200)
    assert a['payroll']['total'] == b['payroll']['total'] == 5419.26  # 70840 * 7.65%
