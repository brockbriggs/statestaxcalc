"""New York City resident tax (IT-2105-I 2026, page 10). Hand-checked."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
import app  # noqa: E402
import taxcalc  # noqa: E402

NY = next(s for s in app.STATES if s['slug'] == 'new-york')
RULE = NY['nyc_tax']


def test_schedule_bases_match_rates():
    # Printed bases are the stacked tax rounded to the dollar:
    # single 12,000 x 3.078% = 369.36 -> 369; + 13,000 x 3.762% = 858.06 -> 858;
    # + 25,000 x 3.819% = 1,812.81 -> 1,813 (from printed 858).
    for f, rows in RULE['schedule'].items():
        for (o1, b1, r1), (o2, b2, _) in zip(rows, rows[1:]):
            assert abs(b1 + r1 * (o2 - o1) - b2) < 1.0, (f, o2)


def test_bracket_edge_single():
    # At $12,000: 3.078% x 12,000 = 369.36. Just over: 369 + 3.762% x 1,000 = 406.62
    assert taxcalc.nyc_tax(12000, 600000, 'single', RULE)['tax_before_credits'] == pytest.approx(369.36)
    assert taxcalc.nyc_tax(13000, 600000, 'single', RULE)['tax_before_credits'] == pytest.approx(406.62)


def test_150k_married_example():
    # NY taxable 150,000 - 16,050 = 133,950. NYC: 3,264 + 3.876% x 43,950 = 4,967.50
    # Rate reduction: 37 + 0.228% x 112,350 = 293.16; fixed $125 (income <= 250k)
    # NYC tax = 4,967.50 - 293.16 - 125 = 4,549.34
    r = taxcalc.calculate(150000, 'married', state=dict(NY, nyc=True))
    n = r['state_detail']['nyc']
    assert n['taxable'] == 133950
    assert round(n['tax_before_credits'], 2) == 4967.50
    assert round(n['rate_reduction'], 2) == 293.16
    assert n['fixed_credit'] == 125
    assert round(n['tax'], 2) == 4549.34
    base = taxcalc.calculate(150000, 'married', state=NY)
    assert r['state_tax'] == pytest.approx(base['state_tax'] + 4549.34, abs=0.02)


def test_credit_limits():
    # Over $250,000: no fixed credit; over $500,000: no rate reduction.
    n = taxcalc.nyc_tax(300000, 300000, 'single', RULE)
    assert n['fixed_credit'] == 0 and n['rate_reduction'] > 0
    n = taxcalc.nyc_tax(600000, 600000, 'single', RULE)
    assert n['credits'] == 0
    # Small income: credits never push city tax below $0
    assert taxcalc.nyc_tax(1000, 10000, 'single', RULE)['tax'] == 0


def test_page_and_api():
    c = app.app.test_client()
    h = c.get('/tax-calculator/new-york').get_data(as_text=True)
    assert 'id="nyc"' in h and 'id="nyc-tax"' in h and 'NYC' in h.split('</title>')[0]
    assert '$4,549 NYC tax' in h
    on = c.post('/calculate', json={'income': 150000, 'filing_status': 'married',
                                    'state_slug': 'new-york', 'nyc': True}).get_json()
    off = c.post('/calculate', json={'income': 150000, 'filing_status': 'married',
                                     'state_slug': 'new-york'}).get_json()
    assert on['state_tax'] - off['state_tax'] == pytest.approx(4549.34, abs=0.02)
    assert off['state_detail']['nyc'] is None
