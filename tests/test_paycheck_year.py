"""R6: paycheck pages switch to 2027 on Jan. 1, 2027 (final Pub. 15-T 2027)."""
import datetime
import re
import app as appmod
import taxcalc
from app import app, PAYCHECK_EXAMPLES, paycheck_for, paycheck_default_year

client = app.test_client()


def _net(html):
    return re.search(r'id="net">\$([\d,.]+)<', html).group(1)


def test_default_year_by_date():
    assert taxcalc.RULES_2027['withholding_pub15t']['status'] == 'final'
    assert paycheck_default_year(datetime.date(2026, 12, 31)) == 2026
    assert paycheck_default_year(datetime.date(2027, 1, 1)) == 2027


def test_texas_both_years():
    inp = PAYCHECK_EXAMPLES['texas']
    p26, p27 = paycheck_for('texas', inp, 2026), paycheck_for('texas', inp, 2027)
    assert p26['year'] == 2026 and p27['year'] == 2027
    # 2027 federal tables are wider (higher std deduction), so less withheld
    assert p27['federal_withholding'] < p26['federal_withholding']
    h26 = client.get('/paycheck-calculator/texas?year=2026').get_data(as_text=True)
    h27 = client.get('/paycheck-calculator/texas?year=2027').get_data(as_text=True)
    assert 'Texas Paycheck Calculator (2026)' in h26 and 'Publication 15-T (2026)' in h26
    assert 'Texas Paycheck Calculator (2027)' in h27 and 'Publication 15-T (2027)' in h27
    assert _net(h26) == f"{p26['net']:,.2f}" and _net(h27) == f"{p27['net']:,.2f}"
    assert '?year=2026' in h27 and 'state-year-note' not in h27


def test_income_tax_state_both_years_and_fallback():
    # California has 2027 EDD Method B + 2027 SDI stored: no fallback note.
    h = client.get('/paycheck-calculator/california?year=2027').get_data(as_text=True)
    p = paycheck_for('california', PAYCHECK_EXAMPLES['california'], 2027)
    assert p['state_wh_year'] == 2027 and "EDD's 2027 withholding" in h
    assert 'state-year-note' not in h and 'payroll-year-note' not in h
    assert any(l['rate'] == 0.014 for l in p['state_lines'])  # 2027 SDI 1.4%
    p26 = paycheck_for('california', PAYCHECK_EXAMPLES['california'], 2026)
    assert p26['state_wh_year'] == 2026 and any(l['rate'] == 0.013 for l in p26['state_lines'])
    # Illinois: no 2027 method stored -> 2026 method with a visible line.
    h = client.get('/paycheck-calculator/illinois?year=2027').get_data(as_text=True)
    assert 'Illinois 2027 withholding tables not published yet; using 2026.' in h
    p = paycheck_for('illinois', PAYCHECK_EXAMPLES['illinois'], 2027)
    assert p['state_wh_year'] == 2026
    assert p['state_income_tax'] == paycheck_for('illinois', PAYCHECK_EXAMPLES['illinois'], 2026)['state_income_tax']


def test_frozen_date_2027_01_02_defaults_to_2027(monkeypatch):
    monkeypatch.setattr(appmod, '_today', lambda: datetime.date(2027, 1, 2))
    h = client.get('/paycheck-calculator/texas').get_data(as_text=True)
    assert 'Texas Paycheck Calculator (2027)' in h and '?year=2026' in h
    assert 'name="year"' not in h  # default year needs no hidden field
    h = client.get('/paycheck-calculator/texas?year=2026').get_data(as_text=True)
    assert 'Texas Paycheck Calculator (2026)' in h and 'name="year" value="2026"' in h
    monkeypatch.setattr(appmod, '_today', lambda: datetime.date(2026, 12, 12))
    assert 'Texas Paycheck Calculator (2026)' in client.get('/paycheck-calculator/texas').get_data(as_text=True)


def test_every_paycheck_page_renders_2027():
    for s in list(PAYCHECK_EXAMPLES) + ['new-york-city']:
        assert client.get(f'/paycheck-calculator/{s}?year=2027').status_code == 200, s


def test_2027_nj_and_ny_payroll_rates():
    # NJ DOL 2027 worker rates: UI+WF 0.425% to $46,400; TDI 0.24% and FLI 0.24% to $177,100.
    p = paycheck_for('new-jersey', dict(PAYCHECK_EXAMPLES['new-jersey'], pay_type='salary', salary=200000), 2027)
    lines = {l['key']: l for l in p['state_lines']}
    assert lines['nj_ui']['annual'] == round(46400 * 0.00425, 2) == 197.2
    assert lines['nj_tdi']['annual'] == lines['nj_fli']['annual'] == round(177100 * 0.0024, 2) == 425.04
    assert p['state_wh_year'] == 2026  # NJ withholding tables: no 2027 edition stored
    # NY PFL 2027: 0.452% to 52 x $1,922.25 = $99,957 -> $451.81 max (WCB release)
    p = paycheck_for('new-york', dict(PAYCHECK_EXAMPLES['new-york'], pay_type='salary', salary=150000), 2027)
    pfl = next(l for l in p['state_lines'] if l['key'] == 'ny_pfl')
    assert pfl['annual'] == 451.81 and pfl['rate'] == 0.00452
    h = client.get('/paycheck-calculator/new-jersey?year=2027').get_data(as_text=True)
    assert 'payroll-year-note' not in h and 'New Jersey 2027 withholding tables not published yet' in h
    h = client.get('/paycheck-calculator/new-york?year=2027').get_data(as_text=True)
    assert 'caps the year at $451.81' in h
    assert 'caps the year at $411.91' in client.get('/paycheck-calculator/new-york?year=2026').get_data(as_text=True)


def test_2027_washington_pfml():
    # ESD: 1.2% premium, employees pay 70.7% -> 0.8484% of wages; cap = 2027 SS wage base.
    p = paycheck_for('washington', dict(PAYCHECK_EXAMPLES['washington'], pay_type='salary', salary=52000,
                                        frequency='biweekly'), 2027)
    pf = next(l for l in p['state_lines'] if l['key'] == 'wa_pfml')
    assert pf['rate'] == 0.012 and pf['annual'] == round(52000 * 0.012 * 0.707, 2)
    assert pf['wage_cap'] == 192300


def test_hub_follows_default_year(monkeypatch):
    h = client.get('/paycheck-calculator').get_data(as_text=True)
    assert 'Hourly Paycheck Calculator by State (2026)' in h
    monkeypatch.setattr(appmod, '_today', lambda: datetime.date(2027, 1, 2))
    h = client.get('/paycheck-calculator').get_data(as_text=True)
    assert 'Hourly Paycheck Calculator by State (2027)' in h and 'IRS 2027 withholding tables' in h
    h = client.get('/paycheck-calculator?year=2026&state=texas&rate=20&hours=40&frequency=biweekly&filing=single').get_data(as_text=True)
    assert '(2026)' in h and 'name="year" value="2026"' in h and 'year=2026' in h


def test_2027_ny_method_ii_matches_nys50_1_27_examples():
    # NYS-50-T-NYS (1/27) Method II worked examples, as printed (tax.ny.gov HTML edition).
    from taxcalc import state_withholding
    cases = [('single', 'weekly', 400, 3, 200.05, 7.80), ('single', 'semimonthly', 5000, 1, 350.00, 253.91),
             ('single', 'monthly', 50000, 3, 866.60, 3576.63), ('married', 'weekly', 400, 4, 229.90, 6.52),
             ('married', 'semimonthly', 5000, 3, 456.20, 243.60), ('married', 'monthly', 50000, 3, 912.40, 3622.01)]
    for filing, freq, wages, ex, table_a, want in cases:
        r = state_withholding('new-york', wages, freq, filing, ex, year=2027)
        assert (r['table_a'], r['withholding']) == (table_a, want), (filing, freq)
        assert state_withholding('new-york', wages, freq, filing, ex, year=2026)['withholding'] >= want  # 2027 rate cuts (top 7.35% row unchanged)
    p = paycheck_for('new-york', PAYCHECK_EXAMPLES['new-york'], 2027)
    assert p['state_wh_year'] == 2027
    h = client.get('/paycheck-calculator/new-york?year=2027').get_data(as_text=True)
    assert 'NYS-50-T-NYS (1/27)' in h and 'state-year-note' not in h
    # NYC: NYS-50-T-NYC (1/27) read 2026-12-12 -> city page uses 2027 state + city tables
    p = paycheck_for('new-york', dict(PAYCHECK_EXAMPLES['new-york'], county='nyc'), 2027)
    assert p['state_wh_year'] == 2027
    h = client.get('/paycheck-calculator/new-york-city?year=2027').get_data(as_text=True)
    assert 'not published yet' not in h and 'NYS-50-T-NYC (1/27)' in h


def test_nyc_2027_method_ii_matches_nys50_t_nyc_examples():
    import json
    from taxcalc import nyc_withholding, state_withholding
    rule = json.load(open('data/rules_2027.json'))['state_withholding']['new-york']['nyc']
    assert rule['source'].startswith('https://www.tax.ny.gov/') and rule['verified'] == '2026-12-12'
    assert len(rule['examples']) == 6
    for e in rule['examples']:  # printed Method 2 examples, NYS-50-T-NYC (1/27)
        r = nyc_withholding(e['wages'], e['period'], e['status'], e['exemptions'], rule)
        assert (r['table_a'], r['net'], r['withholding']) == (e['table_a'], e['net'], e['withholding']), e
    # state + city on the same check, 2027 rules
    r = state_withholding('new-york', 5000, 'semimonthly', 'single', 1, county='nyc', year=2027)
    assert r['city_tax'] == 188.80 and r['withholding'] == round(r['state_tax'] + 188.80, 2)


def test_2027_connecticut_tpg211_unchanged_from_2026():
    """TPG-211 (Rev. 12/26), effective Jan. 1, 2027: 'The 2027 withholding
    calculation rules and 2027 withholding tables are unchanged from 2026.'"""
    import json
    from taxcalc import state_withholding
    r26 = json.load(open('data/rules_2026.json'))['state_withholding']['connecticut']
    r27 = json.load(open('data/rules_2027.json'))['state_withholding']['connecticut']
    for k in ('codes', 'table_a_exemption', 'table_b_initial_tax', 'table_c_phaseout_addback',
              'table_d_recapture', 'table_e_credit'):
        assert r27[k] == r26[k], k
    assert 'tpg-211_1226' in r27['source']
    assert any('unchanged from 2026' in q['text'] for q in r27['quotes'])
    for wages, freq, filing in [(1500, 'biweekly', 'single'), (4000, 'monthly', 'married'), (900, 'weekly', 'hoh')]:
        assert state_withholding('connecticut', wages, freq, filing, year=2027) == \
            state_withholding('connecticut', wages, freq, filing, year=2026)
    h = client.get('/paycheck-calculator/connecticut?year=2027').get_data(as_text=True)
    assert 'id="state-year-note"' not in h
    assert 'use the 2027 withholding calculation rules (TPG-211)' in h
    assert 'tpg-211_1226.pdf' in h
