from app import app
import taxcalc

client = app.test_client()


def test_salt_cap_phase_down_and_floor():
    # $600,000 MAGI: 40,400 - 30% x 95,000 = 40,400 - 28,500 = 11,900.
    r = taxcalc.salt_deduction('married', 600000, 30000)
    assert r['reduction'] == 28500 and r['cap'] == 11900 and r['allowed'] == 11900 and not r['floored']
    # $700,000: 40,400 - 58,500 < 10,000 -> floor.
    r = taxcalc.salt_deduction('married', 700000, 30000)
    assert r['cap'] == 10000 and r['floored']
    # At or under $505,000: full $40,400; paid less -> deduct what was paid.
    assert taxcalc.salt_deduction('single', 505000, 50000)['cap'] == 40400
    assert taxcalc.salt_deduction('single', 100000, 8000)['allowed'] == 8000


def test_itemize_vs_standard():
    # MFJ $200,000, SALT 45,000 -> 40,400 + 20,000 other = 60,400 vs 32,200 std;
    # 28,200 more deduction, all in the 22% bracket -> 6,204 less tax.
    r = taxcalc.salt_deduction('married', 200000, 45000, 20000)
    assert r['itemize'] and r['itemized'] == 60400 and r['tax_saved'] == 6204
    # Single $90,000, 6,000 + 5,000 = 11,000 < 16,100 -> standard deduction.
    r = taxcalc.salt_deduction('single', 90000, 6000, 5000)
    assert not r['itemize'] and r['tax_saved'] == 0


def test_salt_page():
    html = client.get('/salt-deduction-calculator').get_data(as_text=True)
    # Example: MFJ $250,000, $21,000 SALT + $15,000 other = 36,000 vs 32,200 -> 3,800 x 24% = 912.
    assert '$21,000' in html and '$36,000' in html and '$912 less federal tax' in html
    assert '$11,900' in html and '(floor)' in html          # phase-down table
    for s in ['For 2026, the limit is $40,400 ($20,200 if married filing separately)',
              'uscode.house.gov/us/usc/119-118/t26/s164/',
              'shall not result in the applicable limitation amount being less than $10,000']:
        assert s in html, s
    html = client.get('/salt-deduction-calculator?filing=married&magi=600000&salt=30000&other=0').get_data(as_text=True)
    assert '$11,900' in html and 'standard deduction' in html
    assert '/salt-deduction-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)
