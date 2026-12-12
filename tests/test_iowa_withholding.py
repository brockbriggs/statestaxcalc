"""R21: Iowa paycheck page (2026 withholding formula, revenue.iowa.gov/media/53)."""
import app
from taxcalc import state_withholding as sw


def test_six_official_examples():
    assert sw('iowa', 2100, 'biweekly', 'single', allowance_amount=40)['withholding'] == 59.26   # Ex. 1
    assert sw('iowa', 2100, 'biweekly', 'married', allowance_amount=80)['withholding'] == 38.72  # Ex. 2
    assert sw('iowa', 2100, 'biweekly', 'hoh', allowance_amount=160)['withholding'] == 45.15     # Ex. 3
    assert sw('iowa', 5000, 'monthly', 'single', allowance_amount=40)['withholding'] == 145.50   # Ex. 4
    assert sw('iowa', 5000, 'monthly', 'married', allowance_amount=80)['withholding'] == 101.00  # Ex. 5
    assert sw('iowa', 5000, 'monthly', 'hoh', allowance_amount=160)['withholding'] == 114.92     # Ex. 6


def test_working_spouse_and_old_form():
    # Married with a working spouse uses column A ($1,083.33 monthly).
    assert sw('iowa', 5000, 'monthly', 'married', both_working=True, allowance_amount=40)['withholding'] == 145.50
    # Older IA W-4: 1 allowance = $40.
    assert sw('iowa', 5000, 'monthly', 'single', 1)['withholding'] == 145.50
    assert sw('iowa', 100, 'weekly', 'single', allowance_amount=1000)['withholding'] == 0.0


def test_iowa_page_live():
    c = app.app.test_client()
    html = c.get('/paycheck-calculator/iowa').get_data(as_text=True)
    assert 'Iowa income tax withheld per check' in html and '$59.26' in html
    assert '/paycheck-calculator/iowa<' in c.get('/sitemap.xml').get_data(as_text=True)
