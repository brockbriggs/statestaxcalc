"""W-2 vs 1099 calculator. Hand-checked, single, 2026 rules."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import taxcalc  # noqa: E402
from app import app  # noqa: E402

client = app.test_client()


def test_70k_example_by_hand():
    x = taxcalc.w2_vs_1099(70000, 70000, 'single')
    # W-2: FICA 7.65% = 5,355; 53,900 taxable -> 5,800 + 3,500 x 22% = 6,570
    assert x['w2']['payroll']['total'] == 5355 and x['w2']['federal_income_tax'] == 6570
    assert x['w2_take_home'] == 58075 and x['employer_fica'] == 5355
    # 1099: 70,000 x 92.35% = 64,645; x 15.3% = 9,890.685; half 4,945.34
    c = x['c']
    assert abs(c['payroll']['total'] - 9890.685) < 0.01
    # QBI = 20% x min(65,054.66, 65,054.66 - 16,100) = 9,790.93
    assert abs(c['qbi_deduction'] - 9790.93) < 0.01
    # taxable 39,163.73 -> 1,240 + 26,763.73 x 12% = 4,451.65
    assert abs(c['federal_income_tax'] - 4451.65) < 0.01
    assert abs(x['c_take_home'] - 55657.67) < 0.02


def test_break_even_rate_matches_w2_take_home():
    for filing, pay, exp in (('single', 70000, 0), ('married', 120000, 5000), ('hoh', 40000, 2000)):
        x = taxcalc.w2_vs_1099(pay, pay, filing, exp)
        take, _ = taxcalc.contractor_take_home(x['break_even'], filing, exp)
        assert abs(take - x['w2_take_home']) < 0.05, filing
        assert x['break_even'] > pay + exp  # contractor always needs more here
    assert abs(taxcalc.w2_vs_1099(70000, 70000)['break_even'] - 73141.48) < 0.05


def test_page_server_renders_example():
    html = client.get('/w2-vs-1099-calculator').get_data(as_text=True)
    assert '$73,141' in html and '$58,075' in html and '$55,658' in html
    assert '$2,417 less' in html
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert '/w2-vs-1099-calculator<' in xml
    html = client.get('/w2-vs-1099-calculator?filing=single&w2_pay=50000&contract_pay=60000&expenses=0').get_data(as_text=True)
    assert 'more</strong> a year' in html
