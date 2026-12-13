"""Embeddable overtime/tips calculators: /embed/<calc> and the /embed/ help page."""
import os
from html import unescape
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from app import app, EMBEDS  # noqa: E402
import taxcalc  # noqa: E402

client = app.test_client()


def test_embed_pages_noindex_no_cookies_no_chrome():
    for slug, e in EMBEDS.items():
        r = client.get(f'/embed/{slug}')
        html = r.get_data(as_text=True)
        assert r.status_code == 200
        assert r.headers['X-Robots-Tag'] == 'noindex'
        assert '<meta name="robots" content="noindex">' in html
        assert 'Set-Cookie' not in r.headers
        assert '<nav' not in html and 'navbar' not in html  # no site chrome
        assert '<script' not in html  # no JS: math only on the server
        assert f'href="https://www.statestaxcalc.com{e["full"]}"' in html
    assert client.get('/embed/not-a-calculator').status_code == 404


def test_embed_numbers_match_engine_and_full_page():
    # Overtime example: same $924 saving as the full page's worked example.
    html = client.get('/embed/no-tax-on-overtime-calculator').get_data(as_text=True)
    assert 'data-embed-saved>$924<' in html
    # Tips, married, $50,000 pay incl. $10,000 tips: engine number shown.
    r = taxcalc.calculate(50000.0, 'married', tips=10000.0)
    html = client.get('/embed/no-tax-on-tips-calculator?filing=married&wages=50000&tips=10000').get_data(as_text=True)
    assert 'data-embed-saved>${:,.0f}<'.format(r['new_law_savings']) in html
    assert 'Deduction you can take: ${:,.0f}'.format(r['tips_deduction']) in html


def test_help_page_has_snippet_with_followed_link():
    r = client.get('/embed/')
    html = r.get_data(as_text=True)
    assert r.headers['X-Robots-Tag'] == 'noindex'
    for slug, e in EMBEDS.items():
        i = html.index(f'data-embed-snippet="{slug}"')
        snip = unescape(html[i:html.index('</textarea>', i)])
        assert f'<iframe src="https://www.statestaxcalc.com/embed/{slug}"' in snip
        assert f'<a href="https://www.statestaxcalc.com{e["full"]}">' in snip
        assert 'nofollow' not in snip
        assert e['full'] in snip
    # embeds stay out of the sitemap
    assert '/embed' not in client.get('/sitemap.xml').get_data(as_text=True)


def test_full_pages_link_to_embed_help():
    for u in ('/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator'):
        assert 'href="/embed/"' in client.get(u).get_data(as_text=True)
