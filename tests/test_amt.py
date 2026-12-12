"""R53: 2026 AMT (taxcalc.amt). Hand-checked."""
from taxcalc import amt, RULES, bracket_tax
from app import app


def test_rules_cross_check_50_percent_phaseout():
    a = RULES['amt']
    # Rev. Proc. 2025-32 'fully phased out' amounts = start + exemption / 50%
    assert a['phaseout_start']['single'] + a['exemption']['single'] / a['phaseout_rate'] == 680200
    assert a['phaseout_start']['married'] + a['exemption']['married'] / a['phaseout_rate'] == 1280400


def test_below_phaseout_iso():
    # Single $150,000, std deduction, $100,000 ISO spread. Regular: taxable
    # 133,900 -> 1,240 + 4,560 + 12,166 + 24% x 28,200 = 24,734.
    # AMTI 133,900 + 16,100 + 100,000 = 250,000; exemption 90,100 in full;
    # 159,900 x 26% = 41,574 -> AMT 16,840.
    m = amt('single', 150000, iso_spread=100000)
    assert m['regular_tax'] == 24734 and m['amti'] == 250000 and m['exemption'] == 90100
    assert m['tmt'] == 41574 and m['amt'] == 16840


def test_above_phaseout_hand_checked():
    # Single $700,000, std, $200,000 ISO: AMTI 900,000; exemption 90,100 -
    # 50% x 400,000 -> 0; TMT = 26% x 244,500 + 28% x 655,500 = 63,570 + 183,540 = 247,110.
    m = amt('single', 700000, iso_spread=200000)
    assert m['exemption'] == 0 and m['tmt'] == 247110
    assert m['amt'] == round(247110 - bracket_tax(683900, RULES['federal_brackets']['single']), 2)
    # Partial phase-out: married AMTI 1,100,000 -> exemption 140,200 - 50,000 = 90,200
    m = amt('married', 1000000, itemized=100000, salt=100000, iso_spread=100000)
    assert m['amti'] == 1100000 and m['exemption'] == 90200


def test_page():
    c = app.test_client()
    html = c.get('/amt-calculator').get_data(as_text=True)
    assert 'id="amt_total">$30,578<' in html and '$680,200' in html
    assert '/amt-calculator' in c.get('/sitemap.xml').get_data(as_text=True)
