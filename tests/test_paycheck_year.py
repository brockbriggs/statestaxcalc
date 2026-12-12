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
