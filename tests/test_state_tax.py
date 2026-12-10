"""State tax on state taxable income (backlog T8). Hand-checked values.
Rates/deductions/exemptions come from data/states.json, which cites the
state's own revenue department or statute for each number."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taxcalc import calculate, state_income_tax  # noqa: E402
from app import app, state_is_verified  # noqa: E402

with open('data/states.json') as f:
    STATES = {s['slug']: s for s in json.load(f)['states']}

client = app.test_client()


def test_every_verified_state_cites_sources():
    for slug, s in STATES.items():
        if state_is_verified(s):
            assert s['source'].startswith('https://'), slug
            assert s.get('tax_year') == 2026, slug
            assert s.get('sources'), slug
            for src in s['sources']:
                assert src['url'].startswith('https://') and src['quote'], slug


def test_illinois_exemption_and_cutoff():
    il = STATES['illinois']
    # 80,000 - 2,925 = 77,075 x 4.95% = 3,815.21
    assert calculate(80000, 'single', state=il)['state_tax'] == 3815.21
    # Joint: two exemptions. 150,000 - 5,850 = 144,150 x 4.95% = 7,135.425
    assert abs(state_income_tax(150000, 'married', il)['tax'] - 7135.425) < 1e-6
    # At the limit the exemption is still allowed; above it, none.
    assert abs(state_income_tax(250000, 'single', il)['tax'] - 247075 * 0.0495) < 1e-6
    assert abs(state_income_tax(250001, 'single', il)['tax'] - 250001 * 0.0495) < 1e-6
    assert state_income_tax(600000, 'married', il)['exemptions'] == 0


def test_north_carolina_standard_deduction():
    nc = STATES['north-carolina']
    # 150,000 - 25,500 = 124,500 x 3.99% = 4,967.55
    assert calculate(150000, 'married', state=nc)['state_tax'] == 4967.55
    # 60,000 - 19,125 = 40,875 x 3.99% = 1,630.9125
    assert abs(state_income_tax(60000, 'hoh', nc)['tax'] - 1630.9125) < 1e-6
    # Income below the deduction: no tax, never negative.
    assert state_income_tax(10000, 'single', nc)['tax'] == 0


def test_michigan_exemption():
    mi = STATES['michigan']
    # 50,000 - 5,900 = 44,100 x 4.25% = 1,874.25
    assert calculate(50000, 'single', state=mi)['state_tax'] == 1874.25
    # 150,000 - 11,800 = 138,200 x 4.25% = 5,873.50
    assert calculate(150000, 'married', state=mi)['state_tax'] == 5873.50


def test_pennsylvania_no_deduction():
    pa = STATES['pennsylvania']
    # 50,000 x 3.07% = 1,535
    assert calculate(50000, 'single', state=pa)['state_tax'] == 1535.00


def test_state_page_renders_sourced_state_math():
    html = client.get('/tax-calculator/north-carolina').get_data(as_text=True)
    # Page example: MFJ 150,000 -> NC 4,967.55; take-home 123,185 - 4,967.55
    assert '$4,968' in html and '$124,500' in html and '$25,500' in html
    assert '$118,217' in html
    assert 'ncleg.gov' in html and 'checked 2026-12-05' in html
    assert 'North Carolina tax not included' not in html


def test_calculate_returns_state_detail_for_verified_state():
    d = client.post('/calculate', json={'income': 80000, 'filing_status': 'single',
                                        'state_slug': 'illinois'}).get_json()
    assert d['state_verified'] is True
    assert d['state_tax'] == 3815.21
    assert d['state_detail']['exemptions'] == 2925
    assert abs(d['take_home'] - (80000 - d['federal_tax'] - d['fica_tax'] - 3815.21)) < 0.01


NO_TAX = ('alaska', 'florida', 'nevada', 'new-hampshire', 'south-dakota',
          'tennessee', 'texas', 'washington', 'wyoming')


def test_no_income_tax_states_verified_and_zero():
    for slug in NO_TAX:
        s = STATES[slug]
        assert state_is_verified(s) and s['has_income_tax'] is False, slug
        assert calculate(90000, 'single', state=s)['state_tax'] == 0


def test_no_income_tax_state_page_shows_zero_with_source():
    html = client.get('/tax-calculator/nevada').get_data(as_text=True)
    assert 'Nevada has no state income tax on wages' in html
    assert 'tax.nv.gov' in html
    assert 'Nevada tax not included' not in html
    # MFJ 150,000: take-home = 150,000 - 15,340 federal - 11,475 FICA
    assert '$123,185' in html


def test_calculate_no_income_tax_state():
    d = client.post('/calculate', json={'income': 60000, 'filing_status': 'single',
                                        'state_slug': 'texas'}).get_json()
    assert d['state_verified'] is True and d['state_tax'] == 0
    assert abs(d['take_home'] - (60000 - d['federal_tax'] - d['fica_tax'])) < 0.01


def test_georgia_2026_flat_rate():
    ga = STATES['georgia']
    # 80,000 - 15,000 = 65,000 x 4.99% = 3,243.50
    assert calculate(80000, 'single', state=ga)['state_tax'] == 3243.50
    # 150,000 - 30,000 = 120,000 x 4.99% = 5,988
    assert calculate(150000, 'married', state=ga)['state_tax'] == 5988.00


def test_mississippi_zero_bracket_and_exemption_by_status():
    ms = STATES['mississippi']
    # 50,000 - 2,300 - 6,000 = 41,700; (41,700 - 10,000) x 4% = 1,268
    assert calculate(50000, 'single', state=ms)['state_tax'] == 1268.00
    # HOH: 50,000 - 3,400 - 8,000 = 38,600; 28,600 x 4% = 1,144
    assert calculate(50000, 'hoh', state=ms)['state_tax'] == 1144.00
    # Joint: 150,000 - 4,600 - 12,000 = 133,400; 123,400 x 4% = 4,936
    assert calculate(150000, 'married', state=ms)['state_tax'] == 4936.00
    assert state_income_tax(18000, 'single', ms)['tax'] == 0  # 9,700 taxable


def test_virginia_brackets():
    va = STATES['virginia']
    # 60,000 - 8,750 - 930 = 50,320; 720 + (50,320 - 17,000) x 5.75% = 2,635.90
    assert calculate(60000, 'single', state=va)['state_tax'] == 2635.90
    # Joint: 150,000 - 17,500 - 1,860 = 130,640; 720 + 113,640 x 5.75% = 7,254.30
    assert calculate(150000, 'married', state=va)['state_tax'] == 7254.30


def test_oklahoma_matches_official_rate_schedule():
    ok = STATES['oklahoma']
    # Official 2026 schedule: $4,060 plus 4.5% over $95,000 (single),
    # $3,845 plus 4.5% over $95,000 (joint / head of household). Edges are
    # rebuilt from the tax table, so check them against the schedule.
    from taxcalc import state_bracket_tax
    assert abs(state_bracket_tax(95000, ok['brackets']['single']) - 4060.25) < 1e-6
    assert abs(state_bracket_tax(95000, ok['brackets']['married']) - 3845.50) < 1e-6
    # Tax table row $4,900-4,950 single = $30 (midpoint 4,925 -> 28.75 + 0.875)
    assert round(state_bracket_tax(4925, ok['brackets']['single'])) == 30
    # 60,000 single: 60,000 - 6,350 - 1,000 = 52,650
    # 28.75 + 80.50 + (52,650 - 7,200) x 4.5% = 2,154.50
    assert calculate(60000, 'single', state=ok)['state_tax'] == 2154.50


def test_graduated_state_page_wording():
    html = client.get('/tax-calculator/virginia').get_data(as_text=True)
    assert 'taxed at the 2026 Virginia brackets (top rate 5.75%)' in html
    html = client.get('/tax-calculator/mississippi').get_data(as_text=True)
    assert 'personal exemption' in html and '$12,000' in html


def test_missouri_federal_tax_deduction_and_brackets():
    mo = STATES['missouri']
    from taxcalc import state_bracket_tax, state_federal_tax_deduction
    # Official 2026 table: "Over $9,436 $263 plus 4.7%" (table rounds to dollars)
    assert round(state_bracket_tax(9436, mo['brackets']['single'])) == 263
    rule = mo['federal_tax_deduction']
    assert state_federal_tax_deduction(25000, 'single', 1000, rule) == 350   # 35%
    assert state_federal_tax_deduction(25001, 'single', 1000, rule) == 250   # 25%
    assert state_federal_tax_deduction(125001, 'married', 20000, rule) == 0  # 0%
    assert state_federal_tax_deduction(20000, 'single', 20000, rule) == 5000  # cap
    # Single 80,000: federal tax 8,770; 15% = 1,315.50 deduction.
    # 80,000 - 16,100 - 1,315.50 = 62,584.50 taxable
    # 262.86 (to 9,436) + 53,148.50 x 4.7% = 2,760.84
    r = calculate(80000, 'single', state=mo)
    assert r['federal_income_tax'] == 8770.00
    assert r['state_detail']['federal_tax_deduction'] == 1315.50
    assert r['state_tax'] == 2760.84
    # Head of household gets the $1,400 exemption
    assert calculate(60000, 'hoh', state=mo)['state_detail']['exemptions'] == 1400


def test_missouri_page_shows_federal_tax_deduction():
    html = client.get('/tax-calculator/missouri').get_data(as_text=True)
    assert 'deduction for federal income tax paid' in html
    assert 'Kansas City and St. Louis' in html
    # MFJ 150,000: AGI over 125,000 -> 0% federal deduction; 117,800 taxable
    assert '$5,356' in html


def test_california_brackets_credit_and_surtax():
    ca = STATES['california']
    from taxcalc import state_bracket_tax
    # FTB 2026 schedule X: "75,197 | 384,109 | 3,310.88 + 9.30% ..."
    assert round(state_bracket_tax(75197, ca['brackets']['single']), 2) == 3310.88
    # Schedule Y top row base 149,350.54 (the extra 1% over $1M is on top of it)
    top = state_bracket_tax(1536426, ca['brackets']['married']) - 536426 * 0.01
    assert round(top, 2) == 149350.54
    # Single 80,000: 80,000 - 5,900 = 74,100 taxable
    # 2,054.96 (to 59,498) + 14,602 x 8% = 3,223.12; - 158 credit = 3,065.12
    r = calculate(80000, 'single', state=ca)
    assert r['state_detail']['tax_before_credits'] == 3223.12
    assert r['state_detail']['credits'] == 158
    assert r['state_tax'] == 3065.12
    # Joint credit is $316 total
    assert calculate(150000, 'married', state=ca)['state_detail']['credits'] == 316
    # Credit never makes tax negative: 15,000 - 5,900 = 9,100 x 1% = 91 < 158
    assert calculate(15000, 'single', state=ca)['state_tax'] == 0


def test_minnesota_brackets_and_deduction_phaseout():
    mn = STATES['minnesota']
    from taxcalc import state_std_deduction
    # Full deduction at or below $244,400
    assert state_std_deduction(244400, 'single', mn) == 15300
    # 300,000: cut 3% x 55,600 = 1,668 -> 13,632
    assert state_std_deduction(300000, 'single', mn) == 13632
    # 500,000 joint: 3% x 93,400 + 10% x 162,200 = 19,022; cap 80% x 30,600 = 24,480
    assert state_std_deduction(500000, 'married', mn) == 30600 - 19022
    # Very high income: capped at an 80% cut
    assert state_std_deduction(2000000, 'married', mn) == 30600 * 0.2
    # Single 80,000: 64,700 taxable; 1,782.085 + 31,390 x 6.8% = 3,916.605
    assert calculate(80000, 'single', state=mn)['state_tax'] == 3916.61
    # M1 schedule: "33,310 109,430 1,782.09 + 6.80%"
    assert round(calculate(48610, 'single', state=mn)['state_tax'], 2) == 1782.09


def test_california_page_shows_credit_math():
    html = client.get('/tax-calculator/california').get_data(as_text=True)
    assert 'personal exemption credit' in html and 'ftb.ca.gov' in html
    assert 'California tax not included' not in html
    # MFJ 150,000 page example: 138,200 taxable -> 5,646.24 - 316 = 5,330.24
    assert '$5,330' in html and '$316' in html


def test_minnesota_page_shows_phaseout_label():
    html = client.get('/tax-calculator/minnesota').get_data(as_text=True)
    assert 'smaller at higher incomes' in html and 'revenue.state.mn.us' in html
    assert '$7,413' in html  # MFJ 150,000: 119,400 taxable


def test_new_jersey_official_table_and_exemption():
    nj = STATES['new-jersey']
    from taxcalc import state_table_tax
    # Printed Table B rows use 1,154.50 / 2,775.00, so 75,000 joint -> 1,470.50
    assert state_table_tax(75000, nj['tax_table']['married']) == 75000 * 0.035 - 1154.5
    # Single 80,000: 80,000 - 1,000 = 79,000 x 6.37% - 2,126.25 = 2,906.05
    r = calculate(80000, 'single', state=nj)
    assert r['state_detail']['exemptions'] == 1000 and r['state_detail']['deduction'] == 0
    assert r['state_tax'] == 2906.05
    # Joint 150,000: 148,000 x 5.525% - 2,775 = 5,402
    assert calculate(150000, 'married', state=nj)['state_tax'] == 5402.00


def test_south_carolina_2026_deduction_and_rates():
    sc = STATES['south-carolina']
    from taxcalc import state_std_deduction
    assert state_std_deduction(40000, 'single', sc) == 15000
    # 15,000 x (1 - 10,000/55,000) = 12,272.73 -> rounded down to 12,270
    assert state_std_deduction(50000, 'single', sc) == 12270
    # 15,000 x (1 - 22,000/55,000) = 9,000 exactly (no float slip to 8,990)
    assert state_std_deduction(62000, 'single', sc) == 9000
    assert state_std_deduction(95000, 'single', sc) == 0
    assert state_std_deduction(60000, 'hoh', sc) == 22500
    assert state_std_deduction(190000, 'married', sc) == 0
    # Single 50,000: 37,730 x 5.21% - 966 = 999.73
    assert calculate(50000, 'single', state=sc)['state_tax'] == 999.73
    # Joint 150,000: 30,000 x (1 - 70,000/110,000) = 10,909.09 -> 10,900;
    # 139,100 x 5.21% - 966 = 6,281.11
    assert calculate(150000, 'married', state=sc)['state_tax'] == 6281.11
    # Under $30,000 taxable: 1.99%
    assert calculate(30000, 'single', state=sc)['state_tax'] == 298.50


def test_south_carolina_and_new_jersey_pages():
    html = client.get('/tax-calculator/south-carolina').get_data(as_text=True)
    assert 'South Carolina income adjusted deduction' in html and 'dor.sc.gov' in html
    assert '$6,281' in html
    html = client.get('/tax-calculator/new-jersey').get_data(as_text=True)
    assert 'personal exemption' in html and '$5,402' in html
    assert 'New Jersey tax not included' not in html


def test_kansas_brackets_deduction_and_exemptions():
    ks = STATES['kansas']
    # Single 80,000: 80,000 - 3,605 - 9,160 = 67,235
    # 1,196 + 44,235 x 5.58% = 3,664.31
    assert calculate(80000, 'single', state=ks)['state_tax'] == 3664.31
    # Joint 150,000: 150,000 - 8,240 - 18,320 = 123,440; 2,392 + 77,440 x 5.58%
    assert calculate(150000, 'married', state=ks)['state_tax'] == 6713.15
    # Head of household exemption includes the extra $2,320
    assert calculate(60000, 'hoh', state=ks)['state_detail']['exemptions'] == 11480


def test_west_virginia_2026_rates_and_low_income_exclusion():
    wv = STATES['west-virginia']
    from taxcalc import state_bracket_tax
    # SB 392: "$1,950.50 plus 4.58% of excess over $60,000"
    assert round(state_bracket_tax(60000, wv['brackets']['single']), 2) == 1950.50
    # Single 80,000: 78,000 taxable -> 1,950.50 + 18,000 x 4.58% = 2,774.90
    assert calculate(80000, 'single', state=wv)['state_tax'] == 2774.90
    # Joint: two $2,000 exemptions
    assert calculate(150000, 'married', state=wv)['state_tax'] == 5889.30
    # AGI of $10,000 or less: earned income excluded -> $0
    assert calculate(9000, 'single', state=wv)['state_tax'] == 0
    assert calculate(10001, 'single', state=wv)['state_tax'] > 0


def test_kansas_and_west_virginia_pages():
    html = client.get('/tax-calculator/kansas').get_data(as_text=True)
    assert 'ksrevisor.gov' in html and '$6,713' in html
    html = client.get('/tax-calculator/west-virginia').get_data(as_text=True)
    assert 'tax.wv.gov' in html and '$5,889' in html
    assert 'West Virginia tax not included' not in html


def test_new_mexico_brackets_use_federal_deduction():
    nm = STATES['new-mexico']
    from taxcalc import state_bracket_tax
    # HB 252: "Over $210,000 $9,748 plus 5.9%"; joint "Over $315,000 $14,624"
    assert round(state_bracket_tax(210000, nm['brackets']['single']), 2) == 9748
    assert round(state_bracket_tax(315000, nm['brackets']['married']), 2) == 14624
    # Head of household uses the joint schedule
    assert nm['brackets']['hoh'] == nm['brackets']['married']
    # Single 80,000: 63,900 taxable -> 1,165.50 + 30,400 x 4.7% = 2,594.30
    assert calculate(80000, 'single', state=nm)['state_tax'] == 2594.30
    # Joint 150,000: 117,800 taxable -> 4,089 + 17,800 x 4.9% = 4,961.20
    assert calculate(150000, 'married', state=nm)['state_tax'] == 4961.20


def test_dc_2026_own_standard_deduction():
    dc = STATES['district-of-columbia']
    from taxcalc import state_bracket_tax
    # OTR: "$91,525, plus 10.75% of the excess above $1,000,000"
    assert round(state_bracket_tax(1000000, dc['brackets']['single']), 2) == 91525
    # Single 80,000: 80,000 - 15,000 = 65,000 -> 3,500 + 5,000 x 8.5% = 3,925
    assert calculate(80000, 'single', state=dc)['state_tax'] == 3925.00
    # Joint 150,000: 120,000 taxable -> 3,500 + 60,000 x 8.5% = 8,600
    assert calculate(150000, 'married', state=dc)['state_tax'] == 8600.00
    assert calculate(60000, 'hoh', state=dc)['state_detail']['deduction'] == 22500


def test_new_mexico_and_dc_pages():
    html = client.get('/tax-calculator/new-mexico').get_data(as_text=True)
    assert 'nmlegis.gov' in html and '$4,961' in html
    html = client.get('/tax-calculator/district-of-columbia').get_data(as_text=True)
    assert 'otr.cfo.dc.gov' in html and '$8,600' in html
    assert 'not included yet' not in html.split('id="state_tax"')[1][:200]


def test_delaware_brackets_and_personal_credit():
    de = STATES['delaware']
    # 80,000 - 3,250 = 76,750. 0% to 2,000; 66 + 195 + 480 + 260 + 1,942.50
    # (to 60,000) + 16,750 x 6.6% = 1,105.50 -> 4,049 - 110 credit = 3,939
    r = calculate(80000, 'single', state=de)
    assert r['state_detail']['tax_before_credits'] == 4049.0
    assert r['state_tax'] == 3939.0
    # Joint 150,000 - 6,500 = 143,500: 2,943.50 + 83,500 x 6.6% = 8,454.50 - 220
    assert abs(state_income_tax(150000, 'married', de)['tax'] - 8234.5) < 1e-6
    # Taxable under $2,000: no tax, credit never makes it negative.
    assert state_income_tax(4000, 'single', de)['tax'] == 0


def test_hawaii_printed_brackets_and_exemption():
    hi = STATES['hawaii']
    # 80,000 - 8,000 - 1,144 = 70,856 -> $2,539 + 7.6% x 22,856 = 4,276.056
    assert abs(state_income_tax(80000, 'single', hi)['tax'] - 4276.056) < 1e-6
    # Joint 150,000 - 16,000 - 2,288 = 131,712 -> $5,078 + 7.6% x 35,712
    assert abs(state_income_tax(150000, 'married', hi)['tax'] - 7792.112) < 1e-6
    # Head of household top bracket: $38,949 + 11% over $487,500
    assert abs(state_income_tax(600000 + 12000 + 1144, 'hoh', hi)['tax']
               - (38949 + 0.11 * 112500)) < 1e-6


def test_rhode_island_stepped_phaseout():
    ri = STATES['rhode-island']
    # 80,000 - 11,200 - 5,250 = 63,550 x 3.75% = 2,383.125
    assert abs(state_income_tax(80000, 'single', ri)['tax'] - 2383.125) < 1e-6
    # At $261,000 nothing is cut yet.
    assert state_income_tax(261000, 'single', ri)['deduction'] == 11200
    # 270,000: 9,000 / 7,450 = 1.2 -> rounded up to 2 steps -> keep 60%.
    d = state_income_tax(270000, 'single', ri)
    assert abs(d['deduction'] - 6720) < 1e-6 and abs(d['exemptions'] - 3150) < 1e-6
    # 260,130 taxable: 3,076.875 + 4,959 + 73,680 x 5.99% = 12,449.307
    assert abs(d['tax'] - 12449.307) < 1e-6
    # Above $290,800: no deduction or exemption at all.
    d = state_income_tax(300000, 'married', ri)
    assert d['deduction'] == 0 and d['exemptions'] == 0
    assert abs(d['tax'] - 14837.52) < 1e-6


def test_north_dakota_starts_from_federal_taxable_income():
    nd = STATES['north-dakota']
    # 80,000 - 16,100 federal standard deduction = 63,900 federal taxable;
    # (63,900 - 49,575) x 1.95% = 279.3375
    r = calculate(80000, 'single', state=nd)
    assert r['taxable_income'] == 63900
    assert abs(r['state_detail']['taxable'] - 63900) < 1e-6
    assert r['state_tax'] == round(279.3375, 2)
    # Joint 150,000 - 32,200 = 117,800; (117,800 - 82,800) x 1.95% = 682.50
    assert calculate(150000, 'married', state=nd)['state_tax'] == 682.5
    # Federal overtime deduction carries over (ND-1 booklet): 58,900 taxable.
    r = calculate(80000, 'single', state=nd, overtime_premium=5000)
    assert r['state_tax'] == round((58900 - 49575) * 0.0195, 2)
    # Under the 0% band: no tax.
    assert calculate(40000, 'single', state=nd)['state_tax'] == 0


def test_montana_two_rates_on_federal_taxable_income():
    mt = STATES['montana']
    # 63,900: 47,500 x 4.7% = 2,232.50 + 16,400 x 5.65% = 926.60 -> 3,159.10
    assert calculate(80000, 'single', state=mt)['state_tax'] == 3159.1
    # Joint 117,800: 95,000 x 4.7% = 4,465 + 22,800 x 5.65% = 1,288.20
    assert calculate(150000, 'married', state=mt)['state_tax'] == 5753.2


def test_connecticut_exemption_credit_and_recapture():
    ct = STATES['connecticut']
    # Single 50,000: exemption gone (over 44,000). 200 + 40,000 x 4.5% = 2,000;
    # credit 10% (33,300-60,000) = 200 -> 1,800
    assert abs(state_income_tax(50000, 'single', ct)['tax'] - 1800) < 1e-6
    # Single 35,000: exemption 15,000 - 5 x 1,000 = 10,000 -> 25,000 taxable
    # -> 200 + 675 = 875, minus 10% credit = 787.50
    d = state_income_tax(35000, 'single', ct)
    assert d['exemptions'] == 10000 and abs(d['tax'] - 787.5) < 1e-6
    # Single 80,000: 3,650 bracket tax + 5 x $25 phase-out of the 2% rate
    # (23,500 over 56,500 rounds up to 5 steps) = 3,775; no credit over 64,500.
    d = state_income_tax(80000, 'single', ct)
    assert d['addbacks'] == 125 and abs(d['tax'] - 3775) < 1e-6
    # Joint 150,000: 6,750 + 500 (phase-out maxed) = 7,250
    assert abs(state_income_tax(150000, 'married', ct)['tax'] - 7250) < 1e-6
    # Single 250,000: 14,000 (statute base) + 250 + 250 + 10 x $90 = 15,400
    assert abs(state_income_tax(250000, 'single', ct)['tax'] - 15400) < 1e-6
    # Head of household 30,000: 19,000 exemption -> 11,000 x 2% = 220,
    # credit 35% (27,500-34,000) = 77 -> 143
    assert abs(state_income_tax(30000, 'hoh', ct)['tax'] - 143) < 1e-6
    # Recapture maxes match the CT-1040 Table D totals.
    big = state_income_tax(2000000, 'married', ct)
    assert big['addbacks'] == 500 + 6800


def test_kentucky_flat_rate_one_deduction_per_joint_return():
    ky = STATES['kentucky']
    assert state_is_verified(ky)
    # Single 80,000 - 3,360 = 76,640 x 3.5% = 2,682.40
    assert abs(state_income_tax(80000, 'single', ky)['tax'] - 2682.40) < 1e-6
    # Joint 150,000: one 3,360 deduction -> 146,640 x 3.5% = 5,132.40
    d = state_income_tax(150000, 'married', ky)
    assert d['deduction'] == 3360 and abs(d['tax'] - 5132.40) < 1e-6
    # Income below the deduction -> 0
    assert state_income_tax(3000, 'single', ky)['tax'] == 0


def test_utah_taxpayer_credit_phaseout():
    ut = STATES['utah']
    assert state_is_verified(ut)
    # Single 80,000: 3,560 tax; credit 16,100 x 6% = 966 - (80,000 - 18,696) x 1.3%
    # = 966 - 796.952 = 169.048 -> 3,390.952
    d = state_income_tax(80000, 'single', ut)
    assert abs(d['tax_before_credits'] - 3560) < 1e-6
    assert abs(d['credits'] - 169.048) < 1e-6 and abs(d['tax'] - 3390.952) < 1e-6
    # Joint 150,000: 32,200 x 6% = 1,932 - 112,608 x 1.3% = 1,463.904 -> 468.096
    assert abs(state_income_tax(150000, 'married', ut)['credits'] - 468.096) < 1e-6
    # Head of household 60,000: 24,150 x 6% = 1,449 - 31,955 x 1.3% = 415.415 -> 1,033.585
    assert abs(state_income_tax(60000, 'hoh', ut)['credits'] - 1033.585) < 1e-6
    # Credit can't go below zero (single 200,000) and can't exceed the tax (single 10,000).
    assert state_income_tax(200000, 'single', ut)['credits'] == 0
    assert state_income_tax(10000, 'single', ut)['tax'] == 0


def test_utah_and_kentucky_pages_show_state_math():
    html = client.get('/tax-calculator/utah').get_data(as_text=True)
    assert 'taxpayer tax credit' in html and 'TC-40' in html
    html = client.get('/tax-calculator/kentucky').get_data(as_text=True)
    assert 'Kentucky standard deduction' in html and '$3,360' in html


def test_wisconsin_sliding_deduction_and_brackets():
    wi = STATES['wisconsin']
    assert state_is_verified(wi)
    # Single 80,000: deduction 13,960 - 12% x 59,880 = 6,774.40; exemption 700
    # taxable 72,525.60 -> 2,149.81 + 5.3% x 20,575.60 = 3,240.32
    d = state_income_tax(80000, 'single', wi)
    assert abs(d['deduction'] - 6774.40) < 1e-6 and d['exemptions'] == 700
    assert abs(d['tax'] - 3240.32) < 0.01
    # Joint 150,000: 25,840 - 19.778% x 120,960 = 1,916.53; exemptions 1,400
    # taxable 146,683.47 -> 2,866.09 + 5.3% x 77,423.47 = 6,969.53
    d = state_income_tax(150000, 'married', wi)
    assert abs(d['deduction'] - 1916.53) < 0.01 and abs(d['tax'] - 6969.53) < 0.01
    # Head of household 40,000: 18,030 - 22.515% x 19,880 = 13,554.02
    assert abs(state_income_tax(40000, 'hoh', wi)['deduction'] - 13554.02) < 0.01
    # Head of household 80,000 uses the 12% row: 13,960 - 12% x 59,880 = 6,774.40
    # (the two printed rows meet 4 cents apart at 58,827; we allow that)
    assert abs(state_income_tax(80000, 'hoh', wi)['deduction'] - 6774.40) < 0.05
    # Deduction gone above 136,453 single / 159,690 joint
    assert state_income_tax(140000, 'single', wi)['deduction'] == 0
    assert state_income_tax(160000, 'married', wi)['deduction'] == 0
    # Low income: 15,000 single -> 340 taxable x 3.5% = 11.90
    assert abs(state_income_tax(15000, 'single', wi)['tax'] - 11.90) < 1e-6


def test_wisconsin_page_shows_state_math():
    html = client.get('/tax-calculator/wisconsin').get_data(as_text=True)
    assert 'Wisconsin standard deduction' in html and '2026-Form1-ES-Inst.pdf' in html


def test_new_york_2026_schedule_and_recapture():
    # Sources: IT-2105-I (2026) rate schedule, standard deduction and the tax
    # computation worksheets for NYAGI over $107,650 (Tax Law 601(d-5)).
    ny = STATES['new-york']
    assert state_is_verified(ny)
    assert ny['std_deduction'] == {'single': 8000, 'married': 16050, 'hoh': 11200}
    # Under $107,650: schedule only. Single $60,000: taxable 52,000 ->
    # 586 + 5.40% x (52,000 - 13,900) = 2,643.40.
    assert round(state_income_tax(60000, 'single', ny)['tax'], 2) == 2643.40
    # Single $150,000: taxable 142,000; schedule 4,191 + 5.9% x 61,350 = 7,810.65;
    # 5.90% worksheet: 142,000 x 5.9% = 8,378; (8,378 - 7,810.65) x 0.847 = 480.55.
    assert round(state_income_tax(150000, 'single', ny)['tax'], 2) == 8291.20
    # MFJ $400,000: taxable 383,950; schedule 17,928 + 6.85% x 60,750 = 22,089.375;
    # band 323,200: + 1,140 + 3,071 x 1 (NYAGI is $50,000+ over) = 26,300.375.
    assert round(state_income_tax(400000, 'married', ny)['tax'], 2) == 26300.38
    # Single $250,000: taxable 242,000; 12,141 + 6.85% x 26,600 = 13,963.10;
    # + 567 + 2,047 x 0.692 (34,600 / 50,000) = 15,946.62.
    assert round(state_income_tax(250000, 'single', ny)['tax'], 2) == 15946.62
    # Over $25,000,000 NYAGI: 10.9% of all taxable income.
    assert round(state_income_tax(30_000_000, 'single', ny)['tax'], 2) == round((30_000_000 - 8000) * 0.109, 2)


def test_new_york_recapture_pairs_rederive_from_schedule():
    # Each [start, recapture base, incremental benefit] pair read from the
    # 2026 IT-2105-I worksheets must follow from the printed schedule:
    # base = sum of earlier incremental benefits (first band: start x first
    # worksheet rate - schedule tax at start); incremental = start x band rate
    # - schedule tax at start - base. Off by at most $1 (form rounds).
    from taxcalc import state_table_tax
    ny = STATES['new-york']
    rule = ny['ny_recapture']
    for filing, bands in rule['bands'].items():
        rows = ny['tax_table'][filing]
        rate_at = lambda x: next(r for lo, hi, r, _ in rows if x >= lo and (hi is None or x < hi))
        prev_total = None
        for start, base, inc in bands:
            sched = state_table_tax(start, rows)
            if prev_total is None:
                expect_base = start * rule['first_rate'][filing] - sched
            else:
                expect_base = prev_total
            assert abs(base - expect_base) <= 1, (filing, start, base, expect_base)
            expect_inc = start * rate_at(start) - sched - base
            assert abs(inc - expect_inc) <= 1, (filing, start, inc, expect_inc)
            prev_total = base + inc


def test_new_york_page_shows_state_tax_and_recapture():
    html = client.get('/tax-calculator/new-york').get_data(as_text=True)
    assert 'data-row="state"' in html
    assert 'New York recapture' in html


def test_indiana_state_plus_county_tax():
    # IN DOR: 2.95% for 2026; $1,000 per exemption; county rate (DN #1) on the
    # same amount (Schedule CT-40 line 1 = IT-40 line 7), county of Jan. 1 residence.
    ind = STATES['indiana']
    assert state_is_verified(ind) and len(ind['county_tax']['rates']) == 92
    # MFJ $150,000, Marion (default) 2.02%: taxable 148,000; 4,366 + 2,989.60.
    assert round(state_income_tax(150000, 'married', ind)['tax'], 2) == 7355.60
    # Porter 0.5%: 4,366 + 740 = 5,106.
    assert round(state_income_tax(150000, 'married', dict(ind, county='porter'))['tax'], 2) == 5106.00
    # Single $50,000, Randolph 3% (highest): 49,000 x (2.95% + 3%) = 2,915.50.
    assert round(state_income_tax(50000, 'single', dict(ind, county='randolph'))['tax'], 2) == 2915.50
    # Unknown county falls back to the default, never to zero.
    assert round(state_income_tax(150000, 'married', dict(ind, county='nowhere'))['tax'], 2) == 7355.60
    # Rate spot checks against DN #1 (R47 / 10-26) as printed.
    r = ind['county_tax']['rates']
    assert (r['brown']['rate'], r['whitley']['rate'], r['jasper']['rate'], r['boone']['rate']) == (0.025234, 0.016829, 0.02864, 0.017)
    # Page: county picker, math line, and the live endpoint honors the county.
    html = client.get('/tax-calculator/indiana').get_data(as_text=True)
    assert 'id="county"' in html and 'Marion County, 2.02%' in html
    data = client.post('/calculate', json={'income': 150000, 'filing_status': 'married',
                                           'state_slug': 'indiana', 'county': 'porter'}).get_json()
    assert data['state_tax'] == 5106.0 and data['state_detail']['county']['name'] == 'Porter'
