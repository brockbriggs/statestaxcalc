"""R75: Iowa 2026 annual tax (Iowa Code 422.5, 422.12), hand-checked."""
import taxcalc
from app import app as flask_app, STATES, state_is_verified

IA = next(s for s in STATES if s['slug'] == 'iowa')


def test_iowa_verified_with_code_sources():
    assert state_is_verified(IA) and IA['starting_point'] == 'federal_taxable_income'
    assert IA['personal_credit'] == {'single': 40, 'married': 80, 'hoh': 80}
    assert any('three and eight-tenths percent' in s['quote'] for s in IA['sources'])


def test_single_60k_hand_checked():
    # $60,000 wages - $16,100 federal std deduction = $43,900 x 3.8% = $1,668.20 - $40 = $1,628.20
    r = taxcalc.calculate(60000, 'single', state=IA)
    assert r['taxable_income'] == 43900
    assert abs(r['state_tax'] - 1628.20) < 0.01


def test_low_income_floor_and_alternate_tax():
    # Joint, net income $13,500 or less: no Iowa tax even with federal taxable income.
    d = taxcalc.state_income_tax(13000, 'married', IA, federal_taxable_income=13000)
    assert d['tax'] == 0
    # Joint, net $20,000 (itemizer-style FTI $20,000): regular $760; alternate
    # ($20,000 - $13,500) x 4.3% = $279.50; floor cap $6,500; minus $80 credit = $199.50
    d = taxcalc.state_income_tax(20000, 'married', IA, federal_taxable_income=20000)
    assert abs(d['tax_before_credits'] - 279.50) < 0.01 and abs(d['tax'] - 199.50) < 0.01
    # Single: no alternate tax; credit can't push tax below zero
    d = taxcalc.state_income_tax(16500, 'single', IA, federal_taxable_income=400)
    assert abs(d['tax'] - 0.0) < 0.01  # 400 x 3.8% = 15.20 < $40 credit


def test_iowa_page_renders_verified_numbers():
    html = flask_app.test_client().get('/tax-calculator/iowa').get_data(as_text=True)
    assert '3.8%' in html and 'legis.iowa.gov' in html
