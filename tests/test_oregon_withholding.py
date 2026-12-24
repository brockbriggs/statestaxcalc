"""R16: Oregon paycheck page (Oregon Withholding Tax Formulas 150-206-436,
Rev. 12-31-25) and the statewide transit tax line."""
import app
import taxcalc
from taxcalc import state_withholding as sw

client = app.app.test_client()


def test_publication_example_1_reproduces_1789():
    # 150-206-436 p. 5, Example 1, steps 1-10: single, $25,000 wages, $1,000
    # federal withholding, 0 allowances -> BASE $21,090; $9,690 over $11,400;
    # $941 + $848 = $1,789 a year.
    r = sw('oregon', 25000 / 12, 'monthly', 'single', 0, federal_wh=1000 / 12)
    assert r['annual_wages'] == 25000.0 and r['federal_subtracted'] == 1000.0
    assert r['standard_deduction'] == 2910 and r['base'] == 21090.0
    assert r['excess'] == 9690.0 and round(r['excess_tax']) == 848
    assert r['row_plus'] == 941 and r['credit'] == 0.0
    assert round(r['annual_tax']) == 1789


def test_publication_example_2_per_period():
    # Example 2: $1,789 / 12 = $149, / 24 = $75, / 26 = $69, / 52 = $34.
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    got = {f: round(sw('oregon', 25000 / periods[f], f, 'single', 0,
                       federal_wh=1000 / periods[f])['withholding'])
           for f in ('monthly', 'semimonthly', 'biweekly', 'weekly')}
    assert got == {'monthly': 149, 'semimonthly': 75, 'biweekly': 69, 'weekly': 34}


def test_federal_subtraction_cap_phase_out_and_allowances():
    m = lambda wages, filing='single', allow=0, fed=20000: sw(
        'oregon', wages / 12, 'monthly', filing, allow, federal_wh=fed / 12)
    assert m(40000)['federal_subtracted'] == 8750
    assert m(132000)['federal_cap'] == 5250          # p. 7 [S] phase-out
    assert m(150000)['federal_subtracted'] == 0
    assert m(260000, 'married', fed=40000)['federal_cap'] == 5250
    assert m(100001, allow=2)['allowances_used'] == 0  # single over $100,000
    assert m(150000, 'married', 2)['allowances_used'] == 2
    r = m(30000, allow=3, fed=1000)                    # single, 3+ allowances
    assert r['column'] == 'married' and r['standard_deduction'] == 5820
    assert m(30000, 'hoh', 1, 1000)['standard_deduction'] == 2910
    # >= $50,000 single: 678 + 8.75% over 11,400; 9.9% over BASE 125,000
    r = m(60000, allow=1, fed=5000)
    assert (r['base'], r['row_plus'], r['tax']) == (52090.0, 678, round(678 + 40690 * 0.0875, 2))
    assert r['annual_tax'] == round(678 + 40690 * 0.0875 - 263, 2)
    assert m(1000, allow=5, fed=0)['withholding'] == 0.0


def test_transit_tax_line():
    item = taxcalc.RULES['state_payroll']['oregon'][0]
    assert item['rate'] == 0.001 and item['wage_cap'] is None and 'oregon.gov/dor' in item['source']
    p = taxcalc.paycheck('biweekly', 'single', salary=52000, state_items=[item],
                         state_wh={'slug': 'oregon', 'allowances': 1})
    line = p['state_lines'][0]
    assert line['key'] == 'or_stt' and line['amount'] == 2.0 and line['annual'] == 52.0
    assert p['state_withholding']['method'] == 'or_formula'


def test_oregon_paycheck_page_renders_and_is_listed():
    resp = client.get('/paycheck-calculator/oregon')
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert 'withholding-tax-formulas_206-436_2026.pdf' in html and 'Statewide-transit-tax' in html
    assert 'Form OR-W-4' in html and 'name="allowances"' in html and 'name="extra_allowances"' not in html
    assert 'Oregon statewide transit tax' in html and 'Preschool for All' in html
    # Example: $60,000 biweekly single, 1 allowance; worksheet server-rendered.
    p = app.paycheck_for('oregon', app.PAYCHECK_EXAMPLES['oregon'])
    s = p['state_withholding']
    assert '${:,.2f}'.format(s['base']) in html and '${:,.2f}'.format(s['withholding']) in html
    assert '/paycheck-calculator/oregon' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/oregon<' in client.get('/sitemap.xml').get_data(as_text=True)
