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


# --- T6 indexing ---

def test_robots_txt_points_to_sitemap():
    r = client.get('/robots.txt')
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    assert 'Sitemap: https://statestaxcalc.com/sitemap.xml' in body
    assert 'Disallow: /calculate' in body


def test_state_page_server_renders_federal_example():
    html = client.get('/tax-calculator/alabama').get_data(as_text=True)
    # MFJ 150000: taxable 117800 -> 2480 + 9120 + 17000*22% = 15340
    # FICA 150000*7.65% = 11475; take-home before state tax 123185
    assert '$15,340' in html and '$11,475' in html and '$123,185' in html
    assert '$117,800' in html
    assert 'id="resultsContainer" class="right-panel p-5"' in html  # not hidden


def test_state_page_hides_unverified_state_tax():
    # states.json has no source/verified yet (T8): no state number in HTML
    html = client.get('/tax-calculator/idaho').get_data(as_text=True)
    assert 'Idaho tax not included' in html
    assert 'Click Calculate' in html


def test_verified_state_shows_state_tax():
    import app as appmod
    st = next(s for s in appmod.STATES if s['slug'] == 'alabama')
    st_copy = dict(st, source='https://example.gov', verified='2026-12-04')
    assert appmod.state_is_verified(st_copy)
    assert not appmod.state_is_verified(st)


def test_state_page_links_new_calculators():
    html = client.get('/tax-calculator/texas').get_data(as_text=True)
    for u in ('/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator',
              '/senior-tax-deduction-calculator'):
        assert f'href="{u}"' in html


def test_sitemap_lists_every_calculator():
    import app as appmod
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    for u in ('/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator',
              '/senior-tax-deduction-calculator', '/all-calculators'):
        assert 'https://statestaxcalc.com' + u in xml
    for s in appmod.STATES:
        assert f'/tax-calculator/{s["slug"]}<' in xml


def test_calculate_omits_unverified_state_tax():
    # Idaho has no source/verified yet (T8): /calculate must not return a state number
    r = client.post('/calculate', json={'income': 80000, 'filing_status': 'single',
                                        'state_slug': 'idaho'})
    d = r.get_json()
    assert d['state_verified'] is False
    assert d['state_tax'] is None
    assert d['state_name'] == 'Idaho'
    # take-home = income - federal - FICA only
    assert abs(d['take_home'] - (80000 - d['federal_tax'] - d['fica_tax'])) < 0.01


def test_calculate_includes_verified_state_tax(monkeypatch):
    import app as appmod
    st = next(s for s in appmod.STATES if s['slug'] == 'arizona')
    fixture = dict(st, source='https://azdor.gov', verified='2026-12-05')
    states = [fixture if s is st else s for s in appmod.STATES]
    monkeypatch.setattr(appmod, 'STATES', states)
    d = client.post('/calculate', json={'income': 100000, 'filing_status': 'single',
                                        'state_slug': 'arizona'}).get_json()
    assert d['state_verified'] is True
    assert d['state_tax'] > 0
    assert abs(d['take_home'] - (100000 - d['federal_tax'] - d['fica_tax'] - d['state_tax'])) < 0.01


def test_calculator_js_respects_state_verified():
    js = open('static/js/calculator.js').read()
    assert 'data.state_verified' in js and 'tax not included yet' in js
    html = client.get('/compare?states=idaho,texas').get_data(as_text=True)
    assert 'data.state_verified' in html and 'Not included yet' in html


def test_doordash_worked_example_in_raw_html():
    html = client.get('/doordash-tax-calculator').get_data(as_text=True)
    # $30,000 - 15,000 mi x 72.5c (10,875) - 600 = 18,525 profit
    # SE tax 18,525 x 92.35% x 15.3% = 2,617.50; AGI 17,216.25;
    # 1,116.25 before QBI; QBI = $400 minimum; 716.25 x 10% = 71.63
    for s in ('$10,875', '$18,525', '$2,617.50', '$400', '$71.63', '$2,689.13', '9.0%'):
        assert s in html, s
    assert 'https://statestaxcalc.com/doordash-tax-calculator' in html
    assert 'irs.gov/newsroom/irs-sets-2026-business-standard-mileage-rate' in html


def test_doordash_custom_inputs_and_bad_input():
    html = client.get('/doordash-tax-calculator?filing=married&earnings=80000'
                      '&miles=20000&expenses=1000').get_data(as_text=True)
    # profit 80,000 - 14,500 - 1,000 = 64,500
    assert '$64,500' in html and 'Your estimate' in html
    r = client.get('/doordash-tax-calculator?filing=xx&earnings=abc&miles=-5')
    assert r.status_code == 200


def test_doordash_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://statestaxcalc.com/doordash-tax-calculator' in xml
    html = client.get('/all-calculators').get_data(as_text=True)
    assert 'href="/doordash-tax-calculator"' in html
