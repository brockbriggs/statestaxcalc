"""R64: federal scholarship tax credit (26 U.S.C. 25F). Hand-checked."""
import app as appmod
from taxcalc import scholarship_credit


def test_married_both_give_1700():
    # 2027 tax: 90,000 - 33,200 = 56,800; 10% x 25,600 + 12% x 31,200 = 6,304
    r = scholarship_credit('married', 90000, 1700, 1700)
    assert r['tax'] == 6304.0 and r['credit'] == 3400.0 and r['used'] == 3400.0
    # same gifts as a deduction (2026 non-itemizer $2,000 x 12%) = 240
    assert r['deduction_saved'] == 240.0


def test_cap_state_offset_and_carryforward():
    # single gives 5,000: only 1,700 counts; state credit 500 -> 1,200
    # 2027 tax on 25,000: 25,000 - 16,600 = 8,400 x 10% = 840 -> used 840, 360 carried
    r = scholarship_credit('single', 25000, 5000, 0, 500)
    assert r['counted'] == 1700.0 and r['credit'] == 1200.0
    assert r['tax'] == 840.0 and r['used'] == 840.0 and r['carryforward'] == 360.0


def test_page():
    c = appmod.app.test_client()
    html = c.get('/scholarship-tax-credit-calculator').get_data(as_text=True)
    assert '$3,400' in html and '$240' in html and 'Texas' in html and '25F(e)' in html
    assert '/scholarship-tax-credit-calculator' in c.get('/sitemap.xml').get_data(as_text=True)
