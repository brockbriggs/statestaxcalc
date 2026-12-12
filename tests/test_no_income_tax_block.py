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
