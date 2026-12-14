"""R91 (2026-12-14): California 2026 dependent exemption credit, $491 each
(FTB Tax News Oct 2026, R&TC 17054(d)); nonrefundable, capped at tax."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import taxcalc  # noqa: E402
from app import app, STATES  # noqa: E402

CA = next(s for s in STATES if s['slug'] == 'california')


def test_dependent_credit_amount_sourced():
    d = CA['dependent_credit']
    assert d['per_dependent'] == 491 and '$491' in d['quote'] and 'ftb.ca.gov' in d['url']


def test_two_dependents_cut_tax_by_982():
    a = taxcalc.calculate(100000, 'married', state=CA)['state_tax']
    b = taxcalc.calculate(100000, 'married', state=dict(CA, dependents=2))['state_tax']
    assert round(a - b, 2) == 982.0


def test_credit_capped_at_tax():
    r = taxcalc.calculate(20000, 'hoh', state=dict(CA, dependents=5))
    assert r['state_tax'] == 0.0


def test_calculate_endpoint_and_page_input():
    c = app.test_client()
    base = {'income': 100000, 'filing_status': 'married', 'state_slug': 'california'}
    a = c.post('/calculate', json=base).get_json()['state_tax']
    b = c.post('/calculate', json=dict(base, dependents=2)).get_json()['state_tax']
    assert round(a - b, 2) == 982.0
    html = c.get('/tax-calculator/california').get_data(as_text=True)
    assert 'id="dependents"' in html and '$491' in html
    assert 'id="dependents"' not in c.get('/tax-calculator/illinois').get_data(as_text=True)


def test_renters_credit_check_line():
    """R92: renter's credit shown as a check from FTB 2026 limits, not subtracted."""
    rc = CA['renters_credit']
    assert rc['agi_limit'] == {'single': 55830, 'married': 111660, 'hoh': 111660}
    assert rc['amount'] == {'single': 60, 'married': 120, 'hoh': 120}
    assert '$55,830' in rc['quote'] and '$111,660' in rc['quote']
    html = app.test_client().get('/tax-calculator/california').get_data(as_text=True)
    line = html.split('id="renters_credit"', 1)[1].split('</p>', 1)[0]
    assert '$55,830 or less' in line and '$111,660 or less' in line and '$60 credit' in line and '$120' in line
    assert 'id="renters_credit"' not in app.test_client().get('/tax-calculator/oregon').get_data(as_text=True)
