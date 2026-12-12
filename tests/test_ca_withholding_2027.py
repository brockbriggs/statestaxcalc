"""California EDD 2027 Method B (27methb.pdf), backlog R8."""
import taxcalc
from taxcalc import RULES_2027, state_withholding


def ca():
    return RULES_2027['state_withholding']['california']


def test_example_d_weekly_hoh():
    # 27methb.pdf Example D: $950 weekly, head of household, 3 allowances.
    r = state_withholding('california', 950, 'weekly', 'hoh', 3, year=2027)
    assert r['standard_deduction'] == 227
    assert r['taxable'] == 723.0
    assert r['computed'] == 11.05
    assert r['credit'] == 10.03
    assert r['withholding'] == 1.02


def test_example_a_low_income():
    # Example A: $210 weekly, single, 1 allowance: under the $376 Table 1 amount.
    r = state_withholding('california', 210, 'weekly', 'single', 1, year=2027)
    assert r['exempt'] and r['withholding'] == 0.0


def test_table_cells():
    c = ca()
    assert c['low_income']['monthly']['married_2'] == 3255
    assert c['standard_deduction']['semimonthly']['single'] == 246
    assert c['exemption_allowance']['biweekly'][10] == 66.85
    # Last row plus amounts quoted from Tables 20, 24, 28.
    assert c['rate_tables']['monthly']['single'][-1] == [83334, 0.1463, 9458.69]
    assert c['rate_tables']['weekly']['married'][-1] == [29547, 0.1463, 3272.89]
    assert c['rate_tables']['biweekly']['hoh'][-1] == [39770, 0.1463, 4227.04]


def test_plus_column_consistent():
    # Each row's plus = previous plus + width x previous rate (to the cent).
    for freq, tables in ca()['rate_tables'].items():
        for status, rows in tables.items():
            for prev, row in zip(rows, rows[1:]):
                assert abs(prev[2] + (row[0] - prev[0]) * prev[1] - row[2]) <= 0.011, (freq, status, row)


def test_hand_checked_monthly_single():
    # $6,000 monthly, single, 1 allowance: 6,000 - 492 = 5,508 (row over 4,958 at 8.8%)
    rows = ca()['rate_tables']['monthly']['single']
    row = [r for r in rows if 5508 > r[0]][-1]
    assert row[0] == 4958 and row[1] == 0.088
    # by hand: plus 10.49 + 28.82 + 57.55 + 91.48 = 188.34; + 550 x 8.8% = 236.74; - 14.48 = 222.26
    assert row[2] == 188.34
    expect = 222.26
    assert state_withholding('california', 6000, 'monthly', 'single', 1, year=2027)['withholding'] == expect


def test_2026_unchanged_and_other_states_none_for_2027():
    assert state_withholding('california', 950, 'weekly', 'hoh', 3)['low_income'] == 727
    assert state_withholding('illinois', 1000, year=2027) is None


def test_sdi_2027():
    sdi = RULES_2027['state_payroll']['california'][0]
    assert sdi['rate'] == 0.014 and sdi['wage_cap'] is None
    assert '1.4 percent' in sdi['quotes'][0]['text']
