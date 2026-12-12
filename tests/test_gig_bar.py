"""Design 2026-12-12: stacked bar under the gig hero numbers. Display only:
segments must add back to the pay the bar splits and match the page's own totals."""
import re
import pytest
from app import app


def _parts(html):
    res = html[html.index('id="results"'):]
    res = res[:res.index('next-steps')]
    assert 'class="bd-bar"' in res  # bar sits inside the result card (live.js swaps it)
    amts = re.findall(r'<span class="bd-amt">\$([\d,]+)</span>', res)
    return [int(a.replace(',', '')) for a in amts]


@pytest.mark.parametrize('url,base', [
    ('/doordash-tax-calculator', 30000),
    ('/1099-tax-calculator', 60000),
    ('/1099-tax-calculator/california', 60000),
    ('/self-employment-tax-calculator', 80000),
])
def test_gig_bar_adds_up(url, base):
    html = app.test_client().get(url).get_data(as_text=True)
    parts = _parts(html)
    assert abs(sum(parts) - base) <= len(parts)  # whole-dollar rounding only


def test_uber_bar_base_is_pay_minus_fees():
    html = app.test_client().get('/uber-tax-calculator').get_data(as_text=True)
    m = re.search(r'single, \$([\d,]+) gross fares and tips, \$([\d,]+) app fees', html)
    payout = int(m.group(1).replace(',', '')) - int(m.group(2).replace(',', ''))
    assert abs(sum(_parts(html)) - payout) <= 3


def test_doordash_bar_taxes_match_hero_total():
    html = app.test_client().get('/doordash-tax-calculator').get_data(as_text=True)
    total = int(re.search(r'id="dd_total">\$([\d,]+)<', html).group(1).replace(',', ''))
    keep, se, inc = _parts(html)
    assert abs(se + inc - total) <= 1
