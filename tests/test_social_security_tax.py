"""Social Security tax calculator: Pub. 915 (2026) Worksheet 1 vs. the engine."""
import taxcalc
from app import app, ss_worksheet

client = app.test_client()


def test_worksheet_tiers_hand_checked():
    # 85% tier, single: 14,000 + 40,000 + 1,000 = 55,000 - 25,000 = 30,000;
    # 4,500 + 85% x 21,000 = 22,350 (< 85% x 28,000 = 23,800)
    ws, stop = ss_worksheet(28000, 40000, 1000, 'single')
    assert stop is None and ws[6] == 55000 and ws[11] == 9000 and ws[19] == 22350
    # 50% tier, married: 12,000 + 24,000 = 36,000 - 32,000 = 4,000 (< 12,000): half = 2,000
    ws, stop = ss_worksheet(24000, 24000, 0, 'married')
    assert ws[11] == 12000 and ws[12] == 0 and ws[19] == 2000
    # Under the base: none taxable
    ws, stop = ss_worksheet(20000, 10000, 0, 'single')
    assert stop == 10 and ws[19] == 0
    # Capped at 85% of benefits
    ws, _ = ss_worksheet(30000, 200000, 0, 'single')
    assert ws[19] == 25500


def test_worksheet_matches_engine():
    for ss, other, exempt, f in [(28000, 40000, 1000, 'single'), (24000, 24000, 0, 'married'),
                                 (38000, 30000, 2000, 'married'), (18000, 22000, 5000, 'hoh'),
                                 (30000, 200000, 0, 'single')]:
        ws, _ = ss_worksheet(ss, other, exempt, f)
        r = taxcalc.calculate(0, f, other_income=other, ss_benefits=ss, tax_exempt_interest=exempt)
        assert ws[19] == r['taxable_ss'], (ss, other, exempt, f)


def test_tax_exempt_interest_counts_but_is_not_taxed():
    a = taxcalc.calculate(0, 'single', other_income=20000, ss_benefits=20000)
    b = taxcalc.calculate(0, 'single', other_income=20000, ss_benefits=20000, tax_exempt_interest=5000)
    # 10,000 + 20,000 = 30,000 -> 2,500 taxable; + 5,000 exempt = 35,000 -> 4,500 + 85% x 1,000 = 5,350
    assert a['taxable_ss'] == 2500 and b['taxable_ss'] == 5350
    assert b['agi'] == 20000 + 5350


def test_page_example_and_sources():
    html = client.get('/social-security-tax-calculator').get_data(as_text=True)
    assert '$22,350' in html and '79.8%' in html and '$2,682' in html and '$4,336.00' in html
    assert 'https://www.irs.gov/publications/p915' in html and 'Worksheet 1' in html
    assert 'rel="canonical" href="https://www.statestaxcalc.com/social-security-tax-calculator"' in html
    none = client.get('/social-security-tax-calculator?filing=single&ss=20000&other=10000').get_data(as_text=True)
    assert 'none of your benefits is taxable' in none
    bad = client.get('/social-security-tax-calculator?filing=xx&ss=abc&seniors=9')
    assert bad.status_code == 200


def test_listed_in_sitemap_and_directory():
    assert 'https://www.statestaxcalc.com/social-security-tax-calculator' in client.get('/sitemap.xml').get_data(as_text=True)
    assert '/social-security-tax-calculator' in client.get('/all-calculators').get_data(as_text=True)


def test_benefits_split_bar_adds_up():
    """Design 2026-12-18: the taxable / tax-free bar under the hero is display
    only; its two slices add up to the benefits entered (0%, 50% tier, 85% tier, cap)."""
    import re
    cases = [('20000', '5000', 0.0), ('24000', '20000', 3500.0),
             ('28000', '40000&exempt=1000', 22350.0), ('40000', '200000', 34000.0)]
    for ss, other, taxable in cases:  # other may carry &exempt=
        h = client.get(f'/social-security-tax-calculator?filing=single&ss={ss}&other={other}').get_data(as_text=True)
        bar = h.split('id="ss_split"')[1].split('</ul>')[0]
        amts = dict(re.findall(r'bd-name">([^<]+)</span><span class="bd-amt">\$([\d,]+)</span>', bar))
        t, f = (float(amts[k].replace(',', '')) for k in ('Taxable', 'Tax-free'))
        assert t == taxable and t + f == float(ss), (ss, other, amts)
        assert h.index('id="ss_split"') < h.index('Federal income tax added by your Social Security')
