from app import app
import taxcalc

client = app.test_client()


def test_credit_rate_steps():
    # 50% minus 1 point per $2,000 (or fraction) over $15,000, floor 35%;
    # then minus 1 point per $2,000 ($4,000 joint) over $75,000 ($150,000 joint), floor 20%.
    assert taxcalc.care_credit_rate(15000, 'single') == 50
    assert taxcalc.care_credit_rate(15001, 'single') == 49
    assert taxcalc.care_credit_rate(30000, 'hoh') == 42          # 15,000/2,000 = 7.5 -> 8
    assert taxcalc.care_credit_rate(43000, 'single') == 36
    assert taxcalc.care_credit_rate(43001, 'single') == 35
    assert taxcalc.care_credit_rate(75001, 'single') == 34
    assert taxcalc.care_credit_rate(105000, 'single') == 20
    assert taxcalc.care_credit_rate(150000, 'married') == 35
    assert taxcalc.care_credit_rate(154001, 'married') == 33     # 4,001/4,000 -> 2
    assert taxcalc.care_credit_rate(500000, 'married') == 20


def test_low_income_credit_capped_by_tax_fsa_wins():
    # HOH $30,000, 1 child, $4,000 care. Tax: (30,000 - 24,150) x 10% = $585.
    # Credit only: 42% x 3,000 = 1,260, limited to the $585 tax.
    # FSA $4,000: tax (26,000 - 24,150) x 10% = 185 -> saves 400 + 4,000 x 7.65% = 306 -> 706.
    r = taxcalc.dependent_care('hoh', 30000, 1, 4000, 4000)
    a, b = r['credit_only'], r['with_fsa']
    assert a['tentative'] == 1260 and a['credit'] == 585 and a['capped'] and a['saved'] == 585
    assert b['income_tax_saved'] == 400 and b['fica_saved'] == 306 and b['saved'] == 706
    assert b['creditable'] == 0 and r['best'] == 'fsa' and r['difference'] == 121


def test_150k_joint_two_children():
    # MFJ $150,000, 2 kids, $12,000 care, $7,500 FSA.
    # Credit only: 35% x 6,000 = 2,100. Tax at 150,000: taxable 117,800 ->
    # 2,480 + 9,120 + 22% x 17,000 = 15,340 (credit fits).
    # FSA: 7,500 x 22% = 1,650 + 7,500 x 7.65% = 573.75 -> 2,223.75; limit 6,000 - 7,500 -> 0.
    r = taxcalc.dependent_care('married', 150000, 2, 12000, 7500)
    a, b = r['credit_only'], r['with_fsa']
    assert a['tax_before_credit'] == 15340 and a['credit'] == 2100
    assert b['income_tax_saved'] == 1650 and b['fica_saved'] == 573.75 and b['saved'] == 2223.75
    assert b['credit'] == 0 and r['best'] == 'fsa'


def test_fsa_capped_and_partial_fsa_leaves_credit():
    r = taxcalc.dependent_care('married', 90000, 2, 10000, 9000)
    assert r['fsa_used'] == 7500
    # $2,000 FSA leaves 6,000 - 2,000 = 4,000 of the limit for the credit at 35%.
    r = taxcalc.dependent_care('married', 90000, 2, 10000, 2000)
    assert r['with_fsa']['creditable'] == 4000 and r['with_fsa']['credit'] == 1400


def test_page_example_and_sources():
    html = client.get('/dependent-care-fsa-calculator').get_data(as_text=True)
    # $90,000 MFJ: credit 35% x 6,000 = 2,100; FSA 7,500 x 12% = 900 + 573.75 = 1,473.75.
    assert '$2,100' in html and '$1,474' in html and '$626 more' in html
    assert 'Better choice: the credit' in html
    for s in ['uscode.house.gov/us/usc/119-149/t26/s21/', 'uscode.house.gov/us/usc/119-136/t26/s129',
              '$7,500 ($3,750 in the case of a separate return', 'www.irs.gov/node/164651']:
        assert s in html, s
    html = client.get('/dependent-care-fsa-calculator?filing=hoh&wages=30000&children=1&expenses=4000&fsa=4000').get_data(as_text=True)
    assert 'Better choice: the $4,000 FSA' in html and '$121 more' in html
    assert '/dependent-care-fsa-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_2027_limit_line_from_rules_2027():
    import re
    f = taxcalc.RULES_2027['dependent_care_fsa']
    assert f['limit'] == 7500 and f['limit_mfs'] == 3750 and f['indexed'] is False
    assert f['source'].startswith('https://uscode.house.gov/') and '$7,500 ($3,750' in f['quote']
    html = client.get('/dependent-care-fsa-calculator').get_data(as_text=True)
    assert ('2027 limit: $7,500 per household ($3,750 married filing separately) '
            '— same as 2026') in html
    assert f['source'] in html and f['quote'] in html
    title = re.search(r'<title>(.*?)</title>', html).group(1)
    assert '(2026 & 2027)' in title or '(2026 &amp; 2027)' in title
