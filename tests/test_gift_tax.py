"""Gift tax calculator (2026): hand-checked against 26 U.S.C. 2001(c), the
2026 amounts in rules_2026.json, and the IRS 2025 basic credit amount."""
import taxcalc
from app import app

client = app.test_client()


def test_rate_table_matches_irs_credit_amounts():
    # IRS i709 (2025): "The basic credit amount for 2025 is $5,541,800."
    # 2025 basic exclusion $13,990,000: 345,800 + 40% x 12,990,000 = 5,541,800.
    assert taxcalc.transfer_tax(13_990_000) == 5_541_800
    # 2026: 345,800 + 40% x 14,000,000 = 5,945,800.
    assert taxcalc.transfer_tax(15_000_000) == 5_945_800
    # Low rows: 18% of 10,000 = 1,800; 31,000 -> 3,800 + 22% x 11,000 = 6,220.
    assert taxcalc.transfer_tax(10_000) == 1_800
    assert taxcalc.transfer_tax(31_000) == 6_220


def test_backlog_example_50k_to_one_person():
    r = taxcalc.gift_tax(50_000)
    assert r['taxable_total'] == 31_000 and r['yours'] == 31_000  # 50,000 - 19,000
    assert r['tax'] == 0 and r['file_709']
    assert r['lifetime_left'] == 14_969_000


def test_at_exclusion_no_return_and_split_always_files():
    assert not taxcalc.gift_tax(19_000)['file_709']
    assert taxcalc.gift_tax(19_001)['file_709']
    s = taxcalc.gift_tax(30_000, split=True)  # under 38,000 but splitting needs a 709
    assert s['file_709'] and s['taxable_total'] == 0
    s = taxcalc.gift_tax(50_000, recipients=2, split=True)  # (50,000 - 38,000) x 2 = 24,000; half each
    assert s['taxable_total'] == 24_000 and s['yours'] == 12_000 and s['tax'] == 0


def test_tax_only_above_lifetime_amount():
    # Prior 14,990,000 + 50,000 taxable = 15,040,000: 40% x 40,000 = 16,000.
    assert taxcalc.gift_tax(69_000, prior_used=14_990_000)['tax'] == 16_000
    # Prior already 16,000,000: whole 81,000 taxable at 40% = 32,400.
    assert taxcalc.gift_tax(100_000, prior_used=16_000_000)['tax'] == 32_400


def test_gift_tax_page():
    html = client.get('/gift-tax-calculator').get_data(as_text=True)
    assert 'id="gift_tax">$0' in html and '$31,000' in html and '$14,969,000' in html
    assert 'Required, due April 15, 2027' in html
    assert 'the annual exclusion for gifts remains at $19,000.' in html
    assert 'increasing the basic exclusion amount to $15,000,000 for calendar year 2026' in html
    assert 'law.cornell.edu/uscode/text/26/2001' in html
    assert '/gift-tax-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)
    html = client.get('/gift-tax-calculator?amount=69000&recipients=1&prior=14990000').get_data(as_text=True)
    assert 'id="gift_tax">$16,000' in html
