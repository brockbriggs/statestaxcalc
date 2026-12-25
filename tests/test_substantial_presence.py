"""R106b: /substantial-presence-test-calculator. 26 U.S.C. 7701(b)(3)(A): at least
31 days in the current year AND current + 1/3 prior + 1/6 second prior >= 183.
Treas. Reg. 301.7701(b)-1(c)(1): fractional days are not rounded."""
import taxcalc
from app import app

client = app.test_client()
R = taxcalc.RULES['substantial_presence']
spt = taxcalc.substantial_presence


def test_rules_are_quoted_and_sourced():
    assert R['min_current_days'] == 31 and R['weighted_days_needed'] == 183
    assert R['multipliers'] == {'current': [1, 1], 'first_prior': [1, 3], 'second_prior': [1, 6]}
    assert R['closer_connection_max_current_days'] == 183
    for group in R['quotes'].values():
        for q in group:
            assert q['url'].startswith('https://') and q['text'] and q['note']
    rule = ' '.join(q['text'] for q in R['quotes']['rule'])
    assert 'at least 31 days' in rule and 'equals or exceeds 183 days' in rule
    assert '1/3 of the days' in rule and '1/6 of the days' in rule
    assert 'will not be rounded' in R['quotes']['rounding'][0]['text']


def test_pass_at_exactly_183():
    # Hand check (Treas. Reg. 301.7701(b)-1(c)(3) Example 1): 122 + 122/3 + 122/6
    # = 122 + 40 2/3 + 20 1/3 = 183 exactly -> meets the test.
    r = spt(122, 122, 122)
    assert r['total_text'] == '183' and r['meets_31'] and r['meets_183'] and r['meets']
    assert [row['weighted_text'] for row in r['rows']] == ['122', '40 2/3', '20 1/3']
    # one day fewer last year: 122 + 121/3 + 122/6 = 182 2/3, no rounding up -> fails
    r = spt(122, 121, 122)
    assert r['total_text'] == '182 2/3' and not r['meets'] and r['short_by_text'] == '1/3'


def test_fail_at_30_days_current_year():
    # Hand check: 30 + 365/3 + 366/6 = 30 + 121 2/3 + 61 = 212 2/3 >= 183, but the
    # current year has only 30 days (< 31) -> does not meet the test.
    r = spt(30, 365, 366)
    assert r['total_text'] == '212 2/3' and r['meets_183'] and not r['meets_31'] and not r['meets']
    assert spt(31, 365, 366)['meets']


def test_irs_example_and_exempt_days():
    r = spt(120, 120, 120)   # IRS page: 120 + 40 + 20 = 180 -> not a resident
    assert r['total_text'] == '180' and not r['meets']
    r = spt(200, 0, 0, exempt_current=170)   # F-1 student days left out
    assert r['current_counted'] == 30 and not r['meets']
    assert spt(10, 0, 0, exempt_current=50)['rows'][0]['counted'] == 0
    assert spt(150, 120, 90)['closer_connection_possible'] is True     # 205 weighted, 150 < 183
    assert spt(200, 0, 0)['closer_connection_possible'] is False


def test_page():
    html = client.get('/substantial-presence-test-calculator').get_data(as_text=True)
    assert 'Worked example' in html and 'Meets the test' in html and '>205<' in html
    assert 'Form 8840' in html and 'will not be rounded' in html and '40 2/3' in html
    assert 'law.cornell.edu/cfr/text/26/301.7701(b)-1' in html and 'govinfo.gov/link/uscode/26/7701' in html
    assert 'What to do with this number' in html and 'data-live' in html
    no = client.get('/substantial-presence-test-calculator?d2026=30&d2025=365&d2024=366'
                    '&x2026=0&x2025=0&x2024=0').get_data(as_text=True)
    assert 'Does not meet the test' in no and '212 2/3' in no
    yes = client.get('/substantial-presence-test-calculator?d2026=122&d2025=122&d2024=122').get_data(as_text=True)
    assert 'Meets the test' in yes and '>183<' in yes
    assert '/substantial-presence-test-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)
    assert '/substantial-presence-test-calculator' in client.get('/all-calculators').get_data(as_text=True)
