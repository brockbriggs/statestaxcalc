"""C7: "<State> tax brackets 2026" H2 and the "Your top <State> bracket" line.

The bracket must be the data/states.json row (same rows the engine taxes with)
that the engine's own state taxable income falls in: low < taxable <= high.
Sources of the rows: CA = FTB 2026 tax rate schedules
(https://www.ftb.ca.gov/about-ftb/newsroom/tax-news/2026/10.html);
OK = OTC 2026 withholding packet Dev511
(https://oklahoma.gov/content/dam/ok/en/tax/documents/forms/software-developers/Dev511-Pkt-26.pdf).
"""
import json
import re

import pytest

from app import app

client = app.test_client()
_S = json.load(open('data/states.json'))
STATES = {s['slug']: s for s in (_S if isinstance(_S, list) else _S['states'])}


def _expected(slug, filing, taxable):
    for low, high, rate in STATES[slug]['brackets'][filing]:
        if low < taxable <= high:
            return rate
    raise AssertionError('no bracket row')


def _calc(slug, income, filing):
    return client.post('/calculate', json={'income': income, 'filing_status': filing,
                                           'state_slug': slug}).get_json()


@pytest.mark.parametrize('slug,income,filing,rate', [
    ('oklahoma', 12000, 'single', 0.025),
    ('oklahoma', 80000, 'married', 0.045),
    ('california', 60000, 'single', 0.06),
    ('california', 250000, 'married', 0.093),
])
def test_top_bracket_matches_states_json(slug, income, filing, rate):
    j = _calc(slug, income, filing)
    tb = j['top_bracket']
    assert tb is not None
    assert tb['rate'] == _expected(slug, filing, j['state_detail']['taxable']) == rate
    assert tb['pct'] == ('%g' % (rate * 100)) + '%'


@pytest.mark.parametrize('slug', ['illinois', 'texas'])
def test_flat_and_no_tax_states_have_no_bracket_line(slug):
    assert _calc(slug, 80000, 'single')['top_bracket'] is None
    h = client.get('/tax-calculator/' + slug).get_data(as_text=True)
    assert 'state_bracket_line' not in h and 'Your top ' not in h


@pytest.mark.parametrize('slug,name', [('oklahoma', 'Oklahoma'), ('california', 'California')])
def test_page_h2_and_example_bracket(slug, name):
    h = client.get('/tax-calculator/' + slug).get_data(as_text=True)
    sec = h.split('id="state-rates"', 1)[1].split('</section>', 1)[0]
    assert f'{name} tax brackets 2026 (income tax rates)</h2>' in sec
    # server-rendered example line = the bracket of the example's state taxable income
    taxable = float(re.search(r'id="sm_taxable">\$([\d,]+)<', h).group(1).replace(',', ''))
    m = re.search(r'id="state_bracket_line">Your top ' + name + r' bracket: <strong id="sb_rate">([\d.]+)%<', h)
    assert m, 'bracket line missing'
    # page example is married filing jointly ($150,000)
    assert float(m.group(1)) == pytest.approx(_expected(slug, 'married', taxable) * 100)


def test_illinois_h2_renamed_too():
    h = client.get('/tax-calculator/illinois').get_data(as_text=True)
    assert 'Illinois tax brackets 2026 (income tax rates)</h2>' in h
