"""R69: every calculator has at least 2 contextual inbound links (not counting the
home page, /all-calculators and the shared all-calculator lists)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts'))
import internal_links as il  # noqa: E402
from app import CALCULATORS  # noqa: E402


def test_every_calculator_has_two_contextual_inbound_links():
    _, links = il.inbound()
    low = [(c['url'], len(links.get(c['url'], set()) - il.HUBS)) for c in CALCULATORS
           if len(links.get(c['url'], set()) - il.HUBS) < 2]
    assert not low, low


def test_strip_calc_lists():
    html = '<p><a href="/a">a</a></p><div class="x" data-calc-list><div><a href="/b">b</a></div></div><a href="/c">c</a>'
    assert il.strip_calc_lists(html) == '<p><a href="/a">a</a></p><a href="/c">c</a>'


def test_r86_six_thin_linked_calculators_have_four():
    """R86 (2026-12-14): the six calculators that had 2 contextual links now have >= 4."""
    _, links = il.inbound()
    for u in ['/2027-tax-brackets', '/bonus-tax-calculator', '/gambling-winnings-tax-calculator',
              '/kiddie-tax-calculator', '/scholarship-tax-credit-calculator', '/w2-vs-1099-calculator']:
        assert len(links.get(u, set()) - il.HUBS) >= 4, u


def test_r87_nine_calculators_have_five():
    """R87 (2026-12-14): round 2 targets have >= 5 contextual links."""
    _, links = il.inbound()
    for u in ['/401k-withdrawal-tax-calculator', '/amt-calculator', '/charitable-deduction-calculator',
              '/dependent-care-fsa-calculator', '/gift-tax-calculator', '/home-office-deduction-calculator',
              '/mileage-deduction-calculator', '/rmd-calculator', '/roth-conversion-tax-calculator']:
        assert len(links.get(u, set()) - il.HUBS) >= 5, u


def test_r107_six_calculators_have_six():
    """R107 (2026-12-16): round 3 targets have >= 6 contextual links."""
    _, links = il.inbound()
    for u in ['/car-loan-interest-deduction-calculator', '/gambling-winnings-tax-calculator',
              '/salt-deduction-calculator', '/1099-threshold-2026', '/kiddie-tax-calculator',
              '/scholarship-tax-credit-calculator']:
        assert len(links.get(u, set()) - il.HUBS) >= 6, u
