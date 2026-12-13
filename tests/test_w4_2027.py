"""R59: W-4 calculator year switch (2027 from Jan. 1, 2027). Hand-checked."""
from datetime import date

import app as appmod
from taxcalc import w4_plan, child_tax_credit, RULES_2027


def test_2027_single_2000_biweekly_hand_check():
    # Pub. 15-T 2027 Worksheet 1A: 2,000 x 26 = 52,000; minus 8,600 (1g single)
    # = 43,400; standard single row from 20,800: 1,280 + 12% x 22,600 = 3,992;
    # / 26 = 153.54 a check.
    # Tax (Rev. Proc. 2026-35): 52,000 - 16,600 = 35,400 taxable;
    # 10% x 12,800 + 12% x 22,600 = 3,992.
    p = w4_plan('biweekly', 'single', 2000, year=2027)
    assert p['year'] == 2027
    assert p['per_check'] == 153.54
    assert p['income_tax'] == 3992.0
    assert p['withheld'] == 3992.04
    assert p['calc']['standard_deduction'] == 16600


def test_2026_unchanged():
    p = w4_plan('biweekly', 'single', 2000, other_income=10000)
    assert p['year'] == 2026 and p['new4c'] == 47 and p['refund_new'] == 21.9


def test_2027_child_tax_credit_amounts():
    assert RULES_2027['child_tax_credit']['per_child'] == 2300
    c = child_tax_credit('married', 100000, 2, tax_before_credits=10000, year=2027)
    assert c['full'] == 4600
    # refundable part capped at $1,800 per child in 2027
    c = child_tax_credit('single', 30000, 1, earned_income=30000, tax_before_credits=0, year=2027)
    assert c['refundable'] == 1800


def test_default_year_switches_on_2027_01_02(monkeypatch):
    client = appmod.app.test_client()
    monkeypatch.setattr(appmod, '_today', lambda: date(2027, 1, 2))
    html = client.get('/w4-calculator').get_data(as_text=True)
    assert 'W-4 Calculator (2027)' in html and '?year=2026' in html
    monkeypatch.setattr(appmod, '_today', lambda: date(2026, 12, 13))
    html = client.get('/w4-calculator').get_data(as_text=True)
    assert 'W-4 Calculator (2026)' in html and '?year=2027' in html
    html = client.get('/w4-calculator?year=2027&pay=2000&frequency=biweekly&filing=single').get_data(as_text=True)
    assert 'W-4 Calculator (2027)' in html and '$3,992' in html and 'name="year" value="2027"' in html
