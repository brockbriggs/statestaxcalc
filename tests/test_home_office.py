"""Home office deduction (rules_2026.json home_office). Hand-checked."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taxcalc import home_office  # noqa: E402
from app import app  # noqa: E402

client = app.test_client()


def test_simplified_capped_at_300_sq_ft_1500():
    # 400 sq ft office: only 300 count -> 300 x $5 = $1,500
    h = home_office(60000, 400, 2000, 0)
    assert h['simple'] == 1500 and h['simple_area'] == 300 and h['best'] == 'simplified'
    # 100 sq ft -> $500
    assert home_office(60000, 100, 2000, 0)['simple'] == 500


def test_regular_method_and_tax_saved():
    # 200 / 1,500 = 13.33% x $27,000 = $3,600 (beats 200 x $5 = $1,000)
    h = home_office(60000, 200, 1500, 27000)
    assert h['regular'] == 3600 and h['simple'] == 1000 and h['best'] == 'regular'
    # SE tax saved: 3,600 x 92.35% x 15.3% = 508.66
    assert h['saved_se_tax'] == 508.66
    # Income tax: AGI falls 3,600 - 254.33 (half SE) = 3,345.67; QBI falls 20% of
    # that, so taxable falls 2,676.54, all in the 12% bracket -> 321.18
    assert abs(h['saved_income_tax'] - 321.18) <= 0.02


def test_income_limit_and_carryover():
    # Profit $1,000: simplified 300 x 5 = 1,500 -> 1,000 (no carryover);
    # regular 20% x 20,000 = 4,000 -> 1,000, 3,000 carries over.
    h = home_office(1000, 300, 1500, 20000)
    assert h['simple'] == 1000 and h['regular'] == 1000 and h['carryover'] == 3000


def test_page_example_server_rendered():
    html = client.get('/home-office-deduction-calculator').get_data(as_text=True)
    assert '$3,600' in html and 'Best deduction: regular method' in html
    assert 'Simplified-Option-for-Home-Office-Deduction' in html
    html = client.get('/home-office-deduction-calculator?filing=single&profit=50000'
                      '&office=400&home=2000&expenses=0').get_data(as_text=True)
    assert '$1,500' in html and 'capped at 300' in html
