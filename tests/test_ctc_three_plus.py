"""R52: child tax credit, 3+ children alternative refundable amount
(26 U.S.C. 24(d)(1)(B)(ii); Schedule 8812 Part II-B). Hand-checked."""
from taxcalc import child_tax_credit, RULES
from app import app


def test_alternative_wins_when_ss_taxes_exceed_15_percent_formula():
    assert RULES['child_tax_credit']['per_child'] == 2200
    # 3 children, $5,000 earned, no tax, $2,000 of Social Security + Medicare
    # tax, no EIC (e.g. investment income over the limit).
    # 15% x (5,000 - 2,500) = 375; alternative 2,000 - 0 = 2,000 (larger);
    # unused credit 3 x 2,200 = 6,600; cap 3 x 1,700 = 5,100 -> 2,000.
    c = child_tax_credit('married', 5000, 3, 0, earned_income=5000, tax_before_credits=0,
                         social_security_taxes=2000, eic=0)
    assert c['earned_formula'] == 375 and c['alt_amount'] == 2000 and c['alt_used']
    assert c['refundable'] == 2000
    # EIC above the SS taxes -> alternative 0 -> 15% formula stays
    c = child_tax_credit('married', 5000, 3, 0, earned_income=5000, tax_before_credits=0,
                         social_security_taxes=2000, eic=2250)
    assert c['alt_amount'] == 0 and c['refundable'] == 375 and not c['alt_used']


def test_alternative_ignored_under_three_children_and_by_default():
    c = child_tax_credit('married', 5000, 2, 0, earned_income=5000, social_security_taxes=2000)
    assert c['alt_amount'] is None and c['refundable'] == 375
    c = child_tax_credit('married', 5000, 3, 0, earned_income=5000)
    assert c['alt_amount'] is None and c['refundable'] == 375


def test_page_shows_line_7b_for_three_children():
    # married, $60,000 wages, 3 children: FICA 7.65% = 4,590; 2026 EIC (3 kids,
    # joint) = 8,231 - 21.06% x (60,000 - 31,160) = 2,157.30; 7b = 2,432.70.
    html = app.test_client().get('/child-tax-credit-calculator?filing=married&wages=60000&children=3&others=0').get_data(as_text=True)
    assert 'id="ctc-alt"' in html and '$4,590 − earned income credit $2,157<' in html and '>$2,433<' in html
