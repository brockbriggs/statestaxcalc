"""R62: 2027 Saver's Match (26 U.S.C. 6433) + 2026 Saver's Credit (25B). Hand-checked."""
import app as appmod
from taxcalc import savers_match, savers_credit


def test_match_full_single():
    # $20,000 MAGI = the $20,500 limit or below: 50% of $2,000 = $1,000
    assert savers_match('single', 20000, 2000)['match'] == 1000.0


def test_match_phased_single():
    # 28,000 - 20,500 = 7,500; 7,500 / 15,000 x 50 = 25 points; 25% x 2,000 = 500
    m = savers_match('single', 28000, 2000)
    assert m['cut'] == 25 and m['pct'] == 25 and m['match'] == 500.0


def test_match_married_rounding_and_end():
    # 45,000 - 41,000 = 4,000; 4,000 / 30,000 x 50 = 6.67 -> 6 (rounded down); 44% x 2,000 x 2
    m = savers_match('married', 45000, 2000, 2000)
    assert m['pct'] == 44 and m['match'] == 1760.0
    assert savers_match('married', 70999, 2000)['pct'] == 1   # IRS table: partial to $70,999
    assert savers_match('married', 71000, 2000)['match'] == 0  # none at $71,000
    assert savers_match('hoh', 53250, 2000)['match'] == 0 and savers_match('hoh', 30750, 3000)['match'] == 1000


def test_credit_full_and_phased():
    # single AGI 24,000 <= 24,250: 50% x 1,000 = 500; tax (24,000 - 16,100) x 10% = 790
    c = savers_credit('single', 24000, 1000)
    assert c['rate'] == 0.5 and c['credit'] == 500.0 and not c['limited']
    # single 30,000: 10% tier (26,251-40,250): 10% x 2,000 = 200
    assert savers_credit('single', 30000, 2000)['credit'] == 200.0
    assert savers_credit('single', 40251, 2000)['credit'] == 0.0


def test_credit_limited_to_tax():
    # married 45,000: 50% x 4,000 = 2,000; tax (45,000 - 32,200) x 10% = 1,280
    c = savers_credit('married', 45000, 2000, 2000)
    assert c['tentative'] == 2000.0 and c['credit'] == 1280.0 and c['limited']


def test_page():
    c = appmod.app.test_client()
    html = c.get('/savers-match-calculator').get_data(as_text=True)
    assert '$1,760' in html and '$1,280' in html and '44%' in html
    assert '/savers-match-calculator' in c.get('/sitemap.xml').get_data(as_text=True)
    assert 'IR-2026-148' in html
