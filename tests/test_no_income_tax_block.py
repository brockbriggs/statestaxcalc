"""R28: no-income-tax state pages answer 'Does <State> have a state income tax?'."""
import re
import app

NO_TAX = ['alaska', 'florida', 'nevada', 'new-hampshire', 'south-dakota', 'tennessee', 'texas', 'washington', 'wyoming']


def block(slug):
    t = app.app.test_client().get('/tax-calculator/' + slug).get_data(as_text=True)
    m = re.search(r'id="no-income-tax">(.*?)</section>', t, re.S)
    return m.group(1) if m else None


def test_all_nine_render_with_source():
    for slug in NO_TAX:
        b = block(slug)
        assert b and 'have a state income tax in 2026?' in b, slug
        st = next(s for s in app.STATES if s['slug'] == slug)
        assert st['sources'][0]['url'] in b, slug


def test_texas():
    b = block('texas')
    assert 'The legislature may not impose a tax on the net incomes of individuals' in b
    assert '/paycheck-calculator/texas' in b
    assert '6.2% of wages up to $184,500' in b


def test_new_hampshire_matches_source():
    b = block('new-hampshire')
    assert 'does not have an income tax on an individual&#39;s reported W-2 wages' in b
    assert 'Interest and Dividends Tax repealed for periods after December 31, 2024' in b


def test_washington_payroll_lines_and_income_tax_state_has_none():
    assert 'WA Cares Fund' in block('washington')
    assert block('california') is None


def test_oklahoma_rate_table_matches_states_json():
    # R29: table rendered from data, title change.
    t = app.app.test_client().get('/tax-calculator/oklahoma').get_data(as_text=True)
    assert '<title>Oklahoma Income Tax Calculator 2026 (Rates + Take-Home)</title>' in t
    m = re.search(r'id="state-rate-table">(.*?)</table>', t, re.S)
    st = next(s for s in app.STATES if s['slug'] == 'oklahoma')
    rows = re.findall(r'<tr><td>[^<]*</td><td>([^<]*)</td><td class="text-end">([^<]*)</td></tr>', m.group(1))
    expect = []
    for f in ['single', 'married', 'hoh']:
        for lo, hi, rate in st['brackets'][f]:
            label = f'Over ${lo:,.0f}' if hi >= 999999999 else f'${lo:,.0f} – ${hi:,.0f}'
            expect.append((label, ('%.3f' % (rate * 100)).rstrip('0').rstrip('.') + '%'))
    assert rows == expect
    assert 'Standard deduction used in the math: $6,350 single' in t
    assert st['source'] in t


def test_illinois_details_and_salary_row():
    # R30: exemption + limit from states.json, retirement quote, engine salary table.
    t = app.app.test_client().get('/tax-calculator/illinois').get_data(as_text=True)
    assert 'The personal exemption amount for tax year 2026 will increase to $2,925.' in t
    assert 'over $250,000 ($500,000 married filing jointly)' in t
    assert 'Illinois does not tax the amount of any federally taxed portion' in t
    # $60,000 single by hand: IL (60,000 - 2,925) x 4.95% = 2,825.21; federal
    # 60,000 - 16,100 = 43,900 -> 1,240 + 12% x 31,500 = 5,020; FICA 4,590.
    row = '<tr><td>$60,000</td><td class="text-end">$5,020</td><td class="text-end">$4,590</td><td class="text-end">$2,825</td><td class="text-end">$47,565</td></tr>'
    assert row in t
