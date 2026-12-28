"""R18: Arizona paycheck page (Form A-4 elected percentage)."""
import app
from taxcalc import state_withholding


def test_elected_percent_math():
    assert state_withholding('arizona', 2000, 'biweekly', elected_rate=0.035)['withholding'] == 70.0
    assert state_withholding('arizona', 1234.56, 'weekly', elected_rate=0.005)['withholding'] == 6.17
    # No A-4 (or a rate not on the form) -> 2.0%
    assert state_withholding('arizona', 2000, 'biweekly')['withholding'] == 40.0
    assert state_withholding('arizona', 2000, 'biweekly', elected_rate=0.027)['rate'] == 0.02
    assert state_withholding('arizona', 2000, 'biweekly', elected_rate=0.0)['withholding'] == 0.0


def test_wages_exclude_401k_and_health():
    p = app.paycheck_for('arizona', dict(app.PAYCHECK_EXAMPLES['arizona'], k401=100.0, health=50.0, elected_rate=0.03))
    assert p['state_withholding']['wages'] == round(p['gross'] - 150, 2)


def test_arizona_page_live():
    c = app.app.test_client()
    html = c.get('/paycheck-calculator/arizona?pay_type=salary&salary=52000&frequency=biweekly&filing=single&az_rate=3.5').get_data(as_text=True)
    assert 'Arizona income tax withheld per check' in html and '$70.00' in html
    # T8c (2026-12-28): Arizona state tax verified from the 2026 Form 140 instructions.
    page = c.get('/paycheck-calculator/arizona').get_data(as_text=True)
    assert 'Arizona income tax calculator</a>' in page and 'not verified yet' not in page
    assert '/paycheck-calculator/arizona<' in c.get('/sitemap.xml').get_data(as_text=True)
