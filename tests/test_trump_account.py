"""Trump account calculator: hand-checked projection math (26 U.S.C. 530A)."""
from app import app
import taxcalc

client = app.test_client()


def test_projection_by_hand():
    # Born 2026: deposits at the end of 2026..2043 (18 years). $1,000/yr at 5%:
    # 1,000 x ((1.05^18 - 1) / 0.05) = 28,132.38; pilot $1,000 x 1.05^17 = 2,292.02.
    r = taxcalc.trump_account(2026, 1000, 0, 5)
    assert r['years'] == 18 and r['first_year'] == 2026 and r['last_year'] == 2043
    assert abs(r['balance'] - (28132.38 + 2292.02)) < 0.02
    assert r['total_in'] == 19000 and r['basis'] == 18000


def test_zero_return_is_money_put_in():
    r = taxcalc.trump_account(2025, 2000, 2500, 0)
    # First deposits 2026 (July 4, 2026), last 2042 (year before 18): 17 years.
    assert r['years'] == 17 and r['balance'] == 1000 + 17 * 4500


def test_limits_and_pilot_eligibility():
    r = taxcalc.trump_account(2028, 5000, 2500, 0)
    assert r['employer'] == 2500 and r['family'] == 2500  # $5,000 total per year
    assert r['first_year'] == 2028 and r['total_pilot'] == 1000
    old = taxcalc.trump_account(2015, 1000, 0, 0)
    assert old['total_pilot'] == 0 and old['first_year'] == 2026 and old['last_year'] == 2032
    assert taxcalc.trump_account(2024, 0, 0, 0)['total_pilot'] == 0
    assert taxcalc.trump_account(2029 - 1, 0, 0, 0)['total_pilot'] == 1000


def test_page_example_in_raw_html():
    html = client.get('/trump-account-calculator').get_data(as_text=True)
    assert '$30,424' in html and '$19,000' in html and 'i4547' in html
    html = client.get('/trump-account-calculator?birth_year=2025&family=2000&employer=2500&rate=0').get_data(as_text=True)
    assert '$77,500' in html
    assert '/trump-account-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)
