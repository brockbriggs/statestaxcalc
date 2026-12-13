"""California overtime/tips pages (R34, R35): state tax still owed on the
amount the federal deduction covers. Hand-checked against the 2026 CA
single brackets in data/states.json (FTB) and the $158 exemption credit."""
import re
from app import app

client = app.test_client()


def _cell(html):
    m = re.search(r'data-state-on-amount>\$([\d,]+)<', html)
    return int(m.group(1).replace(',', ''))


def test_ca_overtime_example_hand_checked():
    h = client.get('/no-tax-on-overtime-calculator/california').get_data(as_text=True)
    # Example: $70,840 pay, $4,200 premium. CA taxable 64,940 vs 60,740
    # (minus $5,900 std deduction); both inside the 8% band 59,498-75,197.
    assert _cell(h) == round(4200 * 0.08)  # $336
    assert 'does not conform to the deduction for the overtime paid' in h
    assert 'ftb.ca.gov' in h
    assert '<link rel="canonical" href="https://www.statestaxcalc.com/no-tax-on-overtime-calculator/california">' in h
    assert 'action="/no-tax-on-overtime-calculator/california"' in h
    assert h.count('<h1') == 1 and 'California Overtime Tax Calculator' in h


def test_ca_tips_example_hand_checked():
    h = client.get('/no-tax-on-tips-calculator/california').get_data(as_text=True)
    # $38,000 pay incl. $16,000 tips. With: taxable 32,100 ->
    # 114.56 + 314.02 + 4,943*0.04 = 626.30 - 158 = 468.30.
    # Without: taxable 16,100 -> 114.56 + 4,644*0.02 = 207.44 - 158 = 49.44.
    assert _cell(h) == round(468.30 - 49.44)  # $419
    assert 'does not conform to the deduction for tips received' in h
    # SDI 1.3% of tips (EDD)
    assert '$208' in h


def test_ca_overtime_user_input():
    h = client.get('/no-tax-on-overtime-calculator/california?filing=single&wages=100000'
                   '&rate=0&hours=0&weeks=0&qualified=5000').get_data(as_text=True)
    # taxable 94,100 vs 89,100: both in the 9.3% band (75,197-384,109)
    assert _cell(h) == round(5000 * 0.093)


def test_only_listed_states_and_sitemap_tracker_links():
    assert client.get('/no-tax-on-overtime-calculator/texas').status_code == 404
    assert client.get('/no-tax-on-tips-calculator/new-york').status_code == 404
    sm = client.get('/sitemap.xml').get_data(as_text=True)
    assert '/no-tax-on-overtime-calculator/california<' in sm
    assert '/no-tax-on-tips-calculator/california<' in sm
    t = client.get('/states-that-tax-overtime-and-tips').get_data(as_text=True)
    assert 'href="/no-tax-on-overtime-calculator/california"' in t
    assert 'href="/no-tax-on-tips-calculator/california"' in t
    # national pages unchanged
    h = client.get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    assert 'id="state-tax"' not in h
    assert '<link rel="canonical" href="https://www.statestaxcalc.com/no-tax-on-overtime-calculator">' in h
