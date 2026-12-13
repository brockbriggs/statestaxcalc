"""New York City withholding, NYS-50-T-NYC (1/26) Method II. The p. 27
examples are reproduced exactly."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
import app  # noqa: E402
import taxcalc  # noqa: E402

RULE = taxcalc.RULES['state_withholding']['new-york']['nyc']


@pytest.mark.parametrize('wages,freq,col,n,allow,expected', [
    (400, 'weekly', 'married', 4, 182.75, 5.17),          # 50.25 x .0325 = 1.63 + 3.54
    (5000, 'semimonthly', 'married', 3, 354.10, 184.37),  # 2,145.90 x .0425 = 91.20 + 93.17
    (50000, 'monthly', 'married', 3, 708.20, 2068.73),    # 44,291.80 x .0425 = 1,882.40 + 186.33
    (400, 'weekly', 'single', 3, 153.90, 6.11),           # 79.10 x .0325 = 2.57 + 3.54
    (5000, 'semimonthly', 'single', 1, 250.00, 188.80),   # 2,250 x .0425 = 95.625 -> 95.63 + 93.17
    (50000, 'monthly', 'single', 3, 666.60, 2070.50),     # 44,333.40 x .0425 = 1,884.17 + 186.33
])
def test_publication_examples(wages, freq, col, n, allow, expected):
    r = taxcalc.nyc_withholding(wages, freq, col, n, RULE)
    assert r['table_a'] == allow
    assert r['withholding'] == expected


def test_period_tables_match_annual():
    # Each pay-period row = annual row / periods (over to the dollar, add to the cent)
    periods = {'weekly': 52, 'biweekly': 26, 'semimonthly': 24, 'monthly': 12}
    for fq, n in periods.items():
        for (o, r, a), (ao, ar, aa) in zip(RULE['rate_tables'][fq], RULE['annual_rate_table']):
            assert r == ar and abs(o - ao / n) <= 1 and abs(a - aa / n) <= 0.02


def test_paycheck_adds_city_line():
    inp = dict(app.PAYCHECK_EXAMPLES['new-york'])
    state_only = app.paycheck_for('new-york', inp)
    with_city = app.paycheck_for('new-york', dict(inp, county='nyc'))
    sw = with_city['state_withholding']
    # $65,000 biweekly single, 1 allowance: 2,500 - (192.30 + 38.50) = 2,269.20;
    # (2,269.20 - 962) x 4.15% = 54.25 + 30.12 = 84.37
    assert sw['city_tax'] == 84.37
    assert sw['state_tax'] == state_only['state_income_tax']
    assert with_city['net'] == pytest.approx(state_only['net'] - 84.37, abs=0.001)


def test_page_sitemap_hub():
    c = app.app.test_client()
    h = c.get('/paycheck-calculator/new-york-city').get_data(as_text=True)
    assert 'NYC Paycheck Calculator (2026)' in h and 'id="city-worksheet"' in h
    assert 'canonical" href="https://www.statestaxcalc.com/paycheck-calculator/new-york-city"' in h
    assert '/paycheck-calculator/new-york-city' in c.get('/paycheck-calculator/new-york').get_data(as_text=True)
    assert '/paycheck-calculator/new-york-city' in c.get('/sitemap.xml').get_data(as_text=True)
    assert '/paycheck-calculator/new-york-city' in c.get('/paycheck-calculator').get_data(as_text=True)
