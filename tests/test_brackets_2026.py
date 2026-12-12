"""/2026-tax-brackets: Rev. Proc. 2025-32 brackets, hand-checked at one edge per status."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
import app  # noqa: E402


@pytest.mark.parametrize('filing,std,edge,tax', [
    # single: 12,400 x 10% = 1,240 + 38,000 x 12% = 4,560 -> 5,800 at $50,400
    ('single', 16100, 50400, 5800.0),
    # joint: 24,800 x 10% = 2,480 + 76,000 x 12% = 9,120 -> 11,600 at $100,800
    ('married', 32200, 100800, 11600.0),
    # head of household: 17,700 x 10% = 1,770 + 49,750 x 12% = 5,970 -> 7,740 at $67,450
    ('hoh', 24150, 67450, 7740.0),
])
def test_bracket_edge(filing, std, edge, tax):
    c = app.brackets_2026_result(edge + std, filing)
    assert c['std'] == std and c['taxable'] == edge
    assert c['tax'] == pytest.approx(tax)
    assert c['marginal'] == 0.22  # the next dollar is in the 22% bracket
    assert sum(p['tax'] for p in c['parts']) == pytest.approx(tax)


def test_example_75k_single():
    # 75,000 - 16,100 = 58,900; 5,800 + 8,500 x 22% = 1,870 -> 7,670
    c = app.brackets_2026_result(75000, 'single')
    assert c['tax'] == pytest.approx(7670.0) and c['marginal'] == 0.22


def test_page_listed():
    cl = app.app.test_client()
    h = cl.get('/2026-tax-brackets').get_data(as_text=True)
    assert '$7,670.00' in h and '22%' in h and 'IR-2025-103' in h
    assert '/2026-tax-brackets' in cl.get('/sitemap.xml').get_data(as_text=True)
    assert '/2026-tax-brackets' in cl.get('/2027-tax-brackets').get_data(as_text=True)
    assert '/2026-tax-brackets' in cl.get('/').get_data(as_text=True)
