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
