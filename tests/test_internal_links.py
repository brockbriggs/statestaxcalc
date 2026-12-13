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
