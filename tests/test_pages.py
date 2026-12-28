"""Route tests: calculator pages must server-render numbers in raw HTML."""
import pytest
import json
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
    assert 'https://www.statestaxcalc.com/no-tax-on-overtime-calculator' in xml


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
    assert 'https://www.statestaxcalc.com/no-tax-on-tips-calculator' in xml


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
    assert 'https://www.statestaxcalc.com/senior-tax-deduction-calculator' in html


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
    assert 'https://www.statestaxcalc.com/senior-tax-deduction-calculator' in xml
    html = client.get('/all-calculators').get_data(as_text=True)
    assert '/senior-tax-deduction-calculator' in html


# --- T6 indexing ---

def test_robots_txt_points_to_sitemap():
    r = client.get('/robots.txt')
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    assert 'Sitemap: https://www.statestaxcalc.com/sitemap.xml' in body
    assert 'Disallow: /calculate' in body


def test_state_page_server_renders_federal_example():
    html = client.get('/tax-calculator/alabama').get_data(as_text=True)
    # MFJ 150000: taxable 117800 -> 2480 + 9120 + 17000*22% = 15340
    # FICA 150000*7.65% = 11475; take-home before state tax 123185
    assert '$15,340' in html and '$11,475' in html and '$123,185' in html
    assert '$117,800' in html
    assert 'id="resultsContainer" class="right-panel p-4 p-lg-5"' in html  # not hidden


def test_state_page_hides_unverified_state_tax():
    # states.json has no source/verified yet (T8): no state number in HTML
    html = client.get('/tax-calculator/idaho').get_data(as_text=True)
    assert 'Idaho tax not included' in html
    assert 'Click Calculate' not in html  # design 2026-12-09: no Calculate button
    assert 'calculateBtn' not in html and 'data-breakdown' in html
    # design 2026-12-09 e: no Idaho segment in the breakdown bar, only a note
    assert 'data-part="state"' not in html and 'Idaho tax: not included yet' in html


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
        assert 'https://www.statestaxcalc.com' + u in xml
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
    assert 'data.state_verified' in js and 'tax not included' in js
    # The breakdown table is refilled only from the server's table, which has no
    # state row for an unverified state (app.tax_table).
    assert 'fillTaxTable(data.table)' in js
    assert 'data.state_verified' in open('static/js/breakdown.js').read()
    html = client.get('/compare?states=idaho,texas').get_data(as_text=True)
    assert 'Idaho tax: not included yet' in html and 'Not included yet' in html


def test_doordash_worked_example_in_raw_html():
    html = client.get('/doordash-tax-calculator').get_data(as_text=True)
    # 7,500 mi x 72.5c (5,437.50) + 7,500 mi x 76c (5,700) = 11,137.50
    # $30,000 - 11,137.50 - 600 = 18,262.50 profit
    # SE tax 18,262.50 x 92.35% = 16,865.42 x 15.3% = 2,580.41; AGI 16,972.30;
    # 872.30 before QBI; QBI = $400 minimum; 472.30 x 10% = 47.23
    # Total 2,627.64 = 8.8% of 30,000
    for s in ('$5,437.50', '$5,700', '$11,137.50', '$18,262.50', '$2,580.41', '$400',
              '$47.23', '$2,627.64', '8.8%'):
        assert s in html, s
    assert 'https://www.statestaxcalc.com/doordash-tax-calculator' in html
    assert 'irs.gov/newsroom/irs-sets-2026-business-standard-mileage-rate' in html
    assert 'irs.gov/tax-professionals/standard-mileage-rates' in html
    assert 'name="miles_h1"' in html and 'name="miles_h2"' in html


def test_doordash_custom_inputs_and_bad_input():
    html = client.get('/doordash-tax-calculator?filing=married&earnings=80000'
                      '&miles_h1=20000&miles_h2=0&expenses=1000').get_data(as_text=True)
    # profit 80,000 - 20,000 x 72.5c (14,500) - 1,000 = 64,500
    assert '$64,500' in html and 'Your estimate' in html
    html = client.get('/doordash-tax-calculator?earnings=80000'
                      '&miles_h1=0&miles_h2=20000&expenses=1000').get_data(as_text=True)
    # profit 80,000 - 20,000 x 76c (15,200) - 1,000 = 63,800
    assert '$15,200' in html and '$63,800' in html
    r = client.get('/doordash-tax-calculator?filing=xx&earnings=abc&miles=-5')
    assert r.status_code == 200


def test_doordash_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/doordash-tax-calculator' in xml
    html = client.get('/all-calculators').get_data(as_text=True)
    assert 'href="/doordash-tax-calculator"' in html


def test_uber_worked_example_in_raw_html():
    html = client.get('/uber-tax-calculator').get_data(as_text=True)
    # Miles: 10,000 x 72.5c (7,250) + 10,000 x 76c (7,600) = 14,850
    # $45,000 gross - 11,000 fees - 14,850 - 900 = 18,250
    # SE tax 18,250 x 92.35% = 16,853.88 x 15.3% = 2,578.64; AGI 16,960.68;
    # 860.68 before QBI; $400 minimum; 460.68 x 10% = 46.07
    # Total 2,624.71 (656.18 a quarter); set aside 2,624.71 / 34,000 deposits = 7.7%
    for s in ('$11,000', '$7,250', '$7,600', '$14,850', '$18,250', '$2,578.64', '$400',
              '$46.07', '$2,624.71', '$656.18', '7.7%', '1099-K'):
        assert s in html, s
    assert 'https://www.statestaxcalc.com/uber-tax-calculator' in html
    assert 'uber.com/drive/tax-information/tax-documents' in html
    assert 'irs.gov/businesses/small-businesses-self-employed/manage-taxes-for-your-gig-work' in html


def test_uber_custom_inputs_and_bad_input():
    html = client.get('/uber-tax-calculator?filing=married&earnings=60000&fees=15000'
                      '&miles_h1=10000&miles_h2=0&expenses=500').get_data(as_text=True)
    # 60,000 - 15,000 - 7,250 - 500 = 37,250
    assert '$37,250' in html and 'Your estimate' in html
    r = client.get('/uber-tax-calculator?filing=xx&earnings=abc&fees=-1')
    assert r.status_code == 200
    # Fees larger than pay never produce a negative profit
    html = client.get('/uber-tax-calculator?earnings=1000&fees=5000').get_data(as_text=True)
    assert '$0' in html


def test_uber_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/uber-tax-calculator' in xml
    html = client.get('/all-calculators').get_data(as_text=True)
    assert 'href="/uber-tax-calculator"' in html
    html = client.get('/doordash-tax-calculator').get_data(as_text=True)
    assert 'href="/uber-tax-calculator"' in html


def test_estimated_tax_worked_example_in_raw_html():
    html = client.get('/quarterly-estimated-tax-calculator').get_data(as_text=True)
    # $60,000 profit: SE 55,410 x 15.3% = 8,477.73; AGI 55,761.14; QBI capped at
    # 20% of 39,661.14 = 7,932.23; taxable 31,728.91 -> 1,240 + 19,328.91 x 12%
    # = 3,559.47; total 12,037.20; 90% = 10,833.48; 100% of 2025 = 8,000 -> 2,000 each
    for s in ('$8,477.73', '$3,559.47', '$12,037.20', '$10,833.48', '$8,000.00',
              '$2,000.00', '$3,009.30', 'January 15, 2027', 'February 1, 2027',
              'January 18, 2028'):
        assert s in html, s
    assert 'law.cornell.edu/uscode/text/26/6654' in html
    assert 'https://www.statestaxcalc.com/quarterly-estimated-tax-calculator' in html


def test_estimated_tax_custom_inputs():
    # Override + withholding + 110%: 20,000 tax, prior 15,000 x 110% = 16,500,
    # less 6,000 withheld = 10,500 -> 2,625 each
    html = client.get('/quarterly-estimated-tax-calculator?filing=married&profit=0'
                      '&tax_override=20000&withholding=6000&prior_tax=15000'
                      '&prior_agi=200000').get_data(as_text=True)
    assert '$16,500.00' in html and '$2,625.00' in html and '110%' in html
    # No prior return -> 90% only
    html = client.get('/quarterly-estimated-tax-calculator?tax_override=10000'
                      '&prior_tax=0&no_prior=1').get_data(as_text=True)
    assert '$9,000.00' in html and '$2,250.00' in html
    # Under $1,000 owed -> not required
    html = client.get('/quarterly-estimated-tax-calculator?tax_override=900'
                      '&prior_tax=5000&prior_agi=40000').get_data(as_text=True)
    assert 'Not required' in html
    assert client.get('/quarterly-estimated-tax-calculator?profit=abc&filing=x').status_code == 200


def test_estimated_tax_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/quarterly-estimated-tax-calculator' in xml
    for page in ('/all-calculators', '/doordash-tax-calculator', '/uber-tax-calculator'):
        html = client.get(page).get_data(as_text=True)
        assert 'href="/quarterly-estimated-tax-calculator"' in html, page


def test_s_corp_worked_example_in_raw_html():
    html = client.get('/s-corp-tax-calculator').get_data(as_text=True)
    for s in ('$22,364.55', '$14,129.55', '$3,825.00', '$42.00', '$44,633',
              '$10,025.41', '$17,717.41', '$19,217.41', '$3,147'):
        assert s in html, s
    assert 'irs.gov/taxtopics/tc759' in html
    assert 'S-Corporation-Compensation-and-Medical-Insurance-Issues' in html
    assert 'https://www.statestaxcalc.com/s-corp-tax-calculator' in html


def test_s_corp_custom_inputs():
    html = client.get('/s-corp-tax-calculator?profit=400000&salary=120000'
                      '&costs=0&filing=single').get_data(as_text=True)
    assert '$99,354.09' in html and 'specified service' in html
    html = client.get('/s-corp-tax-calculator?profit=20000&salary=15000'
                      '&costs=3000').get_data(as_text=True)
    assert 'cost you more' in html
    assert client.get('/s-corp-tax-calculator?profit=x&filing=q').status_code == 200


def test_s_corp_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/s-corp-tax-calculator' in xml
    for page in ('/all-calculators', '/quarterly-estimated-tax-calculator'):
        assert 'href="/s-corp-tax-calculator"' in client.get(page).get_data(as_text=True), page


def test_state_pages_canonical_and_description():
    html = client.get('/tax-calculator/nevada').get_data(as_text=True)
    assert '<link rel="canonical" href="https://www.statestaxcalc.com/tax-calculator/nevada">' in html
    # Sourced: NV Dept. of Taxation; example $150,000 MFJ -> $123,185 take-home
    assert 'content="Nevada has no state income tax on wages.' in html
    assert '$150,000 married → $123,185' in html
    html = client.get('/tax-calculator/illinois').get_data(as_text=True)
    # C6 (2026-12-28): R89 reverted. Google moved "tax calculator" to /tax-calculator/florida, so only
    # Florida keeps a generic "Tax Calculator 2026:" title; Illinois is back on its own state intent.
    assert '<title>Illinois (IL) Income Tax Calculator 2026 | StatesTaxCalc</title>' in html
    assert 'content="2026 Illinois (IL) income tax calculator. Example: $150,000 married' in html
    assert html.count('name="description"') == 1
    # C1 (2026-12-21): Florida title/meta lead with the generic federal intent; Texas unchanged.
    html = client.get('/tax-calculator/florida').get_data(as_text=True)
    assert '<title>Tax Calculator 2026: Federal Tax + FICA (Florida, No State Tax)</title>' in html
    # $150,000 MFJ: $15,340 federal (IRS Rev. Proc. 2025-32), $11,475 FICA (SSA cbb + 26 U.S.C. 3101)
    assert 'content="2026 tax calculator: federal income tax + FICA, no Florida state tax. Example: $150,000 married → $15,340 federal tax, $11,475 FICA, $123,185 take-home.' in html
    assert html.count('name="description"') == 1
    # C6: no two state pages share the generic "Tax Calculator 2026:" title lead (query split).
    generic = [s for s in (st['slug'] for st in __import__('app').STATES)
               if '<title>Tax Calculator 2026:' in client.get(f'/tax-calculator/{s}').get_data(as_text=True)]
    assert generic == ['florida'], generic
    html = client.get('/tax-calculator/texas').get_data(as_text=True)
    assert '<title>Texas (TX) Income Tax Calculator 2026 | StatesTaxCalc</title>' in html
    assert 'content="Texas has no state income tax on wages.' in html
    # Unverified state never claims its state tax is included
    html = client.get('/tax-calculator/idaho').get_data(as_text=True)
    assert 'Idaho state tax is not included yet.' in html
    assert html.count('name="description"') == 1


def test_overtime_page_cites_schedule_1a_rounding():
    from app import app
    html = app.test_client().get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    assert 'next lower whole number' in html
    assert 'irs-dft/f1040s1a--dft.pdf' in html


def test_home_page_links_every_calculator():
    from app import CALCULATORS
    html = client.get('/').get_data(as_text=True)
    assert len(CALCULATORS) >= 7
    for c in CALCULATORS:
        assert f'href="{c["url"]}"' in html, c['url']


def test_each_calculator_links_at_least_three_others():
    from app import CALCULATORS
    for c in CALCULATORS:
        html = client.get(c['url']).get_data(as_text=True)
        assert 'Related calculators' in html, c['url']
        others = [o for o in CALCULATORS if o['url'] != c['url']
                  and f'href="{o["url"]}"' in html]
        assert len(others) >= 3, c['url']


def test_state_page_links_all_calculators():
    from app import CALCULATORS
    html = client.get('/tax-calculator/texas').get_data(as_text=True)
    for c in CALCULATORS:
        assert f'href="{c["url"]}"' in html, c['url']


def test_capital_gains_worked_example_in_raw_html():
    html = client.get('/capital-gains-tax-calculator').get_data(as_text=True)
    assert '$3,667.50' in html and '$8,687.50' in html and '$5,550' in html
    assert '$49,450' in html and '$98,900' in html and '$613,700' in html
    assert 'https://www.irs.gov/irb/2025-45_IRB' in html
    assert 'rel="canonical"' in html


def test_capital_gains_custom_and_bad_input():
    html = client.get('/capital-gains-tax-calculator?filing=married&income=300000'
                      '&long_term=100000').get_data(as_text=True)
    assert '$3,800.00' in html and '$18,800.00' in html
    r = client.get('/capital-gains-tax-calculator?filing=x&income=abc&long_term=-5')
    assert r.status_code == 200


def test_capital_gains_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/capital-gains-tax-calculator' in xml
    assert 'href="/capital-gains-tax-calculator"' in client.get('/all-calculators').get_data(as_text=True)


def test_1099_worked_example_in_raw_html():
    # $60,000 - $8,000 = $52,000 profit; x 92.35% = 48,022 x 15.3% = 7,347.37 SE tax.
    # AGI 52,000 - 3,673.68 = 48,326.32; - 16,100 = 32,226.32;
    # QBI = min(20% x 48,326.32, 20% x 32,226.32) = 6,445.26; taxable 25,781.05
    # -> 1,240 + 13,381.05 x 12% = 2,845.73. Total 10,193.10 = 17.0% of 60,000.
    html = client.get('/1099-tax-calculator').get_data(as_text=True)
    assert '$7,347.37' in html and '$6,445' in html and '$2,845.73' in html
    assert '$10,193.10' in html and '17.0%' in html
    assert 'rel="canonical" href="https://www.statestaxcalc.com/1099-tax-calculator"' in html


def test_1099_custom_and_bad_input():
    html = client.get('/1099-tax-calculator?filing=married&earnings=100000&expenses=0'
                      '&miles_h1=1000&miles_h2=1000').get_data(as_text=True)
    assert '$725' in html and '$760' in html and '$1,485' in html  # 72.5c + 76c
    assert client.get('/1099-tax-calculator?earnings=abc&filing=zz').status_code == 200


def test_1099_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/1099-tax-calculator' in xml
    assert 'href="/1099-tax-calculator"' in client.get('/').get_data(as_text=True)


def test_se_tax_worked_example_in_raw_html():
    # $80,000 x 92.35% = 73,880; x 12.4% = 9,161.12; x 2.9% = 2,142.52;
    # total 11,303.64; half 5,651.82.
    html = client.get('/self-employment-tax-calculator').get_data(as_text=True)
    for s in ('$73,880.00', '$9,161.12', '$2,142.52', '$11,303.64', '$5,651.82', '$184,500'):
        assert s in html, s
    assert 'https://irs.gov/pub/irs-pdf/f1040sse.pdf' in html
    assert 'Line 10.' in html and 'Line 13.' in html


def test_se_tax_page_w2_cap_and_bad_input():
    html = client.get('/self-employment-tax-calculator?filing=single&profit=100000'
                      '&w2=150000').get_data(as_text=True)
    assert '$4,278.00' in html and '$381.15' in html and '$7,337.30' in html
    assert client.get('/self-employment-tax-calculator?profit=x&w2=-3').status_code == 200


def test_se_tax_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/self-employment-tax-calculator' in xml
    assert 'href="/self-employment-tax-calculator"' in client.get('/1099-tax-calculator').get_data(as_text=True)


def test_mileage_rates_2026_sourced():
    m = json.load(open('data/rules_2026.json'))['standard_mileage_rate']
    assert m['business_jan_jun'] == 0.725 and m['business_jul_dec'] == 0.76
    assert m['source'] == 'https://www.irs.gov/tax-professionals/standard-mileage-rates'
    assert '76 cents/mile' in m['quotes'][0]['text']
    assert '72.5 cents' in m['quotes'][1]['text']


def test_old_single_miles_link_splits_half_and_half():
    # Old links send one yearly total: 10,000 -> 5,000 x 72.5c (3,625) + 5,000 x 76c (3,800)
    html = client.get('/uber-tax-calculator?earnings=60000&fees=15000'
                      '&miles=10000&expenses=500').get_data(as_text=True)
    assert '$3,625' in html and '$3,800' in html and '$7,425' in html
    assert 'split half before and half after July 1' in html
    # 60,000 - 15,000 - 7,425 - 500 = 37,075
    assert '$37,075' in html


def test_car_loan_worked_example_in_raw_html():
    html = client.get('/car-loan-interest-deduction-calculator').get_data(as_text=True)
    for s in ('$2,200', '$484.00', '$8,500 over', 'rounded up = 9', '$1,800',
              '$15,040.00', '$14,556.00', '$149,000', '$249,000'):
        assert s in html, s
    assert 'irs.gov/irb/2026-39_irb' in html and 'irs-pdf/p6126.pdf' in html
    assert 'rel="canonical" href="https://www.statestaxcalc.com/car-loan-interest-deduction-calculator"' in html
    assert html.count('<h1') == 1


def test_car_loan_custom_and_bad_input():
    html = client.get('/car-loan-interest-deduction-calculator?filing=married&wages=150000'
                      '&interest=12000').get_data(as_text=True)
    assert 'Your estimate' in html and 'no reduction' in html and '$10,000' in html
    assert client.get('/car-loan-interest-deduction-calculator?wages=abc&filing=zz').status_code == 200


def test_car_loan_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/car-loan-interest-deduction-calculator' in xml
    assert 'href="/car-loan-interest-deduction-calculator"' in client.get('/').get_data(as_text=True)
    assert 'href="/car-loan-interest-deduction-calculator"' in client.get('/no-tax-on-tips-calculator').get_data(as_text=True)


def test_overtime_pay_worked_example_in_raw_html():
    # $25/h, 40 + 10 h x 52: week $1,375.00, year $71,500; qualified 125 x 52 = 6,500.
    # Taxable 71,500 - 16,100 = 55,400 -> 6,900; minus 6,500 -> 48,900 -> 5,620; saves 1,280.
    html = client.get('/overtime-calculator').get_data(as_text=True)
    for s in ('$1,375.00', '$71,500', '$37.50', '$125.00', '$6,500.00', '$1,280.00',
              'taxed at 12%', 'flat 22%'):
        assert s in html, s
    assert 'dol.gov/agencies/whd/fact-sheets/23-flsa-overtime-pay' in html
    assert 'irs.gov/publications/p15' in html
    assert 'href="/no-tax-on-overtime-calculator?filing=single&amp;wages=71500&amp;rate=25&amp;hours=10&amp;weeks=52"' in html
    assert html.count('<h1') == 1


def test_overtime_pay_custom_and_bad_input():
    html = client.get('/overtime-calculator?rate=20&regular=40&overtime=5&double=4'
                      '&weeks=50&filing=married').get_data(as_text=True)
    assert 'Your estimate' in html and '$1,110.00' in html and '$55,500' in html
    assert client.get('/overtime-calculator?rate=abc&filing=zz').status_code == 200


def test_overtime_pay_linked_and_in_sitemap():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert 'https://www.statestaxcalc.com/overtime-calculator' in xml
    assert 'href="/overtime-calculator"' in client.get('/no-tax-on-overtime-calculator').get_data(as_text=True)


def test_withdrawal_worked_example_in_raw_html():
    # Single, $60,000 wages: taxable 43,900 -> 1,240 + 31,500 x 12% = 5,020.
    # + $20,000: taxable 63,900 -> 5,800 + 13,500 x 22% = 8,770. Extra 3,750.
    # 10% = 2,000. Total 5,750 (28.8%); keep 14,250; withheld 20% = 4,000; owed 1,750.
    html = client.get('/401k-withdrawal-tax-calculator').get_data(as_text=True)
    for s in ('$5,020.00', '$8,770.00', '$3,750.00', '$2,000.00', '$5,750.00',
              '$14,250.00', '28.8%', '$4,000.00', '$1,750.00', 'Still owed when you file'):
        assert s in html, s
    assert 'irs.gov/taxtopics/tc558' in html and 'irs.gov/taxtopics/tc413' in html
    assert html.count('<h1') == 1


def test_withdrawal_age55_exception_and_ira():
    q = '/401k-withdrawal-tax-calculator?filing=single&wages=60000&amount=20000&age=56'
    html = client.get(q + '&account=plan&separated=1').get_data(as_text=True)
    assert 'left this employer in or after the year you turned 55' in html
    assert '$3,750.00' in html and '$0.00' in html
    html = client.get(q + '&account=ira&separated=1').get_data(as_text=True)
    # IRA: 10% still applies; withholding 10% = 2,000; total 5,750 -> owed 3,750
    assert '$5,750.00' in html and '$2,000.00' in html
    assert client.get('/401k-withdrawal-tax-calculator?amount=x&age=y&filing=z').status_code == 200


def test_withdrawal_senior_deduction_interaction():
    # Age 67, single, no wages, $100,000 IRA withdrawal: senior deduction 6,000
    # cut by 6% x (100,000 - 75,000) = 1,500 -> 4,500 (lost 1,500 vs. no withdrawal).
    html = client.get('/401k-withdrawal-tax-calculator?filing=single&wages=0&amount=100000'
                      '&age=67&account=ira').get_data(as_text=True)
    assert 'senior deduction by $1,500.00' in html
    assert 'https://www.statestaxcalc.com/401k-withdrawal-tax-calculator' in client.get('/sitemap.xml').get_data(as_text=True)


def test_texas_paycheck_worked_example_in_raw_html():
    html = client.get('/paycheck-calculator/texas').get_data(as_text=True)
    # $60,000 / 26 = 2,307.69; withholding 193.08 (test_paycheck.py);
    # SS 143.08, Medicare 33.46 -> take-home 1,938.07
    for s in ('$2,307.69', '$193.08', '$143.08', '$33.46', '$1,938.07', '$51,399.94'):
        assert s in html
    assert 'The legislature may not impose a tax on the net incomes of individuals' in html
    assert html.count('<h1') == 1
    for link in ('/overtime-calculator', '/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator'):
        assert f'href="{link}"' in html


def test_florida_paycheck_hourly_overtime_example():
    html = client.get('/paycheck-calculator/florida').get_data(as_text=True)
    # $22 x 40 = 880 + 4 h x 33 = 132 -> 1,012 a week; x 52 / 26 = 2,024.00
    # 52,624 - 8,600 = 44,024; 1,240 + 24,124 x 12% = 4,134.88 / 26 = 159.03
    # SS 2,024 x 6.2% = 125.49; Medicare x 1.45% = 29.35 -> 1,710.13
    for s in ('$2,024.00', '$159.03', '$125.49', '$29.35', '$1,710.13'):
        assert s in html
    assert 'Florida does not impose a personal income tax' in html


def test_paycheck_custom_input_and_404s():
    # MFJ semimonthly $260k, 401(k) 500, health 100, Step 3 2,000, Step 4(c) 10:
    # 10,233.33 x 24 = 245,599.92 - 12,900 = 232,699.92 -> 35,932 + 1,999.92 x 24%
    # = 36,411.98 / 24 = 1,517.17 - 83.33 + 10 = 1,443.83; SS 665.47; Med 155.63
    # net 10,833.33 - 1,443.83 - 665.47 - 155.63 - 500 - 100 = 7,968.40
    html = client.get('/paycheck-calculator/texas?pay_type=salary&salary=260000&frequency=semimonthly'
                      '&filing=married&k401=500&health=100&step3=2000&step4c=10').get_data(as_text=True)
    assert '$1,443.83' in html and '$7,968.40' in html
    assert 'Social Security wage base' in html  # 260k is over $184,500
    assert client.get('/paycheck-calculator/colorado').status_code == 404
    assert client.get('/paycheck-calculator/idaho').status_code == 404


def test_paycheck_pages_in_sitemap_and_calculators():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert '/paycheck-calculator/texas' in xml and '/paycheck-calculator/florida' in xml
    html = client.get('/all-calculators').get_data(as_text=True)
    assert '/paycheck-calculator/texas' in html


@pytest.mark.parametrize('slug,amounts,quote', [
    # $18 x 40 = 720 + 6 x 27 = 162 -> 882/wk; 45,864 - 8,600 = 37,264;
    # 1,240 + 17,364 x 12% = 3,323.68 / 52 = 63.92; SS 54.68; Med 12.79 -> 750.61
    ('nevada', ('$882.00', '$63.92', '$54.68', '$12.79', '$750.61'),
     'The State of Nevada does not impose a state income tax on individuals'),
    # $48,000 / 24 = 2,000; 48,000 - 12,900 = 35,100; (35,100 - 19,300) x 10% = 1,580 / 24
    # = 65.83; SS 124.00; Med 29.00 -> 1,781.17
    ('tennessee', ('$2,000.00', '$65.83', '$124.00', '$29.00', '$1,781.17'),
     'Tennessee has no state income tax on earned income'),
    # $75,000 / 26 = 2,884.62; - 150 401(k) = 2,734.62 x 26 = 71,100.12 - 8,600 = 62,500.12;
    # 5,800 + 4,600.12 x 22% = 6,812.03 / 26 = 262.00; SS 178.85; Med 41.83 -> 2,251.94
    ('new-hampshire', ('$2,884.62', '$262.00', '$178.85', '$41.83', '$2,251.94'),
     "does not have an income tax on an individual's reported W-2 wages"),
    # $66,000 / 12 = 5,500; 66,000 - 8,600 = 57,400; HOH 1,770 + 24,150 x 12% = 4,668 / 12
    # = 389.00; SS 341.00; Med 79.75 -> 4,690.25
    ('wyoming', ('$5,500.00', '$389.00', '$341.00', '$79.75', '$4,690.25'),
     'Individual Income Tax 0%'),
])
def test_no_tax_state_paycheck_pages(slug, amounts, quote):
    html = client.get(f'/paycheck-calculator/{slug}').get_data(as_text=True)
    for a in amounts:
        assert a in html, (slug, a)
    assert quote.replace("'", '&#39;') in html or quote in html
    assert 'state payroll program paid by employees' in html
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert f'/paycheck-calculator/{slug}<' in xml


def test_paycheck_hub_lists_every_state_page():
    html = client.get('/paycheck-calculator').get_data(as_text=True)
    for slug in ('texas', 'florida', 'nevada', 'tennessee', 'new-hampshire', 'wyoming'):
        assert f'href="/paycheck-calculator/{slug}"' in html
    assert '$1,938.07' in html and '$4,690.25' in html
    assert '/paycheck-calculator</loc>' in client.get('/sitemap.xml').get_data(as_text=True)
    assert client.get('/paycheck-calculator/idaho').status_code == 404  # unverified income-tax state


def test_washington_paycheck_premiums_hand_checked():
    # $78,000 biweekly single: gross $3,000.00. PFML 3000 x 1.13% x 71.43% = 24.2148 -> $24.21;
    # WA Cares 3000 x 0.58% = $17.40. Net = 3000 - 320.38 fed - 186.00 SS - 43.50 Medicare - 24.21 - 17.40.
    html = client.get('/paycheck-calculator/washington').get_data(as_text=True)
    assert '−$24.21' in html and '−$17.40' in html
    assert 'id="net">$2,408.51<' in html
    assert 'paidleave.wa.gov/estimate-your-paid-leave-payments' in html
    assert 'wacaresfund.wa.gov/employers' in html
    assert 'employees will pay 71.43%' in html
    # exemption checkbox removes WA Cares
    html = client.get('/paycheck-calculator/washington?pay_type=salary&salary=78000&frequency=biweekly'
                      '&filing=single&wacares_exempt=1').get_data(as_text=True)
    assert '−$17.40' not in html and 'id="net">$2,425.91<' in html


def test_alaska_paycheck_ui_hand_checked_and_cap():
    # $25/h x 40 h x 52 / 26 = $2,000 biweekly; 0.5% = $10.00
    html = client.get('/paycheck-calculator/alaska').get_data(as_text=True)
    assert '−$10.00' in html and 'id="net">$1,760.85<' in html
    assert 'labor.alaska.gov/estax/2026-experience-rates.html' in html
    # $80,000 a year: capped at $54,200 x 0.5% = $271.00 (Alaska DOL "Employee Total")
    html = client.get('/paycheck-calculator/alaska?pay_type=salary&salary=80000&frequency=monthly'
                      '&filing=single').get_data(as_text=True)
    assert '$271.00 for the year' in html


def test_wa_ak_in_hub_and_sitemap_and_no_premiums_elsewhere():
    hub = client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/washington' in hub and '/paycheck-calculator/alaska' in hub
    sm = client.get('/sitemap.xml').get_data(as_text=True)
    assert '/paycheck-calculator/washington<' in sm and '/paycheck-calculator/alaska<' in sm
    tx = client.get('/paycheck-calculator/texas').get_data(as_text=True)
    assert 'id="net">$1,938.07<' in tx and 'payroll premiums: what the state takes' not in tx


def test_child_tax_credit_example_in_raw_html():
    # MFJ $55,000, 2 kids: tax = (55,000 - 32,200) x 10% = $2,280; credit 2 x 2,200 = 4,400;
    # 2,280 cuts tax, refundable = min(2,120 left, 2 x 1,700, 15% x 52,500 = 7,875) = 2,120.
    html = client.get('/child-tax-credit-calculator').get_data(as_text=True)
    assert html.count('<h1') == 1
    assert 'id="ctc_total">$4,400<' in html and 'id="ctc_refundable">$2,120<' in html
    assert '$2,280' in html and '$7,875' in html
    assert 'rel="canonical" href="https://www.statestaxcalc.com/child-tax-credit-calculator"' in html
    assert 'the maximum amount of the credit allowed under § 24(a) is $2,200' in html
    assert 'may be refundable is $1,700' in html
    assert '/child-tax-credit-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_child_tax_credit_phaseout_rounds_up():
    # MFJ $430,500, 2 kids: 30,500 over $400,000 -> 31 x $50 = $1,550 off -> $2,850, all against tax.
    html = client.get('/child-tax-credit-calculator?filing=married&wages=430500&children=2&others=0').get_data(as_text=True)
    assert '−$1,550' in html and 'id="ctc_total">$2,850<' in html and 'id="ctc_refundable">$0<' in html


def test_child_tax_credit_low_earner_refundable_cap():
    # HOH $18,000, 1 child: no tax (std ded $24,150); refundable = min(2,200, 1,700, 15% x 15,500 = 2,325) = 1,700.
    html = client.get('/child-tax-credit-calculator?filing=hoh&wages=18000&children=1&others=0').get_data(as_text=True)
    assert 'id="ctc_total">$1,700<' in html and '$500 of the credit goes unused' in html
    # very low earner: 15% x (6,000 - 2,500) = $525
    html = client.get('/child-tax-credit-calculator?filing=single&wages=6000&children=1').get_data(as_text=True)
    assert 'id="ctc_refundable">$525<' in html


def test_child_tax_credit_engine_other_dependents_not_refundable():
    import taxcalc
    c = taxcalc.child_tax_credit('single', 10000, 0, 2, earned_income=10000, tax_before_credits=0)
    assert c['allowed'] == 1000 and c['refundable'] == 0 and c['total'] == 0


def test_overtime_and_tips_title_h1_tuning():
    import re
    for url, title, extra in [
        ('/no-tax-on-overtime-calculator',
         'No Tax on Overtime Calculator (2026): Overtime Tax Calculator', 'Overtime Tax Calculator'),
        ('/no-tax-on-tips-calculator',
         'No Tax on Tips Calculator (2026): Tip Tax Calculator', 'Tip Tax Calculator')]:
        html = client.get(url).get_data(as_text=True)
        assert f'<title>{title}</title>' in re.sub(r'<title>\s*', '<title>', html).replace('\n</title>', '</title>')
        assert html.count('<h1') == 1
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S).group(1)
        assert h1.startswith('No Tax on')  # primary phrase stays first
        # secondary phrase: the intro sentence right under the H1 (overtime design 2026-12-11, tips 2026-12-12 c)
        intro = html.split('</h1>', 1)[1][:400]
        assert extra in h1 or extra.lower() in intro.lower()


def test_tips_page_cites_final_regulations():
    import json
    fr = json.load(open('data/rules_2026.json'))['no_tax_on_tips']['final_regs']
    assert fr['status'] == 'final' and fr['url'].startswith('https://www.govinfo.gov/')
    html = client.get('/no-tax-on-tips-calculator').get_data(as_text=True)
    assert 'id="who-qualifies"' in html
    assert 'T.D. 10044' in html and 'IR-2026-49' in html
    assert 'service charges unless the customer has an option to disregard or modify' in html
    assert 'Form 4137' in html


def test_overtime_faq_section():
    html = client.get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    for anchor in ('when-does-it-start', 'who-qualifies', 'income-limit', 'how-to-claim', 'example'):
        assert f'id="{anchor}"' in html
    assert 'tax years 2025 through 2028' in html
    assert 'taxable year beginning after December 31, 2028' in html
    assert '$150,000' in html and '$300,000' in html
    # $150,000 + $12,500 * 1000 / $100 = $275,000 single; joint $300,000 + $250,000
    assert 'is gone at $275,000 ($550,000 joint)' in html
    # Example: $160,000 MAGI, $8,000 premium -> 10 steps x $100 = $1,000 cut -> $7,000; x 24% = $1,680
    assert '10 full $1,000 steps' in html
    assert '<strong>$7,000</strong>' in html and '<strong>$1,680</strong>' in html


def test_overtime_hourly_mode_and_w2_section():
    # Hourly mode: $30/h x 0.5 x 10 h x 1 week = $150 qualified overtime
    html = client.get('/no-tax-on-overtime-calculator?filing=single&wages=50000'
                      '&rate=30&hours=10&weeks=1').get_data(as_text=True)
    assert '× 0.5 × 10.0 hrs × 1 wks = $150<' in html
    html = client.get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    assert 'id="w2"' in html and 'box 12, code TT' in html
    assert 'only the "half" portion' in html.replace('&#34;', '"').replace('&quot;', '"')


def test_state_conformity_section_on_overtime_and_tips():
    """Only sourced states listed; CA row says taxed, with the FTB quote and URL."""
    from app import app as _app
    c = _app.test_client()
    for url, word in [('/no-tax-on-overtime-calculator', 'overtime'),
                      ('/no-tax-on-tips-calculator', 'tips')]:
        html = c.get(url).get_data(as_text=True)
        assert f'Does my state tax {word}?' in html
        row = html[html.index('data-conf-state="california"'):]
        row = row[:row.index('</tr>')]
        assert 'Taxed. California does not follow' in row
        assert 'California does not conform to the deduction' in row
        assert 'ftb.ca.gov/about-ftb/data-reports-plans/Summary-of-Federal-Income-Tax-Changes' in row
        assert 'data-conf-state="michigan"' in html and 'data-conf-state="new-york"' in html
        assert '>Texas</a>' in html
        # unsourced states are not listed
        assert 'data-conf-state="ohio"' not in html
    tips = c.get('/no-tax-on-tips-calculator').get_data(as_text=True)
    ny = tips[tips.index('data-conf-state="new-york"'):]
    assert 'up to $25,000' in ny[:ny.index('</tr>')]
    ot = c.get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    ny = ot[ot.index('data-conf-state="new-york"'):]
    assert 'S3914' in ny[:ny.index('</tr>')] and 'overtime pay is not taxed by the state' in ot


def test_senior_phaseout_table_expiration_and_couple_example():
    """Zero point single = 75,000 + 6,000 / 0.06 = 175,000; joint = 250,000.
    Couple: 160,000 other + 85% x 40,000 SS = 194,000 MAGI; 44,000 x 6% = 2,640;
    6,000 - 2,640 = 3,360 each -> 6,720; 22% bracket -> 1,478.40 saved."""
    from app import app as _app
    import taxcalc
    assert taxcalc.senior_deduction_per_person(175000, 'single') == 0
    assert taxcalc.senior_deduction_per_person(174999, 'single') > 0
    assert taxcalc.senior_deduction_per_person(100000, 'single') == 4500
    html = _app.test_client().get('/senior-tax-deduction-calculator').get_data(as_text=True)
    zero = html[html.index('data-zero-row'):]
    zero = zero[:zero.index('</tr>')]
    assert '$175,000 or more' in zero and '$250,000 or more' in zero
    assert '<strong>At what income does it hit $0?</strong> $175,000' in html
    assert 'id="expiration"' in html and 'before January 1, 2029' in html
    assert 'enhanced deduction for seniors' in html
    ex = html[html.index('id="both-spouses-example"'):]
    ex = ex[:ex.index('</ol>')]
    assert '$194,000' in ex and '$3,360' in ex and '$6,720' in ex and '$1,478' in ex


def test_doordash_take_out_taxes_section():
    html = client.get('/doordash-tax-calculator').get_data(as_text=True)
    assert 'id="does-doordash-take-out-taxes"' in html
    assert 'DoorDash does not automatically withhold taxes from independent contractors.' in html
    assert 'paid you $2,000 or more in 2026' in html and 'it was $600 through 2025' in html
    assert 'href="/1099-threshold-2026"' in html and 'href="/underpayment-penalty-calculator"' in html


def test_state_title_has_postal_code_and_meta_example():
    import re
    html = client.get('/tax-calculator/pennsylvania').get_data(as_text=True)
    title = re.search(r'<title>\s*(.*?)\s*</title>', html, re.S).group(1)
    assert title == 'Pennsylvania (PA) Income Tax Calculator 2026 | StatesTaxCalc'
    meta = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
    # Example $150,000 married: PA tax = 3.07% x 150,000 = $4,605 (no deduction/exemption).
    assert '(PA)' in meta and '$150,000 married' in meta and '$4,605 Pennsylvania tax' in meta
    from app import STATES, STATE_ABBR
    assert len(STATE_ABBR) == len(STATES)
    titles = {re.search(r'<title>\s*(.*?)\s*</title>', client.get(f"/tax-calculator/{s['slug']}").get_data(as_text=True), re.S).group(1) for s in STATES}
    assert len(titles) == len(STATES)


def test_illinois_blog_post_is_a_guide_not_a_calculator():
    # Backlog: Illinois cannibalization. The post keeps its URL, drops "calculator"
    # from its title, links the state page, and every number matches the engine.
    import app as _app, taxcalc as _tc
    html = client.get('/blog/illinois-tax-calculator-2026').get_data(as_text=True)
    title = html[html.index('<title>') + 7:html.index('</title>')]
    assert 'calculator' not in title.lower()
    h1 = html[html.index('<h1'):html.index('</h1>')]
    assert 'calculator' not in h1.lower()
    assert 'href="/tax-calculator/illinois"' in html
    il = next(s for s in _app.STATES if s['slug'] == 'illinois')
    for inc in (60000, 120000, 200000, 350000, 600000):
        row = f"<td>${inc:,}</td>"
        assert row in html
        single = _tc.calculate(inc, 'single', state=il)['state_tax']
        joint = _tc.calculate(inc, 'married', state=il)['state_tax']
        cells = html[html.index(row):].split('</tr>')[0]
        assert f"${single:,.0f}" in cells and f"${joint:,.0f}" in cells, inc
    assert round((120000 - 2 * 2925) * 0.0495) == 5650


def test_blog_posts_1_to_10_numbers_come_from_the_engine():
    # Blog audit 2026-12-10 c: posts 1-10 are rendered with live numbers
    # (app.blog_helpers); unverified states raise, so a post can't show one.
    import app as _app, taxcalc as _tc
    from data.blog_posts import blogs
    for post in blogs[:10]:
        assert post.get('live') is True, post['slug']
        html = client.get('/blog/' + post['slug']).get_data(as_text=True)
        assert '{{' not in html and '{%' not in html, post['slug']
        for fake in ('Real Family', 'Real Stories', 'Case Study', 'Real Retiree', 'Real Escape'):
            assert fake not in html, (post['slug'], fake)
    by = {s['slug']: s for s in _app.STATES}
    ca = _tc.calculate(150000, 'married', state=by['california'])
    html = client.get('/blog/california-vs-texas-taxes-2026').get_data(as_text=True)
    assert f"<td>$150,000</td>\n<td>${ca['state_tax']:,.0f}</td>\n<td>$0</td>" in html
    ex = _tc.calculate(0, 'married', state=by['florida'], seniors=2, other_income=50000, ss_benefits=40000)
    assert round(ex['federal_income_tax']) == 3176  # hand-checked: (78,100 - 35,500 - 12,000) -> 2,480 + 696
    html = client.get('/blog/best-states-for-retirees-2026').get_data(as_text=True)
    assert '<td>$3,176</td>' in html and '<td>$28,100</td>' in html
    import pytest as _pt
    with _pt.raises(ValueError):
        _app.blog_helpers()['calc']('idaho', 100000, 'single')


def test_blog_posts_11_to_20_numbers_come_from_the_engine():
    # Blog audit posts 11-20 (2026-12-10 c). Illinois (post 12) has its own test.
    import app as _app
    from data.blog_posts import blogs
    by = {s['slug']: s for s in _app.STATES}
    for post in blogs[10:20]:
        if post['slug'] == 'illinois-tax-calculator-2026':
            continue
        assert post.get('live') is True, post['slug']
        html = client.get('/blog/' + post['slug']).get_data(as_text=True)
        assert '{{' not in html and '{%' not in html, post['slug']
        for fake in ('Real Family', 'Real Stories', 'Case Study', 'Real Washington', 'Real Family Timeline', 'Real Retiree'):
            assert fake not in html, (post['slug'], fake)
    # PA flat 3.07%, no deduction: $140,000 x 3.07% = $4,298 (hand-checked).
    html = client.get('/blog/florida-vs-pennsylvania-taxes-2026').get_data(as_text=True)
    assert '<td>$140,000</td>\n<td>$4,298</td>\n<td>$0</td>' in html
    # New York verified 2026-12-10 d: the NY post shows engine numbers.
    import taxcalc as _tc
    html = client.get('/blog/new-york-taxes-2026').get_data(as_text=True)
    ny = _tc.calculate(150000, 'single', state=by['new-york'])['state_tax']
    assert round(ny, 2) == 8291.2  # hand-checked in tests/test_state_tax.py
    assert '<td>$150,000</td>\n<td>$8,291</td>' in html


def test_1099_with_deductions_section_numbers_and_sources():
    import app as appmod
    import taxcalc
    html = appmod.app.test_client().get('/1099-tax-calculator').get_data(as_text=True)
    assert 'id="with-deductions"' in html
    ex = appmod._split_miles(dict(appmod.TEN99_EXAMPLE))
    _, with_s = appmod._gig_estimate(ex)
    _, without_s = appmod._gig_estimate(dict(ex, expenses=0.0, miles_h1=0.0, miles_h2=0.0))
    seg = html[html.index('id="with-deductions"'):]
    assert '${:,.0f}'.format(with_s['total']) in seg
    assert '${:,.0f}'.format(without_s['total']) in seg
    assert without_s['total'] > with_s['total']
    assert 'https://www.irs.gov/publications/p334' in seg
    be = taxcalc.RULES['business_expenses']
    assert be['source'] == 'https://www.irs.gov/publications/p334' and be['verified']
    for q in be['quotes']:
        assert q['text'] and q['where']


def test_1099_california_adds_state_tax():
    import json as _json
    import taxcalc as _tc
    html = client.get('/1099-tax-calculator/california').get_data(as_text=True)
    assert 'rel="canonical" href="https://www.statestaxcalc.com/1099-tax-calculator/california"' in html
    assert '<h1 class="fw-bold text-white">California 1099 Tax Calculator (2026)</h1>' in html
    # Example: $52,000 profit -> federal AGI $48,326.32; - $5,900 = $42,426.32;
    # California tax after the $158 credit = engine result; total = federal + CA.
    ca = next(s for s in _json.load(open('data/states.json'))['states'] if s['slug'] == 'california')
    st = _tc.state_income_tax(48326.32, 'single', ca)
    assert st['taxable'] == 42426.32 and st['credits'] == 158
    assert '$42,426.32' in html and '${:,.2f}'.format(round(st['tax'], 2)) in html
    fed = _tc.calculate(52000, 'single', is_1099=True)
    total = round(fed['payroll']['total'] + fed['federal_income_tax'], 2) + round(st['tax'], 2)
    assert '${:,.2f}'.format(round(total, 2)) in html and 'ftb.ca.gov' in html
    assert 'action="/1099-tax-calculator/california"' in html
    assert client.get('/1099-tax-calculator/texas').status_code == 404
    assert client.get('/1099-tax-calculator/idaho').status_code == 404
    assert '/1099-tax-calculator/california<' in client.get('/sitemap.xml').get_data(as_text=True)
    assert 'href="/1099-tax-calculator/california"' in client.get('/1099-tax-calculator').get_data(as_text=True)


def test_compare_pair_h1_and_single_not_included_line():
    # Design 2026-12-11 f: H1/title name both states; unverified note once.
    import re
    html = client.get('/compare/idaho-vs-utah').get_data(as_text=True)
    assert re.search(r'<h1[^>]*>Idaho vs Utah taxes \(2026\)</h1>', html)
    assert '<title>Idaho vs Utah Taxes (2026): Take-Home Pay</title>' in html
    assert html.count('tax: not included yet') + html.count('tax not included') <= 1
    assert 'Compare Tax Burdens' in client.get('/compare').get_data(as_text=True)


def test_compare_summary_shows_both_take_home_numbers_first():
    # Design 2026-12-12 e: both take-home numbers above the salary box; the
    # gap line only when both states' tax is verified.
    import re
    from app import STATES, compare_rows, state_is_verified
    html = client.get('/compare/idaho-vs-utah').get_data(as_text=True)
    assert html.index('id="compare_summary"') < html.index('id="compareIncome"')
    by = {s['slug']: s for s in STATES}
    for row in compare_rows([by['idaho'], by['utah']]):
        assert '${:,.0f}'.format(row['r']['take_home']) in html.split('id="compareIncome"')[0]
    # Idaho unverified -> no "keeps $X more" claim
    if not state_is_verified(by['idaho']):
        assert 'keeps $' not in html and 'gap is not shown' in html
    ver = [s for s in STATES if state_is_verified(s)][:2]
    h2 = client.get('/compare/%s-vs-%s' % (ver[0]['slug'], ver[1]['slug'])).get_data(as_text=True)
    rows = compare_rows(ver)
    d = abs(rows[0]['r']['take_home'] - rows[1]['r']['take_home'])
    if d >= 1:
        assert 'keeps ${:,.0f} more a year.'.format(d) in h2


def test_schedule_1a_page_shows_newest_draft_check():
    """R84 (2026-12-14): newest IRS draft listing (posted 2026-09-04) and read date shown."""
    import json, os
    from app import app
    r = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'rules_2026.json')))
    f = r['schedule_1a']
    assert f['status'] == 'draft' and f['draft_posted'] == '2026-09-04' and f['read'] == '2026-12-14'
    assert f['magi_from_form_1040_line'] == '11b' and f['to_form_1040_line'] == '13a'
    assert 'line 13' in r['no_tax_on_tips']['rounding']
    html = app.test_client().get('/schedule-1-a').get_data(as_text=True)
    assert 'posted 2026-09-04' in html and 'checked 2026-12-14' in html


def test_form_1040_line_numbers_match_2026_draft():
    """R85 (2026-12-14): every 'Form 1040 line N' printed on a 2026 page is a line on
    the draft 2026 Form 1040 (rules_2026.json form_1040_2026); prior-year (2025) refs
    must say 2025."""
    import json, os, re
    from app import app
    r = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'rules_2026.json')))
    f = r['form_1040_2026']
    known = set(f['lines']) | set(f['lines_by_number_only'])
    c = app.test_client()
    pages = ['/schedule-1-a', '/savers-match-calculator', '/roth-conversion-tax-calculator',
             '/kiddie-tax-calculator', '/social-security-tax-calculator',
             '/quarterly-estimated-tax-calculator', '/underpayment-penalty-calculator',
             '/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator']
    seen = 0
    for path in pages:
        resp = c.get(path)
        assert resp.status_code == 200, path
        html = resp.get_data(as_text=True)
        for m in re.finditer(r'(2025\)?,? ?)?Form 1040(?: \(2025\))?,? line (\d+[a-z]?)', html):
            ctx = html[max(0, m.start() - 12):m.end()]
            if '2025' in ctx:
                continue
            seen += 1
            assert m.group(2) in known, (path, m.group(0))
    assert seen >= 5
    assert r['schedule_1a']['magi_from_form_1040_line'] in f['lines']
    assert r['schedule_1a']['to_form_1040_line'] in f['lines']


def test_senior_standard_deduction_answer_box():
    """R88 (2026-12-14): each total = sourced standard deduction + 63(f) extra + $6,000 per senior."""
    import json, os, re
    from app import app
    d = os.path.join(os.path.dirname(__file__), '..', 'data')
    r26 = json.load(open(os.path.join(d, 'rules_2026.json')))
    r27 = json.load(open(os.path.join(d, 'rules_2027.json')))
    sen = r26['senior_deduction']['amount_per_person']
    a26 = r26['additional_standard_deduction_65']['per_person']
    a27 = r27['additional_standard_deduction_65']
    s26, s27 = r26['standard_deduction'], r27['standard_deduction']
    want = [s26['single'] + a26['single'] + sen, s27['single'] + a27['unmarried'] + sen,
            s26['hoh'] + a26['hoh'] + sen, s27['hoh'] + a27['unmarried'] + sen,
            s26['married'] + a26['married'] + sen, s27['married'] + a27['married'] + sen,
            s26['married'] + 2 * a26['married'] + 2 * sen, s27['married'] + 2 * a27['married'] + 2 * sen]
    assert want[:2] == [24150, 24700] and want[6] == 47500
    html = app.test_client().get('/senior-tax-deduction-calculator').get_data(as_text=True)
    box = html.split('id="senior-std-answer"', 1)[1].split('</section>', 1)[0]
    got = [int(x) for x in re.findall(r'data-total="(\d+)"', box)]
    assert got == want
    assert html.index('id="senior-std-answer"') < html.index('The 2026 senior deduction rules')
