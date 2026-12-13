"""R60: employee-paid state payroll premiums in annual take-home on state tax pages.
Hand-checked from rules_2026.json state_payroll rates."""
import json
import app as appmod
import taxcalc
from taxcalc import calculate, state_payroll_annual, RULES

STATES = {s['slug']: s for s in appmod.STATES}


def test_rates_are_the_sourced_ones():
    assert RULES['state_payroll']['california'][0]['rate'] == 0.013


def test_california_150k_married_sdi():
    ca = STATES['california']
    base = calculate(150000, 'married', state=ca)
    r = calculate(150000, 'married', state=ca, state_payroll=True)
    # SDI 1.3% of all wages (no wage cap since 2024): 150,000 x 0.013 = 1,950
    assert r['state_payroll']['total'] == 1950.0
    assert r['take_home'] == round(base['take_home'] - 1950.0, 2)
    assert r['total_tax'] == round(base['total_tax'] + 1950.0, 2)


def test_new_jersey_60k():
    # UI/WF 0.425% x 44,800 = 190.40; TDI 0.19% x 60,000 = 114; FLI 0.23% x 60,000 = 138
    sp = state_payroll_annual(60000, 'new-jersey')
    assert [i['amount'] for i in sp['items']] == [190.4, 114.0, 138.0]
    assert sp['total'] == 442.4


def test_new_york_dbl_weekly_cap():
    # PFL 0.432% x 95,348.76 = 411.91; DBL 0.5% capped at $0.60 x 52 = 31.20
    sp = state_payroll_annual(100000, 'new-york')
    assert sp['total'] == round(411.91 + 31.2, 2)


def test_other_states_and_1099_unchanged():
    il = STATES['illinois']
    assert calculate(80000, 'single', state=il, state_payroll=True)['take_home'] == \
        calculate(80000, 'single', state=il)['take_home']
    ca = STATES['california']
    assert calculate(80000, 'single', is_1099=True, state=ca, state_payroll=True)['state_payroll']['total'] == 0


def test_state_pages_show_row():
    c = appmod.app.test_client()
    html = c.get('/tax-calculator/california').get_data(as_text=True)
    assert 'California payroll premiums (' in html and 'data-row="payroll"' in html
    assert 'State Disability Insurance (SDI), a payroll deduction rather than income tax' not in html
    assert 'data-row="payroll"' not in c.get('/tax-calculator/illinois').get_data(as_text=True)
    j = c.post('/calculate', json={'income': 150000, 'filing_status': 'married',
                                  'state_slug': 'california'}).get_json()
    assert j['state_payroll']['total'] == 1950.0
    assert any(r['key'] == 'payroll' for r in j['table']['rows'])
