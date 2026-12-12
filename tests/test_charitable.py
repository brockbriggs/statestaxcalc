import taxcalc
from app import app


def test_non_itemizer_path_hand_check():
    # single, $60,000 AGI: standard $16,100; $1,500 given -> $1,000 limit.
    # Taxable 43,900 -> 42,900, all in the 12% bracket: saves $120.
    r = taxcalc.charitable_deduction('single', 60000, 1500, 5000)
    assert r['nonitem'] == 1000 and not r['itemize']
    assert r['saved'] == 120.00
    assert taxcalc.charitable_deduction('married', 60000, 5000)['nonitem'] == 2000
    assert taxcalc.charitable_deduction('hoh', 60000, 5000)['nonitem'] == 1000


def test_itemizer_floor_hand_check():
    # married, $400,000 AGI: floor 0.5% = $2,000; $18,000 of $20,000 counts.
    # Itemized 58,000 beats 32,200 + 2,000; 24% bracket both ways: 18,000 x 24%.
    r = taxcalc.charitable_deduction('married', 400000, 20000, 40000)
    assert r['floor'] == 2000 and r['charity_itemized'] == 18000
    assert r['itemize'] and r['cut68'] == 0
    assert r['saved'] == 4320.00


def test_sec68_trim_hand_check():
    # single, $1,000,000 AGI (37% starts at 640,600). Itemized 50,000 + 45,000:
    # cut 2/37 x 95,000; gifts' net value 45,000 x 35/37 taxed at 37% = 35%.
    r = taxcalc.charitable_deduction('single', 1000000, 50000, 50000)
    assert r['top_start'] == 640600
    assert r['cut68'] == round(2 / 37 * 95000, 2)
    assert r['saved'] == round(45000 * 0.35, 2) == 15750.00


def test_page_renders_example_and_quotes():
    c = app.test_client()
    html = c.get('/charitable-deduction-calculator').get_data(as_text=True)
    assert '$120' in html and '$4,320' in html
    for q in taxcalc.RULES['charitable']['quotes']:
        assert q['url'].startswith('https://')
    html = c.get('/charitable-deduction-calculator?filing=married&agi=400000&gifts=20000&other=40000').get_data(as_text=True)
    assert 'Best way: itemize' in html
    assert '/charitable-deduction-calculator' in c.get('/sitemap.xml').get_data(as_text=True)
