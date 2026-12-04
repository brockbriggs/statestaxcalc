"""Route tests: calculator pages must server-render numbers in raw HTML."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from app import app  # noqa: E402

client = app.test_client()


def test_overtime_page_worked_example_in_raw_html():
    html = client.get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    # $28 x 0.5 x 6 x 50 = 4200 premium; single, wages 70840.
    # Without: 70840-16100 = 54740 -> 1240 + 4560 + 4340*22% = 6754.80
    # With: 50540 -> 5800 + 140*22% = 5830.80 -> saved 924.00
    assert '$4,200' in html
    assert '$6,754.80' in html and '$5,830.80' in html
    assert '$924.00' in html
    assert 'https://www.law.cornell.edu/uscode/text/26/225' in html
    assert 'rel="canonical"' in html


def test_overtime_page_user_inputs_cap_and_phaseout():
    html = client.get('/no-tax-on-overtime-calculator?filing=single&wages=160500'
                      '&qualified=20000').get_data(as_text=True)
    assert '$12,500' in html   # cap
    assert '$11,500' in html   # after phase-out
    assert '(entered)' in html


def test_overtime_page_bad_input_does_not_crash():
    r = client.get('/no-tax-on-overtime-calculator?filing=xx&wages=abc&rate=-5')
    assert r.status_code == 200


def test_sitemap_lists_overtime_calculator():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://statestaxcalc.com/no-tax-on-overtime-calculator' in xml


def test_tips_page_worked_example_in_raw_html():
    html = client.get('/no-tax-on-tips-calculator').get_data(as_text=True)
    # single, 38000 pay incl. 16000 tips.
    # Without: 38000-16100 = 21900 -> 1240 + 9500*12% = 2380.00
    # With: 5900 -> 590.00 -> saved 1790.00
    assert '$16,000' in html
    assert '$2,380.00' in html and '$590.00' in html and '$1,790.00' in html
    assert 'https://www.law.cornell.edu/uscode/text/26/224' in html


def test_tips_page_cap_and_phaseout():
    # MAGI 160500 single: cap 25000, excess 10500 -> -1000 -> 24000
    html = client.get('/no-tax-on-tips-calculator?filing=single&wages=160500'
                      '&tips=30000').get_data(as_text=True)
    assert '$25,000' in html and '$24,000' in html


def test_tips_cap_is_per_return_for_joint():
    html = client.get('/no-tax-on-tips-calculator?filing=married&wages=120000'
                      '&tips=40000').get_data(as_text=True)
    assert 'Tips deduction</div>\n                <div class="ot-big">$25,000' in html


def test_tips_capped_at_total_pay():
    r = client.get('/no-tax-on-tips-calculator?wages=1000&tips=5000')
    assert r.status_code == 200 and '$1,000' in r.get_data(as_text=True)


def test_sitemap_lists_tips_calculator():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://statestaxcalc.com/no-tax-on-tips-calculator' in xml


def test_senior_page_worked_example_in_raw_html():
    html = client.get('/senior-tax-deduction-calculator').get_data(as_text=True)
    # single 67, SS 24000, pension/IRA 30000 (see tests/test_taxcalc.py
    # test_ss_tier2_single_worked_example): provisional 42000, taxable SS
    # 11300, AGI 41300, std 16100 + 2050, senior 6000, tax 2530.00 -> 1810.00
    for n in ('$42,000', '$11,300', '$41,300', '$2,050', '$18,150',
              '$6,000', '$2,530.00', '$1,810.00', '$720.00'):
        assert n in html, n
    assert 'https://www.law.cornell.edu/uscode/text/26/86' in html
    assert 'https://www.irs.gov/irb/2025-45_IRB' in html
    assert 'https://statestaxcalc.com/senior-tax-deduction-calculator' in html


def test_senior_page_joint_inputs():
    html = client.get('/senior-tax-deduction-calculator?filing=married&seniors=2'
                      '&ss=40000&other=60000&wages=0').get_data(as_text=True)
    assert '$34,000' in html     # taxable SS capped at 85%
    assert '$12,000' in html     # 2 x 6000
    assert '$5,084.00' in html


def test_senior_page_phaseout():
    html = client.get('/senior-tax-deduction-calculator?filing=single&seniors=1'
                      '&ss=30000&other=100000').get_data(as_text=True)
    assert '$2,970' in html and '$3,030' in html


def test_senior_page_bad_input_does_not_crash():
    r = client.get('/senior-tax-deduction-calculator?filing=xx&seniors=9&ss=abc&other=-5')
    assert r.status_code == 200


def test_sitemap_and_directory_list_senior_calculator():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://statestaxcalc.com/senior-tax-deduction-calculator' in xml
    html = client.get('/all-calculators').get_data(as_text=True)
    assert '/senior-tax-deduction-calculator' in html
