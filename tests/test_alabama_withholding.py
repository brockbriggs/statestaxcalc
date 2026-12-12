"""R20: Alabama paycheck page (booklet rev. Jan 2026 formula)."""
import app
from taxcalc import state_withholding as sw


def test_booklet_example_m2_weekly_850():
    r = sw('alabama', 850, 'weekly', 'married', 2, federal_wh=1830 / 52)
    assert (r['gross_annual'], r['standard_deduction'], r['taxable'], r['annual_tax']) == (44200.0, 5000, 32370.0, 1538.5)
    assert r['withholding'] == 29.59


def test_standard_deduction_steps_and_dependents():
    sd = lambda gi, f: sw('alabama', gi / 12, 'monthly', f, 0)['standard_deduction']
    assert [sd(25999, 'single'), sd(26000, 'single'), sd(35499, 'single'), sd(35500, 'single')] == [3000, 2975, 2525, 2500]
    assert [sd(25000, 'married'), sd(35499, 'married'), sd(40000, 'married')] == [8500, 5175, 5000]
    assert [sd(25000, 'hoh'), sd(35500, 'hoh')] == [5200, 2500]
    assert sw('alabama', 6000, 'monthly', 'single', 1)['dependent_each'] == 500   # $72,000
    assert sw('alabama', 9000, 'monthly', 'single', 1)['dependent_each'] == 300   # $108,000


def test_page_subtracts_this_checks_federal_withholding():
    # Page example: $850 weekly, married, 2 dependents; federal $23.08 a week.
    # 44,200 - 5,000 - 1,200.16 - 3,000 - 2,000 = 32,999.84 -> 20 + 200 + 1,349.99 = 1,569.99 / 52 = 30.19
    html = app.app.test_client().get('/paycheck-calculator/alabama').get_data(as_text=True)
    assert '$32,999.84' in html and '$30.19' in html
    assert '/paycheck-calculator/alabama<' in app.app.test_client().get('/sitemap.xml').get_data(as_text=True)
