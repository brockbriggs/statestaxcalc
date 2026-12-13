"""R80: kiddie tax calculator (Form 8615, 2026 amounts from Rev. Proc. 2025-32)."""
import json
import taxcalc
from app import app as flask_app


def test_rules_2026_amounts():
    k = json.load(open('data/rules_2026.json'))['kiddie_tax']
    assert k['reduction_amount'] == 1350 and k['threshold'] == 2 * 1350
    assert k['dependent_std_deduction'] == {'minimum': 1350, 'earned_plus': 450}
    assert any('$1,350' in q for q in k['quotes'])
    assert any('$2,700' in q for q in k['form_quotes'])


def test_under_threshold_hand_checked():
    # $2,000 interest, no wages: std ded $1,350, taxable $650, 10% = $65; no kiddie tax.
    k = taxcalc.kiddie_tax(2000, 0, 150000, 'married')
    assert k['std_deduction'] == 1350 and k['taxable'] == 650
    assert k['nui'] == 0 and not k['applies'] and k['tax'] == 65


def test_over_threshold_hand_checked():
    # $10,000 interest; parents MFJ $150,000 taxable (22% bracket, $100,800-$211,400).
    # Line 5 = $10,000 - $2,700 = $7,300 -> $7,300 x 22% = $1,606.
    # Rest $8,650 - $7,300 = $1,350 x 10% = $135. Line 16 = $1,741 > line 17 $865.
    k = taxcalc.kiddie_tax(10000, 0, 150000, 'married')
    assert k['taxable'] == 8650 and k['nui'] == 7300
    assert k['parent_without'] == 22424 and k['tentative'] == 1606
    assert k['rest_tax'] == 135 and k['line17'] == 865 and k['tax'] == 1741


def test_earned_income_raises_std_deduction():
    # $3,000 wages + $3,000 interest: std ded $3,450, taxable $2,550; line 3 $300 -> NUI $300.
    k = taxcalc.kiddie_tax(3000, 3000, 50000, 'single')
    assert k['std_deduction'] == 3450 and k['taxable'] == 2550 and k['nui'] == 300
    assert k['tentative'] == 300 * 0.12


def test_page_renders_example_and_sources():
    c = flask_app.test_client()
    html = c.get('/kiddie-tax-calculator').get_data(as_text=True)
    assert '$1,741' in html and '$2,700' in html and 'Form 8615' in html
    assert 'irs.gov/irb/2025-45_IRB' in html and 'data-live-steps' in html
    html = c.get('/kiddie-tax-calculator?unearned=2000&earned=0&parent=150000&pfiling=married').get_data(as_text=True)
    assert 'No kiddie tax' in html and '$65' in html
    assert '/kiddie-tax-calculator' in c.get('/sitemap.xml').get_data(as_text=True)
