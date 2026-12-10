"""Roth conversion calculator (2026): hand-checked against 408A(d)(3), the
26 U.S.C. 86 Social Security formula and the 151(d)(5) senior phase-out."""
import taxcalc
from app import app

client = app.test_client()


def test_example_couple_loses_senior_deduction():
    # Married, both 65+, SS 40,000, pension 50,000, convert 80,000.
    r = taxcalc.roth_conversion(80_000, 'married', 0, 50_000, 40_000, 2)
    b, w = r['base'], r['with']
    # Without: provisional 50,000 + 20,000 = 70,000; taxable SS 0.85 x 26,000 + 6,000 = 28,100.
    assert b['taxable_ss'] == 28_100 and b['agi'] == 78_100
    # 78,100 - 32,200 - 3,300 - 12,000 = 30,600; 2,480 + 12% x 5,800 = 3,176.
    assert b['taxable_income'] == 30_600 and b['federal_income_tax'] == 3_176
    # With: taxable SS capped at 85% = 34,000; AGI 164,000.
    assert w['taxable_ss'] == 34_000 and w['agi'] == 164_000
    # Senior: 6,000 - 6% x 14,000 = 5,160 each -> 10,320; lost 1,680.
    assert w['senior_deduction'] == 10_320 and r['lost_senior'] == 1_680
    # 164,000 - 32,200 - 3,300 - 10,320 = 118,180; 2,480 + 9,120 + 22% x 17,380 = 15,423.60.
    assert w['taxable_income'] == 118_180 and w['federal_income_tax'] == 15_423.6
    assert r['extra_tax'] == 12_247.6 and r['extra_taxable_ss'] == 5_900


def test_single_no_ss_is_plain_bracket_math():
    # Single, 60,000 pension, convert 20,000: taxable 43,900 -> 63,900 (16,100 std);
    # 6,500 at 12% up to 50,400 + 13,500 at 22% = 780 + 2,970 = 3,750.
    r = taxcalc.roth_conversion(20_000, 'single', 0, 60_000, 0, 0)
    assert r['extra_tax'] == 3_750 and r['lost_senior'] == 0
    assert taxcalc.roth_conversion(0, 'single', 0, 60_000)['extra_tax'] == 0


def test_roth_page():
    html = client.get('/roth-conversion-tax-calculator').get_data(as_text=True)
    assert 'id="roth_extra">$12,248' in html and 'costs you $1,680 of the senior deduction' in html
    assert 'section 72(t) shall not apply' in html and 'law.cornell.edu/uscode/text/26/408A' in html
    assert '/roth-conversion-tax-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)
    html = client.get('/roth-conversion-tax-calculator?filing=single&conversion=20000&other=60000&ss=0&wages=0&seniors=0').get_data(as_text=True)
    assert 'id="roth_extra">$3,750' in html and 'senior deduction.' not in html.split('roth_extra')[1][:600]
