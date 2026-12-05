"""State tax on state taxable income (backlog T8). Hand-checked values.
Rates/deductions/exemptions come from data/states.json, which cites the
state's own revenue department or statute for each number."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taxcalc import calculate, state_income_tax  # noqa: E402
from app import app, state_is_verified  # noqa: E402

with open('data/states.json') as f:
    STATES = {s['slug']: s for s in json.load(f)['states']}

client = app.test_client()


def test_every_verified_state_cites_sources():
    for slug, s in STATES.items():
        if state_is_verified(s):
            assert s['source'].startswith('https://'), slug
            assert s.get('tax_year') == 2026, slug
            assert s.get('sources'), slug
            for src in s['sources']:
                assert src['url'].startswith('https://') and src['quote'], slug


def test_illinois_exemption_and_cutoff():
    il = STATES['illinois']
    # 80,000 - 2,925 = 77,075 x 4.95% = 3,815.21
    assert calculate(80000, 'single', state=il)['state_tax'] == 3815.21
    # Joint: two exemptions. 150,000 - 5,850 = 144,150 x 4.95% = 7,135.425
    assert abs(state_income_tax(150000, 'married', il)['tax'] - 7135.425) < 1e-6
    # At the limit the exemption is still allowed; above it, none.
    assert abs(state_income_tax(250000, 'single', il)['tax'] - 247075 * 0.0495) < 1e-6
    assert abs(state_income_tax(250001, 'single', il)['tax'] - 250001 * 0.0495) < 1e-6
    assert state_income_tax(600000, 'married', il)['exemptions'] == 0


def test_north_carolina_standard_deduction():
    nc = STATES['north-carolina']
    # 150,000 - 25,500 = 124,500 x 3.99% = 4,967.55
    assert calculate(150000, 'married', state=nc)['state_tax'] == 4967.55
    # 60,000 - 19,125 = 40,875 x 3.99% = 1,630.9125
    assert abs(state_income_tax(60000, 'hoh', nc)['tax'] - 1630.9125) < 1e-6
    # Income below the deduction: no tax, never negative.
    assert state_income_tax(10000, 'single', nc)['tax'] == 0


def test_michigan_exemption():
    mi = STATES['michigan']
    # 50,000 - 5,900 = 44,100 x 4.25% = 1,874.25
    assert calculate(50000, 'single', state=mi)['state_tax'] == 1874.25
    # 150,000 - 11,800 = 138,200 x 4.25% = 5,873.50
    assert calculate(150000, 'married', state=mi)['state_tax'] == 5873.50


def test_pennsylvania_no_deduction():
    pa = STATES['pennsylvania']
    # 50,000 x 3.07% = 1,535
    assert calculate(50000, 'single', state=pa)['state_tax'] == 1535.00


def test_state_page_renders_sourced_state_math():
    html = client.get('/tax-calculator/north-carolina').get_data(as_text=True)
    # Page example: MFJ 150,000 -> NC 4,967.55; take-home 123,185 - 4,967.55
    assert '$4,968' in html and '$124,500' in html and '$25,500' in html
    assert '$118,217' in html
    assert 'ncleg.gov' in html and 'checked 2026-12-05' in html
    assert 'North Carolina tax not included' not in html


def test_calculate_returns_state_detail_for_verified_state():
    d = client.post('/calculate', json={'income': 80000, 'filing_status': 'single',
                                        'state_slug': 'illinois'}).get_json()
    assert d['state_verified'] is True
    assert d['state_tax'] == 3815.21
    assert d['state_detail']['exemptions'] == 2925
    assert abs(d['take_home'] - (80000 - d['federal_tax'] - d['fica_tax'] - 3815.21)) < 0.01


NO_TAX = ('alaska', 'florida', 'nevada', 'new-hampshire', 'south-dakota',
          'tennessee', 'texas', 'washington', 'wyoming')


def test_no_income_tax_states_verified_and_zero():
    for slug in NO_TAX:
        s = STATES[slug]
        assert state_is_verified(s) and s['has_income_tax'] is False, slug
        assert calculate(90000, 'single', state=s)['state_tax'] == 0


def test_no_income_tax_state_page_shows_zero_with_source():
    html = client.get('/tax-calculator/nevada').get_data(as_text=True)
    assert 'Nevada has no state income tax on wages' in html
    assert 'tax.nv.gov' in html
    assert 'Nevada tax not included' not in html
    # MFJ 150,000: take-home = 150,000 - 15,340 federal - 11,475 FICA
    assert '$123,185' in html


def test_calculate_no_income_tax_state():
    d = client.post('/calculate', json={'income': 60000, 'filing_status': 'single',
                                        'state_slug': 'texas'}).get_json()
    assert d['state_verified'] is True and d['state_tax'] == 0
    assert abs(d['take_home'] - (60000 - d['federal_tax'] - d['fica_tax'])) < 0.01
