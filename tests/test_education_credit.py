"""R54b: /education-tax-credit-calculator. 26 U.S.C. 25A: AOTC 100% of the first
$2,000 + 25% of the next $2,000 per student, 40% refundable; LLC 20% of up to
$10,000 per return; both cut over $80,000 ($160,000 joint) across $10,000
($20,000); nonrefundable part capped at income tax (taxcalc.cap_to_tax)."""
import taxcalc
from app import app

client = app.test_client()
R = taxcalc.RULES['education_credits']
edu = taxcalc.education_credit


def test_rules_are_quoted_and_sourced():
    assert R['aotc']['first_tier'] == 2000 and R['aotc']['second_tier_top'] == 4000
    assert R['aotc']['second_rate'] == 0.25 and R['aotc']['refundable_rate'] == 0.4
    assert R['llc'] == {**R['llc'], 'rate': 0.2, 'expense_cap': 10000}
    assert R['phaseout_start'] == {'single': 80000, 'married': 160000, 'hoh': 80000}
    assert R['phaseout_range'] == {'single': 10000, 'married': 20000, 'hoh': 10000}
    for group in R['quotes'].values():
        for q in group:
            assert q['url'].startswith('https://') and q['text'] and q['note']
    po = ' '.join(q['text'] for q in R['quotes']['phaseout'])
    assert '$80,000 ($160,000 in the case of a joint return)' in po
    assert '$10,000 ($20,000 in the case of a joint return)' in po
    assert 'social security number' in R['quotes']['ssn'][0]['text']
    assert 'P.L. 119-21' in R['quotes']['ssn'][0]['note']


def test_aotc_hand_checked():
    # One student, $4,000: 100% x 2,000 + 25% x 2,000 = 2,500; 40% = 1,000
    # refundable; 1,500 nonrefundable fits under $3,820 of tax.
    e = edu('single', 50000, [4000], 0, tax_before_credits=3820)
    assert e['aotc'] == 2500 and e['refundable'] == 1000 and e['nonrefundable'] == 1500
    assert e['total'] == 2500 and e['tax_after_credits'] == 2320
    # $3,000: 2,000 + 25% x 1,000 = 2,250
    assert edu('single', 0, [3000])['aotc_tentative'] == 2250
    # Tax only $600: nonrefundable capped at 600, refund still 1,000 -> 1,600, 900 lost
    e = edu('single', 20000, [4000], 0, tax_before_credits=600)
    assert (e['nonrefundable'], e['refundable'], e['total'], e['lost']) == (600, 1000, 1600, 900)
    # Refundable part not allowed (child under 1(g)): all 2,500 nonrefundable, capped at tax
    e = edu('single', 20000, [4000], 0, tax_before_credits=600, refundable_ok=False)
    assert e['refundable'] == 0 and e['total'] == 600


def test_llc_hand_checked():
    # 20% of $5,000 = 1,000; $12,000 counts only $10,000 -> 2,000; never refundable
    assert edu('married', 100000, [], 5000, tax_before_credits=9000)['total'] == 1000
    e = edu('married', 100000, [], 12000, tax_before_credits=9000)
    assert e['llc'] == 2000 and e['refundable'] == 0 and e['total'] == 2000
    assert edu('married', 100000, [], 12000, tax_before_credits=700)['total'] == 700


def test_phaseout():
    # Single MAGI $85,000: (85,000 - 80,000) / 10,000 = 50% cut -> AOTC 1,250, refund 500
    e = edu('single', 85000, [4000], 0, tax_before_credits=9000)
    assert e['cut_ratio'] == 0.5 and e['aotc'] == 1250 and e['refundable'] == 500 and e['total'] == 1250
    # Joint MAGI $170,000 LLC: (170,000 - 160,000) / 20,000 = 50% -> 1,000
    assert edu('married', 170000, [], 10000, tax_before_credits=20000)['total'] == 1000
    # At or above the end: zero; MFS: zero
    assert edu('single', 90000, [4000], 0, 9000)['total'] == 0
    assert edu('married', 180000, [4000], 10000, 9000)['total'] == 0
    assert edu('mfs', 30000, [4000], 0, 2000)['total'] == 0


def test_ctc_still_uses_shared_cap():
    assert taxcalc.cap_to_tax(2500, 600) == 600 and taxcalc.cap_to_tax(500, -5) == 0
    c = taxcalc.child_tax_credit('single', 40000, 1, tax_before_credits=1000, earned_income=40000)
    assert c['nonrefundable'] == 1000


def test_page():
    html = client.get('/education-tax-credit-calculator').get_data(as_text=True)
    assert 'American opportunity credit vs lifetime learning credit' in html
    assert '<title>American Opportunity Credit Calculator 2026 + Lifetime Learning</title>' in html
    assert 'id="edu_total">$2,500<' in html and 'id="edu_refundable">$1,000<' in html
    assert 'uscode.house.gov/us/usc/t26/s25A' in html and 'irs.gov/instructions/i8863' in html
    assert 'new-social-security-number-requirements-for-education-tax-credits' in html
    assert 'P.L. 119-21' in html and 'What to do with this number' in html and 'data-live' in html
    po = client.get('/education-tax-credit-calculator?filing=single&wages=85000&students=1&exp=4000&llc=0')
    assert 'id="edu_total">$1,250<' in po.get_data(as_text=True)
    mfs = client.get('/education-tax-credit-calculator?filing=mfs&wages=50000&students=1&exp=4000&llc=0')
    assert "can't claim either credit" in mfs.get_data(as_text=True)
    assert '/education-tax-credit-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)
    assert '/education-tax-credit-calculator' in client.get('/all-calculators').get_data(as_text=True)
    assert '/education-tax-credit-calculator' in client.get('/child-tax-credit-calculator').get_data(as_text=True)
