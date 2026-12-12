"""R15: Ohio paycheck page, percentage method for wages paid from Aug. 1, 2026."""
import app
from taxcalc import RULES, state_withholding


def test_rows_consistent_with_rates():
    # Each plus = previous plus + width x previous rate (to the cent).
    for freq, rows in RULES['state_withholding']['ohio']['rate_tables'].items():
        for prev, row in zip(rows, rows[1:]):
            assert abs(prev[2] + (row[0] - prev[0]) * prev[1] - row[2]) <= 0.006, (freq, row)


def test_table_cells_and_annual_formula():
    # Weekly $600, 0 exemptions: 8.02 + 2.99% x 99.04 = 10.98.
    assert state_withholding('ohio', 600, 'weekly', 'single', 0)['withholding'] == 10.98
    # Biweekly $1,500, 1 exemption: 1,475 -> 16.03 + 2.99% x 473.08 = 30.18
    # (annual formula: (39,000 - 650 - 26,050) x 2.99% + 416.80 = 784.57 / 26 = 30.18).
    assert state_withholding('ohio', 1500, 'biweekly', 'single', 1)['withholding'] == 30.18
    # Monthly $10,000, 2 exemptions: 9,891.66 -> 218.99 + 3.4% x 1,558.33 = 271.97.
    assert state_withholding('ohio', 10000, 'monthly', 'married', 2)['withholding'] == 271.97
    # First bracket: semimonthly $1,000, 0 exemptions: 1.6% = 16.00.
    assert state_withholding('ohio', 1000, 'semimonthly', 'hoh', 0)['withholding'] == 16.0


def test_ohio_page_live():
    c = app.app.test_client()
    html = c.get('/paycheck-calculator/ohio').get_data(as_text=True)
    assert 'Ohio income tax withheld per check' in html
    assert '$45.13' in html  # example: $2,000 biweekly, 1 exemption
    assert 'school district income tax and city (municipal) income tax' in html
    assert 'Ohio income tax calculator: not verified yet' in html
    assert '/paycheck-calculator/ohio' in c.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/ohio<' in c.get('/sitemap.xml').get_data(as_text=True)
