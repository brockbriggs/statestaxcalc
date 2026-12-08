"""Hand-checked cases. Each expected number is worked out in the comment."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
from taxcalc import calculate  # noqa: E402
import taxcalc  # noqa: E402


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
    # before QBI: 92935.225 - 32200 = 60735.225. QBI = 100000 - 7064.775 =
    # 92935.225 x 20% = 18587.05, limited to 20% of 60735.225 = 12147.045
    assert r['qbi_deduction'] == 12147.05
    # taxable 48588.18 -> 2480 + 23788.18*12% = 5334.58
    assert r['federal_income_tax'] == 5334.58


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


def test_overtime_rounding_is_sourced_from_schedule_1a():
    import json
    o = json.load(open('data/rules_2026.json'))['no_tax_on_overtime']
    assert 'UNVERIFIED' not in o['rounding']
    assert 'next lower whole number' in o['rounding_source']['quote']
    # Joint: MAGI 310999 -> excess 10999 -> 10 whole thousands -> 25000 - 1000
    assert calculate(310999, 'married', overtime_premium=30000)['overtime_deduction'] == 24000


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


def test_qbi_deduction_limits():
    from taxcalc import qbi_deduction
    # Under the threshold: 20% of QBI, capped at 20% of taxable income.
    assert abs(qbi_deduction(50000, 100000, 'single') - 10000) < 1e-6
    assert abs(qbi_deduction(50000, 30000, 'single') - 6000) < 1e-6
    # Halfway through the $75,000 phase-in range (no W-2 wages): half of 20%.
    assert abs(qbi_deduction(100000, 201750 + 37500, 'single') - 10000) < 1e-6
    # Joint range is $150,000 wide from $403,500.
    assert abs(qbi_deduction(100000, 403500 + 75000, 'married') - 10000) < 1e-6
    # Past the range only the $400 minimum is left (QBI of $1,000 or more).
    assert qbi_deduction(100000, 300000, 'single') == 400
    # Minimum applies at low income; not below $1,000 of QBI.
    assert qbi_deduction(5000, 1000, 'single') == 400
    assert qbi_deduction(900, 1000, 'single') == 180
    # W-2 income gets no QBI deduction.
    assert calculate(60000, 'single')['qbi_deduction'] == 0


def test_estimated_tax_plan_safe_harbor_rules():
    # 6654(d)(1)(B): lesser of 90% current / 100% prior; (C) 110% if prior AGI > 150k
    p = taxcalc.estimated_tax_plan(10000, 8000, 52000)
    assert p['required_annual'] == 8000 and p['installment'] == 2000 and p['used'] == 'prior'
    p = taxcalc.estimated_tax_plan(12000, 8500, 160000)          # 110% -> 9,350 < 10,800
    assert p['prior_rate'] == 1.10 and p['required_annual'] == 9350
    p = taxcalc.estimated_tax_plan(10000, 20000, 52000)          # 90% wins
    assert p['required_annual'] == 9000 and p['used'] == 'current'
    p = taxcalc.estimated_tax_plan(10000, None)                   # no prior return
    assert p['required_annual'] == 9000 and p['by_prior'] is None
    p = taxcalc.estimated_tax_plan(10000, 0.0, 30000)            # $0 tax last year
    assert p['required_annual'] == 0 and not p['payments_needed']
    # Withholding comes off before splitting (6654(g)); $1,000 test (6654(e)(1))
    p = taxcalc.estimated_tax_plan(10000, 8000, 52000, withholding=4000)
    assert p['annual_to_pay'] == 4000 and p['installment'] == 1000
    p = taxcalc.estimated_tax_plan(4900, 8000, 52000, withholding=4000)
    assert not p['payments_needed'] and p['installment'] == 0


def test_estimated_tax_due_dates_weekdays():
    import datetime
    e = taxcalc.RULES['estimated_tax']
    for d in e['due_dates_2026'] + e['due_dates_2027'] + [e['skip_january_if_filed_by']]:
        assert datetime.date.fromisoformat(d).weekday() < 5, d
    # Jan 15 2028 is a Saturday; Jan 17 2028 is MLK Day (third Monday) -> Jan 18
    assert datetime.date(2028, 1, 15).weekday() == 5
    mondays = [x for x in range(1, 32) if datetime.date(2028, 1, x).weekday() == 0]
    assert mondays[2] == 17 and e['due_dates_2027'][3] == '2028-01-18'


def test_s_corp_compare_hand_checked():
    c = taxcalc.s_corp_compare(100000, 50000, 'single', 1500)
    # Sole prop: SE 92,350 x 15.3% = 14,129.55; taxable 61,468.18 -> 8,235.00
    assert c['sole_prop_total'] == 22364.55
    # S corp: employer 3,100 + 725 + FUTA 42; K-1 = 100,000 - 50,000 - 3,867 - 1,500
    assert c['futa'] == 42 and c['k1'] == 44633
    # QBI 20% x 44,633 = 8,926.60; taxable 69,606.40 -> 5,800 + 19,206.40 x 22%
    assert c['qbi_deduction'] == 8926.6 and c['income_tax'] == 10025.41
    assert c['s_corp_total'] == 17717.41 and c['savings'] == 3147.14


def test_s_corp_qbi_wage_limit():
    # Fully above range: wage limit 50% x 120,000 = 60,000 > 20% of K-1 -> no cut
    c = taxcalc.s_corp_compare(400000, 120000, 'single')
    assert c['k1'] == 270778 and c['qbi_deduction'] == 54155.6
    assert c['income_tax'] == 80952.09 and c['s_corp_total'] == 99354.09
    # Inside the phase-in range: wage limit 20,000 < 41,379.60 tentative
    c = taxcalc.s_corp_compare(250000, 40000, 'single')
    over = 230798 - 201750
    expected = 41379.6 - (41379.6 - 20000) * over / 75000
    assert c['before_qbi'] == 230798
    assert abs(c['qbi_deduction'] - expected) < 0.01
    # 1099 worker (no W-2 wages) unchanged: phase-out to $400 minimum above range
    assert taxcalc.qbi_deduction(300000, 400000, 'single') == 400
    # Salary can't exceed profit
    assert taxcalc.s_corp_compare(30000, 90000)['salary'] == 30000


def test_capital_gains_stacking_0_and_15():
    # Single, $60,000 wages + $30,000 LTCG. Taxable 90,000 - 16,100 = 73,900;
    # ordinary 43,900 -> 1,240 + 31,500 x 12% = 5,020. 0% room: 49,450 - 43,900
    # = 5,550; rest 24,450 x 15% = 3,667.50. Total 8,687.50; gain tax 3,667.50.
    c = taxcalc.capital_gains_tax(60000, 30000, 0, 'single')
    assert c['ordinary_tax'] == 5020.00
    assert c['at_0'] == 5550.00 and c['at_15'] == 24450.00 and c['at_20'] == 0.0
    assert c['income_tax'] == 8687.50
    assert c['tax_on_gain'] == 3667.50


def test_capital_gains_niit_joint():
    # MFJ $300,000 wages + $100,000 LTCG: all gain at 15% (15,000);
    # NIIT 3.8% x min(100,000, 400,000 - 250,000) = 3,800.
    c = taxcalc.capital_gains_tax(300000, 100000, 0, 'married')
    assert c['at_15'] == 100000.00 and c['niit'] == 3800.00
    assert c['tax_on_gain'] == 18800.00


def test_capital_gains_20_percent_band():
    # Single $500,000 wages + $100,000 LTCG: taxable 583,900, ordinary 483,900;
    # 15% to 545,500 -> 61,600; 20% on 38,400. 9,240 + 7,680 + NIIT 3,800.
    c = taxcalc.capital_gains_tax(500000, 100000, 0, 'single')
    assert c['at_15'] == 61600.00 and c['at_20'] == 38400.00
    assert c['tax_on_gain'] == 20720.00


def test_capital_gains_short_term_is_ordinary():
    # HOH $30,000 other + $5,000 short-term + $10,000 long-term: taxable 20,850;
    # ordinary 10,850 at 10% = 1,085; LTCG all under 66,200 -> 0%.
    c = taxcalc.capital_gains_tax(30000, 10000, 5000, 'hoh')
    assert c['income_tax'] == 1085.00 and c['at_0'] == 10000.00
    assert c['tax_on_gain'] == 500.00


def test_se_tax_zero_under_400_net_earnings():
    # 1402(b)(2): $430 profit x 92.35% = 397.11 < 400 -> no SE tax.
    assert taxcalc.payroll_tax(430, 'single', True)['total'] == 0.0
    # $440 x 92.35% = 406.34 -> 406.34 x 15.3% = 62.17
    assert round(taxcalc.payroll_tax(440, 'single', True)['total'], 2) == 62.17


def test_schedule_se_wage_base_cap_with_w2_wages():
    # $100,000 profit, $150,000 W-2: line 6 = 92,350; line 9 = 184,500 - 150,000
    # = 34,500; line 10 = 34,500 x 12.4% = 4,278; line 11 = 92,350 x 2.9% =
    # 2,678.15; line 12 = 6,956.15. Form 8959: 200,000 - 150,000 = 50,000;
    # (92,350 - 50,000) x 0.9% = 381.15.
    c = taxcalc.schedule_se(100000, 150000, 'single')
    assert c['line6'] == 92350.00 and c['line9'] == 34500.00
    assert c['line10'] == 4278.00 and c['line11'] == 2678.15
    assert c['line12'] == 6956.15 and c['additional_medicare'] == 381.15


def test_schedule_se_w2_above_wage_base_and_minimum():
    c = taxcalc.schedule_se(50000, 200000, 'married')
    assert c['line9'] == 0.0 and c['line10'] == 0.0
    assert c['line12'] == round(50000 * 0.9235 * 0.029, 2)
    assert taxcalc.schedule_se(430)['line12'] == 0.0 and not taxcalc.schedule_se(430)['owes']


def test_car_loan_interest_cap_and_round_up_phaseout():
    # 26 CFR 1.163-16(h)(3)(ii)(B) Example 2: $24,200 over -> 25 x $200 = $5,000 off
    assert taxcalc.car_loan_interest_deduction(7000, 124200, 'single') == 2000
    # Cap $10,000 per return, no phase-out under the threshold
    assert taxcalc.car_loan_interest_deduction(12000, 90000, 'married') == 10000
    # Joint threshold $200,000: $1 over a full $10,000 -> 11 x $200 = $2,200 off
    assert taxcalc.car_loan_interest_deduction(10000, 210001, 'married') == 7800
    # Single: $149,000 MAGI leaves $200; anything over is $0
    assert taxcalc.car_loan_interest_deduction(10000, 149000, 'single') == 200
    assert taxcalc.car_loan_interest_deduction(10000, 149001, 'single') == 0
    # Head of household uses the $100,000 threshold; $1,000 over exactly -> 1 x $200
    assert taxcalc.car_loan_interest_deduction(5000, 101000, 'hoh') == 4800


def test_car_loan_interest_in_calculate():
    # Single $108,500 wages: AGI 108,500, $8,500 over -> 9 x 200 = 1,800 off $4,000 = $2,200.
    # Taxable 92,400 -> 1,240 + 4,560 + 42,000 x 22% = 15,040; with it 90,200 -> 14,556.
    r = taxcalc.calculate(108500, 'single', car_loan_interest=4000)
    assert r['car_loan_deduction'] == 2200
    assert r['taxable_income'] == 90200
    assert r['federal_income_tax'] == 14556
    assert r['new_law_savings'] == 484


def test_overtime_pay_and_qualified_premium():
    # $25/h, 40 + 10 h: 1,000 + 10 x 37.50 = 1,375; qualified premium 10 x 12.50 = 125
    w = taxcalc.overtime_pay(25, 40, 10)
    assert w['regular'] == 1000 and w['overtime'] == 375 and w['total'] == 1375
    assert w['qualified_premium'] == 125
    # Double time is extra pay but adds nothing to the qualified premium
    w = taxcalc.overtime_pay(20, 40, 5, 4)
    assert w['overtime'] == 150 and w['double'] == 160 and w['total'] == 1110
    assert w['qualified_premium'] == 50
    assert taxcalc.qualified_overtime_premium(30, 10) == 150


def test_marginal_rate():
    assert taxcalc.marginal_rate(48900, 'single') == 0.12
    assert taxcalc.marginal_rate(50400, 'single') == 0.22
    assert taxcalc.marginal_rate(10**7, 'married') == 0.37


def test_early_withdrawal_penalty_and_exceptions():
    ew = taxcalc.early_withdrawal(20000, 50, 'plan')
    assert ew['penalty'] == 2000 and ew['withholding'] == 4000
    # Age-55 separation exception: plans only
    assert taxcalc.early_withdrawal(20000, 56, 'plan', separated_55=True)['penalty'] == 0
    assert taxcalc.early_withdrawal(20000, 56, 'ira', separated_55=True)['penalty'] == 2000
    # 59 1/2 or older: no penalty; IRA default withholding 10%
    ew = taxcalc.early_withdrawal(20000, 59.5, 'ira')
    assert ew['penalty'] == 0 and ew['withholding'] == 2000
    assert taxcalc.early_withdrawal(20000, 59, 'ira')['penalty'] == 2000
