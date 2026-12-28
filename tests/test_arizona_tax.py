"""Arizona 2026 state tax (T8c). Hand-checked against the ADOR 2026 Form 140
instructions: line 43 standard deduction $16,100 single / $32,200 joint /
$24,150 head of household; line 46 tax = line 45 x 2.5%; page 6 items T, U, V
subtract the federal Schedule 1-A tips, overtime and senior amounts."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taxcalc import calculate, state_income_tax  # noqa: E402
from app import app, state_is_verified  # noqa: E402

with open('data/states.json') as f:
    AZ = next(s for s in json.load(f)['states'] if s['slug'] == 'arizona')


def test_arizona_verified_with_2026_form_140_source():
    assert state_is_verified(AZ) and AZ['tax_year'] == 2026
    assert AZ['verified'] == '2026-12-28'
    assert 'FORMS_INDIVIDUAL_2026_140_i.pdf' in AZ['source']


def test_arizona_flat_rate_after_standard_deduction():
    # Single 80,000 - 16,100 = 63,900 x 2.5% = 1,597.50
    assert abs(state_income_tax(80000, 'single', AZ)['tax'] - 1597.50) < 1e-6
    # Joint 150,000 - 32,200 = 117,800 x 2.5% = 2,945.00
    assert abs(state_income_tax(150000, 'married', AZ)['tax'] - 2945.00) < 1e-6
    # Head of household 60,000 - 24,150 = 35,850 x 2.5% = 896.25
    assert abs(state_income_tax(60000, 'hoh', AZ)['tax'] - 896.25) < 1e-6
    # Income under the deduction -> 0
    assert state_income_tax(15000, 'single', AZ)['tax'] == 0


def test_arizona_subtracts_federal_tips_deduction():
    # Single 50,000 pay incl. 10,000 tips: federal tips deduction 10,000
    # (under the $25,000 cap, MAGI under $150,000). Arizona:
    # 50,000 - 10,000 - 16,100 = 23,900 x 2.5% = 597.50 (vs 847.50 without tips).
    assert calculate(50000, 'single', state=AZ, tips=10000)['state_tax'] == 597.50
    assert calculate(50000, 'single', state=AZ)['state_tax'] == 847.50


def test_arizona_page_shows_sourced_math():
    html = app.test_client().get('/tax-calculator/arizona').get_data(as_text=True)
    assert '$16,100' in html and 'azdor.gov' in html
