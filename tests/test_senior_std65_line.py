"""Design 2026-12-22 c: the 65+ standard deduction line under the senior result card shows
values equal to the senior_std_table cells (which come from data/rules_2026.json)."""
import html
import json
import re
from pathlib import Path

import app as appmod

RULES = json.loads((Path(__file__).resolve().parent.parent / 'data' / 'rules_2026.json').read_text())


def usd(x):
    return '${:,.0f}'.format(x)


def _page():
    return appmod.app.test_client().get('/senior-tax-deduction-calculator').get_data(as_text=True)


def test_std65_line_values_equal_table_cells():
    h = _page()
    m = re.search(r'<p class="std65-line" id="std65-line">(.*?)</p>', h, re.S)
    assert m, 'std65 line missing'
    raw = m.group(1)
    text = html.unescape(re.sub(r'<[^>]+>', '', raw))
    yr = next(y for y in appmod.senior_std_table()['years'] if y['year'] == RULES['tax_year'])
    single = next(r for r in yr['rows'] if r['label'] == 'Single, 65 or older')
    both = next(r for r in yr['rows'] if r['label'] == 'Married filing jointly, both 65+')
    assert text.startswith(f"{RULES['tax_year']} standard + senior deduction at 65+: ")
    assert f"{usd(single['total'])} single" in text
    assert f"{usd(both['total'])} married, both 65+" in text
    # only these two dollar figures appear in the line
    assert re.findall(r'\$\d{1,3}(?:,\d{3})*', text) == [usd(single['total']), usd(both['total'])]
    assert 'href="#senior-std-answer"' in raw

    # the same values are the cells in the answer table on the page
    table = re.search(r'<section class="ot-card mt-5 mb-3" id="senior-std-answer">.*?</section>', h, re.S).group(0)
    for row in (single, both):
        tr = re.search(r'<tr><td>' + re.escape(row['label']) + r'</td>(.*?)</tr>', table, re.S).group(1)
        first_cell = re.search(r'<strong>(.*?)</strong>', tr).group(1)
        assert first_cell == usd(row['total'])

    # totals agree with the raw rules
    sd, add, sr = RULES['standard_deduction'], RULES['additional_standard_deduction_65'], RULES['senior_deduction']
    assert single['total'] == sd['single'] + add['per_person']['single'] + sr['amount_per_person']
    assert both['total'] == sd['married'] + 2 * add['per_person']['married'] + 2 * sr['amount_per_person']


def test_std65_line_sits_between_result_card_and_next_steps():
    h = _page()
    i_res = h.index('id="results"')
    i_line = h.index('id="std65-line"')
    i_form = h.index('id="calcForm"')
    assert i_form < i_res < i_line
    assert h.index('What to do with this number') > i_line
