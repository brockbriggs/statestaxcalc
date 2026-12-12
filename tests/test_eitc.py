"""2026 earned income credit (rules_2026.json eitc). Hand-checked."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taxcalc import RULES, eitc  # noqa: E402
from app import app  # noqa: E402

client = app.test_client()


def test_table_cells_follow_the_statute_percentages():
    # max credit = credit % x earned income amount; phase-out ends where
    # start + max / phaseout % (26 USC 32(a),(b)); rounding within $1.
    for k, r in RULES['eitc']['by_children'].items():
        assert abs(r['credit_pct'] * r['earned_income_amount'] - r['max_credit']) < 1, k
        for col in ('other', 'married'):
            end = r['phaseout_start'][col] + r['max_credit'] / r['phaseout_pct']
            assert abs(end - r['phaseout_end'][col]) < 1, (k, col)
    assert RULES['eitc']['by_children']['3']['max_credit'] == 8231


def test_one_point_in_each_phase():
    # Phase-in: 1 child, $10,000 x 34% = $3,400
    r = eitc(10000, 'single', 1)
    assert r['credit'] == 3400 and r['stage'] == 'phase-in'
    # Plateau: 2 children, $20,000 (over $18,290, under $23,890) = $7,316
    r = eitc(20000, 'single', 2)
    assert r['credit'] == 7316 and r['stage'] == 'plateau'
    # Phase-out: HOH 2 children $40,000: 7,316 - 21.06% x 16,110 = 3,923.23
    r = eitc(40000, 'hoh', 2)
    assert r['credit'] == 3923.23 and r['stage'] == 'phase-out'
    # Married uses the higher start: 7,316 - 21.06% x 8,840 = 5,454.30
    assert eitc(40000, 'married', 2)['credit'] == 5454.3
    # No children $15,000: 664 - 7.65% x 4,140 = 347.29
    assert eitc(15000, 'single', 0)['credit'] == 347.29
    # Past the end: 0
    assert eitc(63000, 'single', 3)['credit'] == 0


def test_investment_limit_and_agi():
    assert eitc(20000, 'single', 2, investment_income=12200)['credit'] == 7316
    assert eitc(20000, 'single', 2, investment_income=12201)['credit'] == 0
    # Other income raises AGI into the phase-out: AGI 30,000 -> 7,316 - 21.06% x 6,110
    assert eitc(20000, 'single', 2, other_income=10000)['credit'] == round(7316 - 0.2106 * 6110, 2)


def test_page_example_in_raw_html():
    html = client.get('/earned-income-credit-calculator').get_data(as_text=True)
    assert '$3,923.23' in html and '2025-45_IRB' in html
    html = client.get('/earned-income-credit-calculator?filing=single&children=1'
                      '&earned=10000&other=0&investment=0').get_data(as_text=True)
    assert '$3,400.00' in html


def test_2027_table_follows_the_statute_and_rev_proc_2026_35():
    from taxcalc import RULES_2027
    e = RULES_2027['eitc']
    for k, r in e['by_children'].items():
        assert abs(r['credit_pct'] * r['earned_income_amount'] - r['max_credit']) < 1, k
        for col in ('other', 'married'):
            end = r['phaseout_start'][col] + r['max_credit'] / r['phaseout_pct']
            assert abs(end - r['phaseout_end'][col]) < 1, (k, col)
        # joint start = other start + the indexed joint amount (each indexed and rounded separately)
        assert r['phaseout_start']['married'] - r['phaseout_start']['other'] in (7510, 7520)
    assert [e['by_children'][k]['max_credit'] for k in '0123'] == [685, 4573, 7552, 8496]
    assert e['investment_income_limit'] == 12600
    # hand-checked 2027 points: 2 children HOH $40,000: 7,552 - 21.06% x 15,340 = 4,321.40
    assert eitc(40000, 'hoh', 2, year=2027)['credit'] == 4321.4
    # 2026 default unchanged
    assert eitc(40000, 'hoh', 2)['credit'] == 3923.23
    html = client.get('/2027-tax-brackets').get_data(as_text=True)
    assert 'id="eitc-2027"' in html and '$8,496' in html and '$12,600' in html
