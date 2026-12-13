"""R49: bonus tax calculator (taxcalc.bonus_tax). Hand-checked, 2026 rules."""
from taxcalc import bonus_tax, RULES
from app import app

client = app.test_client()


def test_flat_22_and_real_tax():
    # $5,000 bonus, $60,000 salary, single: 22% = 1,100; SS 6.2% = 310;
    # Medicare 1.45% = 72.50; keep 3,517.50. Real tax: taxable 43,900 -> 48,900,
    # all in the 12% bracket (to 50,400) = 600; withheld 500 too much.
    b = bonus_tax(5000, 60000, 'single')
    assert (b['federal_withheld'], b['social_security'], b['medicare'], b['net']) == (1100, 310, 72.5, 3517.5)
    assert b['actual_tax'] == 600 and b['difference'] == 500


def test_37_percent_over_1_million_and_wage_base():
    # $1.5M bonus, no salary: 22% x 1,000,000 + 37% x 500,000 = 405,000.
    # SS stops at the 184,500 wage base: 11,439. Addl Medicare 0.9% x 1,300,000 = 11,700.
    assert RULES['fica']['social_security_wage_base'] == 184500
    b = bonus_tax(1500000, 0, 'single')
    assert b['at_37'] == 500000 and b['federal_withheld'] == 405000
    assert b['social_security'] == 11439 and b['addl_medicare'] == 11700
    # Prior bonuses count toward the $1M: 900k already paid, 200k now -> 100k at 37%.
    b = bonus_tax(200000, 0, 'single', prior_supplemental=900000)
    assert b['at_22'] == 100000 and b['at_37'] == 100000 and b['federal_withheld'] == 22000 + 37000


def test_page():
    html = client.get('/bonus-tax-calculator').get_data(as_text=True)
    assert 'id="bonus_net">$3,518<' in html and 'Withhold a flat 22%' in html
    assert '<link rel="canonical" href="https://www.statestaxcalc.com/bonus-tax-calculator">' in html
    assert '/bonus-tax-calculator' in client.get('/sitemap.xml').get_data(as_text=True)


def test_bonus_2027_default_and_severance(monkeypatch):
    """R78: from Jan. 1, 2027 the page defaults to 2027 (wage base $192,300,
    2027 brackets); 22%/37% from Pub. 15-T (2027); severance section quoted."""
    import datetime, json
    import app as appmod
    import taxcalc
    r27 = json.load(open('data/rules_2027.json'))['supplemental_wages']
    assert r27['flat_rate'] == 0.22 and r27['mandatory_rate'] == 0.37
    assert 'p15t--2027' in r27['source']
    c = appmod.app.test_client()
    monkeypatch.setattr(appmod, '_today', lambda: datetime.date(2026, 12, 31))
    assert appmod.bonus_default_year() == 2026
    html = c.get('/bonus-tax-calculator').get_data(as_text=True)
    assert 'Bonus Tax Calculator (2026)' in html and 'id="severance"' in html
    assert 'severance pay' in html
    monkeypatch.setattr(appmod, '_today', lambda: datetime.date(2027, 1, 2))
    assert appmod.bonus_default_year() == 2027
    html = c.get('/bonus-tax-calculator').get_data(as_text=True)
    assert 'Bonus Tax Calculator (2027)' in html and 'p15t--2027' in html
    # wage base: $190,000 salary + $5,000 bonus -> SS on $2,300 in 2027 (base $192,300)
    b = taxcalc.bonus_tax(5000, 190000, 'single', year=2027)
    assert b['ss_wages'] == 2300 and b['wage_base'] == 192300
    b26 = taxcalc.bonus_tax(5000, 190000, 'single', year=2026)
    assert b26['ss_wages'] == 0
    html = c.get('/bonus-tax-calculator?year=2026').get_data(as_text=True)
    assert 'Bonus Tax Calculator (2026)' in html and 'name="year" value="2026"' in html
