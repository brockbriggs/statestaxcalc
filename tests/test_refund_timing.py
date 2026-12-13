"""R77: 'When will I get it?' on /tax-refund-calculator."""
import app as appmod
from taxcalc import RULES

c = appmod.app.test_client()


def test_quotes_stored():
    keys = {q['key'] for q in RULES['refund_timing']['quotes']}
    assert {'21_days', 'path_statute', 'march_2026'} <= keys
    assert all(q['url'].startswith('https://') for q in RULES['refund_timing']['quotes'])


def test_example_with_eitc_shows_path_line():
    html = c.get('/tax-refund-calculator').get_data(as_text=True)
    assert 'When will I get it?' in html and 'id="path-line"' in html
    assert 'fewer than 21 days' in html and '6402(m)' in html


def test_no_credits_no_path_line():
    html = c.get('/tax-refund-calculator?filing=single&wages=90000&withheld=12000&children=0').get_data(as_text=True)
    assert 'id="path-line"' not in html and 'When will I get it?' in html
