"""C4: /tax-refund-calculator targets "tax refund calculator 2027" (the return
filed in 2027 for 2026 income). Title, H1, subtitle and a meta description that
quotes the engine's worked example; /w4-calculator links to it in the text."""
import html
import re
from app import app, REFUND_EXAMPLE
import taxcalc

client = app.test_client()


def _example_refund():
    e = REFUND_EXAMPLE
    return taxcalc.refund_estimate(e['filing'], e['wages'], e['withheld'], e['children'], e['others'],
                                   e['overtime'], e['tips'], e['seniors'], e['other'])['refund']


def test_refund_title_h1_meta():
    h = client.get('/tax-refund-calculator').get_data(as_text=True)
    title = html.unescape(re.search(r'<title>(.*?)</title>', h, re.S).group(1))
    assert title == 'Tax Refund Calculator 2027 (2026 Tax Year): Estimate Your Refund'
    assert '<h1 class="fw-bold text-white">Tax Refund Calculator 2027</h1>' in h
    assert 'For 2026 income — the return you file in early 2027.' in h
    meta = html.unescape(re.search(r'<meta name="description" content="(.*?)"', h, re.S).group(1))
    refund = _example_refund()
    assert round(refund) == 9791
    assert meta == ('Tax refund calculator 2027 for your 2026 income. Example: head of household, '
                    '2 children, $35,000 wages gets a $9,791 federal refund. Math shown.')
    assert len(meta) <= 165


def test_refund_meta_stays_on_example_for_custom_inputs():
    h = client.get('/tax-refund-calculator?filing=single&wages=52000&withheld=3000').get_data(as_text=True)
    meta = html.unescape(re.search(r'<meta name="description" content="(.*?)"', h, re.S).group(1))
    assert '$9,791 federal refund' in meta


def test_w4_links_refund_calculator_in_text():
    h = client.get('/w4-calculator').get_data(as_text=True)
    assert 'the <a href="/tax-refund-calculator">tax refund calculator</a> estimates' in h
