"""R41: W-4 calculator (taxcalc.w4_plan). Hand-checked with 2026 rules."""
from taxcalc import w4_plan, RULES
from app import app

client = app.test_client()


def test_example_hand_checked_shortfall_goes_to_step_4c():
    # Single, $2,000 biweekly, $10,000 side income, plain W-4.
    # Withholding: 52,000 - 8,600 (line 1g) = 43,400; row 19,900: 1,240 +
    # 12% x 23,500 = 4,060 / 26 = 156.15 per check -> 4,059.90 a year.
    # Tax: 62,000 - 16,100 = 45,900; 10% x 12,400 + 12% x 33,500 = 5,260.
    # Gap 1,200.10 / 26 = 46.16 -> $47 extra; refund 4,059.90 + 47 x 26 - 5,260 = 21.90.
    assert RULES['standard_deduction']['single'] == 16100
    p = w4_plan('biweekly', 'single', 2000, other_income=10000)
    assert p['per_check'] == 156.15 and p['withheld'] == 4059.9
    assert p['income_tax'] == 5260 and p['refund_now'] == -1200.1
    assert p['new4c'] == 47 and p['refund_new'] == 21.9
    # lands at or above the target, by less than $1 per check (dollar rounding)
    assert 0 <= p['refund_new'] - 0 < p['periods']


def test_target_refund_and_monthly_within_10():
    # Monthly: rounding to the dollar overshoots by less than 12 x $1.
    p = w4_plan('monthly', 'single', 5000, other_income=6000, target_refund=500)
    assert p['change'] == 'more' and 0 <= p['refund_new'] - 500 < 12
    assert abs(p['refund_new'] - 500) <= 10


def test_over_withheld_uses_step3_credits_then_4b():
    # Married, $3,000 biweekly, $200 pre-tax, 2 kids, target $1,000:
    # 2 x $2,200 credit not on Step 3 -> Step 3 = 3,400 brings the refund to ~$1,000.
    p = w4_plan('biweekly', 'married', 3000, 200, children=2, target_refund=1000)
    assert p['change'] == 'less' and p['new3'] == 3400 and p['new4b'] == 0
    assert 1000 <= p['refund_new'] < 1000 + 26
    # No children: over-withholding goes to Step 4(b), rounded down to $100
    p = w4_plan('biweekly', 'single', 2500, overtime_premium=5000)
    assert p['new4b'] % 100 == 0 and p['new4b'] > 0 and 0 <= p['refund_new'] < 100


def test_page():
    html = client.get('/w4-calculator').get_data(as_text=True)
    assert 'W-4 Calculator (2026)' in html and 'id="w4_now">$1,200' in html and 'Step 4(c) $47 per check' in html
    assert '<link rel="canonical" href="https://www.statestaxcalc.com/w4-calculator">' in html
    assert client.get('/w4-calculator?pay=3000&filing=married&children=2&frequency=weekly&target=500').status_code == 200
    assert '/w4-calculator' in client.get('/sitemap.xml').get_data(as_text=True)
