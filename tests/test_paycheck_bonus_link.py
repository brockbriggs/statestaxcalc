"""B1: every state paycheck page links to /bonus-tax-calculator with the
supplemental-wage flat rate read from rules (IRS Pub. 15 sec. 7), not typed."""
import pytest

from app import app, pct_str
from taxcalc import RULES

client = app.test_client()


@pytest.mark.parametrize('slug', ['texas', 'california', 'new-york-city'])
def test_bonus_link_and_rate(slug):
    h = client.get(f'/paycheck-calculator/{slug}').get_data(as_text=True)
    rate = pct_str(RULES['supplemental_wages']['flat_rate'])
    assert 'id="pc-bonus"' in h
    assert f'a flat {rate} (supplemental wages)' in h
    assert 'href="/bonus-tax-calculator">Bonus tax calculator</a>' in h
    assert RULES['supplemental_wages']['source'].startswith('https://www.irs.gov/')
