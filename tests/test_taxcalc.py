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


# --- Senior calculator: 26 USC 86 Social Security taxability + 63(f) 65+ ---

def test_ss_below_base_amount_not_taxed():
    # provisional = 0 + 20000/2 = 10000 <= 25000 base -> 0 taxable
    r = calculate(0, 'single', ss_benefits=20000)
    assert r['taxable_ss'] == 0 and r['federal_income_tax'] == 0
    assert r['payroll']['total'] == 0 and r['take_home'] == 20000


def test_ss_tier1_only():
    # provisional = 20000 + 6000 = 26000; tier1 = min(6000, (26000-25000)/2=500) = 500
    r = calculate(0, 'single', other_income=20000, ss_benefits=12000)
    assert r['provisional_income'] == 26000
    assert r['taxable_ss'] == 500


def test_ss_tier2_single_worked_example():
    # provisional = 30000 + 12000 = 42000
    # tier1 = min(12000, 8500) = 8500
    # tier2 = min(0.85*(42000-34000)=6800 + min(8500, 4500)=4500 -> 11300, 0.85*24000=20400)
    r = calculate(0, 'single', seniors=1, other_income=30000, ss_benefits=24000)
    assert r['taxable_ss'] == 11300
    assert r['agi'] == 41300
    assert r['additional_standard_deduction'] == 2050
    assert r['senior_deduction'] == 6000
    # taxable 41300 - 16100 - 2050 - 6000 = 17150 -> 1240 + 4750*12% = 1810
    assert r['taxable_income'] == 17150
    assert r['federal_income_tax'] == 1810.00
    # without senior deduction: 23150 -> 1240 + 10750*12% = 2530 -> saves 720
    assert r['new_law_savings'] == 720.00
    assert r['payroll']['total'] == 0  # pensions and SS carry no FICA


def test_ss_85_percent_cap_joint():
    # provisional = 60000 + 20000 = 80000; tier1 = min(20000, 24000) = 20000
    # 0.85*(80000-44000)=30600 + min(20000, 6000)=6000 = 36600 > 0.85*40000 = 34000
    r = calculate(0, 'married', seniors=2, other_income=60000, ss_benefits=40000)
    assert r['taxable_ss'] == 34000
    assert r['agi'] == 94000
    assert r['additional_standard_deduction'] == 3300   # 1650 x 2
    assert r['senior_deduction'] == 12000
    # taxable 94000 - 32200 - 3300 - 12000 = 46500 -> 2480 + 21700*12% = 5084
    assert r['federal_income_tax'] == 5084.00


def test_senior_deduction_phases_out_on_agi_including_taxable_ss():
    # provisional = 100000 + 15000 = 115000; tier2 capped at 0.85*30000 = 25500
    # AGI 125500; senior 6000 - (125500-75000)*6% = 6000 - 3030 = 2970
    r = calculate(0, 'single', seniors=1, other_income=100000, ss_benefits=30000)
    assert r['taxable_ss'] == 25500
    assert r['senior_deduction'] == 2970


def test_hoh_uses_unmarried_amounts():
    r = calculate(0, 'hoh', seniors=1, other_income=20000, ss_benefits=12000)
    assert r['additional_standard_deduction'] == 2050
    assert r['taxable_ss'] == 500


def test_wages_get_fica_other_income_does_not():
    r = calculate(10000, 'single', other_income=10000)
    assert r['payroll']['total'] == 765.00   # 10000 * 7.65%
    assert r['gross_income'] == 20000
