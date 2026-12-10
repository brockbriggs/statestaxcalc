"""2027 brackets page (Rev. Proc. 2026-35). Numbers hand-checked."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taxcalc import RULES_2027, bracket_tax, brackets_2027_compare  # noqa: E402
from app import app  # noqa: E402

client = app.test_client()


def test_2027_brackets_reproduce_printed_rev_proc_amounts():
    b = RULES_2027['federal_brackets']
    for f, rows in b['printed_tax_at_edge'].items():
        for edge, amount in rows:
            assert abs(bracket_tax(edge, b[f]) - amount) < 0.005, (f, edge)
    # One bracket edge by hand: single 10% ends at $12,800 -> $1,280.
    assert bracket_tax(12800, b['single']) == 1280
    assert RULES_2027['standard_deduction']['married'] == 33200


def test_2027_vs_2026_hand_checked():
    # Single $75,000. 2026: 58,900 taxable -> 1,240 + 4,560 + 8,500 x 22% = 7,670.
    # 2027: 58,400 -> 1,280 + 39,225 x 12% (4,707) + 6,375 x 22% (1,402.50) = 7,389.50
    c = brackets_2027_compare(75000, 'single')
    assert c['tax_2026'] == 7670 and c['tax_2027'] == 7389.5 and c['difference'] == 280.5
    assert c['rate_2027'] == 0.22
    # Below the standard deduction: no tax either year.
    c = brackets_2027_compare(10000, 'hoh')
    assert c['tax_2026'] == 0 and c['tax_2027'] == 0


def test_2027_page_example_in_raw_html_and_sources():
    html = client.get('/2027-tax-brackets').get_data(as_text=True)
    assert '$280.50' in html and '$7,389.50' in html
    assert 'rp-26-35.pdf' in html and '$661,375' in html
    assert 'href="/2027-tax-brackets"' in client.get('/quarterly-estimated-tax-calculator').get_data(as_text=True)
    assert '/2027-tax-brackets' in client.get('/sitemap.xml').get_data(as_text=True)
    html = client.get('/2027-tax-brackets?filing=married&income=150000').get_data(as_text=True)
    assert '$561.00' in html  # 117,800 -> 15,340 vs 116,800 -> 14,779
