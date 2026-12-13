"""R81: RMD calculator (Uniform Lifetime Table, 401(a)(9)(C)(v) start age)."""
import json
import taxcalc
from app import app as flask_app


def test_table_and_start_age():
    R = json.load(open('data/rules_2026.json'))['rmd']
    t = R['uniform_table']
    assert t['72'] == 27.4 and t['73'] == 26.5 and t['75'] == 24.6 and t['100'] == 6.4
    assert len(t) == 29 and all(t[str(a)] > t[str(a + 1)] for a in range(72, 100))
    assert taxcalc.rmd_start_age(1959) == 73 and taxcalc.rmd_start_age(1960) == 75


def test_age_75_500k_hand_checked():
    # Born 1951 -> 75 in 2026; $500,000 / 24.6 = $20,325.20.
    r = taxcalc.rmd(500000, 1951)
    assert r['required'] and r['period'] == 24.6 and r['amount'] == 20325.2
    assert r['penalty_25'] == 5081.3 and r['penalty_10'] == 2032.52


def test_not_required_yet_and_first_year():
    r = taxcalc.rmd(500000, 1960)          # 66 in 2026, starts at 75
    assert not r['required'] and r['amount'] == 0 and r['start_age'] == 75
    r = taxcalc.rmd(265000, 1953)          # 73 in 2026: first year, 265,000 / 26.5
    assert r['first_year'] and r['amount'] == 10000


def test_tax_is_engine_difference():
    r = taxcalc.rmd(500000, 1951, 'single', 10000, 30000)
    base = taxcalc.calculate(0, filing='single', other_income=10000, ss_benefits=30000, seniors=1)
    w = taxcalc.calculate(0, filing='single', other_income=10000 + 20325.2, ss_benefits=30000, seniors=1)
    assert abs(r['extra_tax'] - (w['federal_income_tax'] - base['federal_income_tax'])) < 0.01


def test_page():
    c = flask_app.test_client()
    html = c.get('/rmd-calculator').get_data(as_text=True)
    assert '$20,325' in html and 'Uniform Lifetime Table' in html and '24.6' in html
    assert 'ecfr.gov' in html and 'data-live-steps' in html
    html = c.get('/rmd-calculator?balance=500000&birth=1962&filing=single&ss=0&other=0').get_data(as_text=True)
    assert 'No RMD for 2026' in html and 'the year 2037' in html
    assert '/rmd-calculator' in c.get('/sitemap.xml').get_data(as_text=True)
