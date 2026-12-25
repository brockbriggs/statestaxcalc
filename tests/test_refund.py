"""R42: tax refund calculator (taxcalc.refund_estimate). Hand-checked, 2026 rules."""
from taxcalc import refund_estimate, RULES
from app import app

client = app.test_client()


def test_example_hoh_two_children_hand_checked():
    # HOH $35,000, 2 kids, $1,500 withheld. Std deduction 24,150 -> taxable
    # 10,850 x 10% = 1,085 tax; CTC 4,400 covers it (nonrefundable 1,085,
    # 3,315 left, cap 2 x 1,700 = 3,400, 15% x 32,500 = 4,875 -> 3,315).
    # EITC: 7,316 - 21.06% x (35,000 - 23,890) = 4,976.23.
    # Refund = 1,500 - 0 + 3,315 + 4,976.23 = 9,791.23.
    assert RULES['standard_deduction']['hoh'] == 24150
    p = refund_estimate('hoh', 35000, 1500, children=2)
    assert p['income_tax'] == 1085 and p['ctc']['refundable'] == 3315
    assert p['eitc']['credit'] == 4976.23 and p['refund'] == 9791.23


def test_overtime_deduction_and_balance_due():
    # Single $52,000, $4,000 overtime premium: taxable 52,000 - 16,100 - 4,000
    # = 31,900 -> 1,240 + 12% x 19,500 = 3,580. Withheld 4,500 -> refund 920.
    p = refund_estimate('single', 52000, 4500, overtime_premium=4000)
    assert p['income_tax'] == 3580 and p['refund'] == 920
    # Withheld 3,000 -> owe 580
    assert refund_estimate('single', 52000, 3000, overtime_premium=4000)['refund'] == -580


def test_page():
    html = client.get('/tax-refund-calculator').get_data(as_text=True)
    assert '<h1 class="fw-bold text-white">Tax Refund Calculator 2027</h1>' in html and 'id="refund_total">$9,791<' in html
    assert '<link rel="canonical" href="https://www.statestaxcalc.com/tax-refund-calculator">' in html
    h = client.get('/tax-refund-calculator?filing=single&wages=52000&withheld=3000&overtime=4000').get_data(as_text=True)
    assert 'You owe for 2026' in h and 'id="refund_total">$580<' in h
    assert '/tax-refund-calculator' in client.get('/sitemap.xml').get_data(as_text=True)
