"""1099 threshold checker (/1099-threshold-2026): 26 USC 6041(a), 6041A, 6050W(e) after P.L. 119-21."""
import taxcalc
from app import app

client = app.test_client()
T = taxcalc.RULES['form_1099_thresholds']


def test_thresholds_are_sourced():
    assert T['nec_misc']['threshold'] == 2000 and T['nec_misc']['old_threshold'] == 600
    assert T['k_tpso']['amount'] == 20000 and T['k_tpso']['transactions'] == 200
    assert T['royalties']['threshold'] == 10 and T['direct_sales']['threshold'] == 5000
    for sec in ('nec_misc', 'k_tpso', 'k_card', 'royalties', 'direct_sales'):
        for q in T[sec]['quotes']:
            assert q['url'].startswith('https://') and q['text']
    assert any('$2,000 or more' in q['text'] for q in T['nec_misc']['quotes'])
    assert any('exceeds $20,000' in q['text'] and 'exceeds 200' in q['text'] for q in T['k_tpso']['quotes'])


def test_nec_boundary_is_2000_or_more():
    f = taxcalc.form_1099_check
    assert f('services', 1999)['expected'] is False
    assert f('services', 1999.99)['short_by'] == 0.01
    assert f('services', 2000)['expected'] is True
    assert f('rent_other', 2000)['form'] == '1099-MISC' and f('rent_other', 1999)['expected'] is False
    assert f('royalties', 9.99)['expected'] is False and f('royalties', 10)['expected'] is True


def test_1099k_needs_more_than_20000_and_more_than_200():
    f = taxcalc.form_1099_check
    assert f('app', 20000, 500)['expected'] is False   # not "more than" $20,000
    assert f('app', 20001, 200)['expected'] is False   # not "more than" 200
    assert f('app', 20001, 201)['expected'] is True
    assert f('app', 50000, 150)['expected'] is False   # both tests needed
    assert f('card', 5)['expected'] is True            # no threshold for cards
    assert f('nonsense', 2500)['form'] == '1099-NEC'


def test_threshold_page():
    html = client.get('/1099-threshold-2026').get_data(as_text=True)
    assert 'Worked example' in html and 'Not required' in html and '$1,800' in html
    assert '$200.00 under the $2,000 limit' in html
    assert 'uscode.house.gov/us/usc/119-118/t26/s6041/' in html and 'form-1099-k-faqs-general-information' in html
    assert 'href="/1099-tax-calculator"' in html and 'href="/doordash-tax-calculator"' in html
    k = client.get('/1099-threshold-2026?kind=app&amount=25000&transactions=150').get_data(as_text=True)
    assert 'Not required' in k and '150 → no' in k
    yes = client.get('/1099-threshold-2026?kind=services&amount=2000').get_data(as_text=True)
    assert 'Expect one' in yes
    assert '/1099-threshold-2026<' in client.get('/sitemap.xml').get_data(as_text=True)
    assert '/1099-threshold-2026' in client.get('/all-calculators').get_data(as_text=True)
