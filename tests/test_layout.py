"""Design 2026-12-09: result card first on phone, sticky mini-result bar."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import app  # noqa: E402

client = app.test_client()

NEW_LAW = ['/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator',
           '/senior-tax-deduction-calculator', '/car-loan-interest-deduction-calculator']


def _hero_savings(html):
    # first big number after "Lower federal income tax" in the result card
    m = re.search(r'Lower federal income tax[^<]*</div>\s*<div class="ot-big">([^<]+)</div>', html)
    return m.group(1).strip()


def test_new_law_pages_use_result_first_layout_and_minibar():
    for url in NEW_LAW:
        html = client.get(url).get_data(as_text=True)
        assert html.count('<h1') == 1, url
        assert 'class="calc-layout' in html, url
        # result card, form and steps are separate grid items
        for area in ('calc-result', 'calc-form', 'calc-steps'):
            assert f'class="{area}"' in html, (url, area)
        assert 'id="calcForm"' in html and 'form="calcForm"' in html, url
        # mini-bar shows the same saved-tax number as the result card
        bar = re.search(r'class="calc-minibar-value">([^<]+)<', html).group(1)
        assert bar == _hero_savings(html), url


def test_layout_css_puts_result_first_on_phone():
    css = open(os.path.join(os.path.dirname(__file__), '..', 'static', 'css', 'style.css')).read()
    assert 'grid-template-areas: "result" "form" "steps"' in css
    assert 'grid-template-areas: "form result" "form steps"' in css


def test_state_page_h1_and_result_first_on_phone():
    html = client.get('/tax-calculator/illinois').get_data(as_text=True)
    assert html.count('<h1') == 1
    assert 'Illinois Income Tax Calculator (2026)</h1>' in html
    assert 'col-lg-7 order-1 order-lg-2' in html and 'col-lg-5 order-2 order-lg-1' in html
    assert 'data-minibar-source="takehome"' in html
    th = re.search(r'id="takehome"[^>]*>([^<]+)<', html).group(1)
    bar = re.search(r'class="calc-minibar-value">([^<]+)<', html).group(1)
    assert th == bar


def test_unverified_state_subtitle_says_not_included():
    html = client.get('/tax-calculator/idaho').get_data(as_text=True)
    assert 'Idaho state tax is not included yet.' in html
    assert 'Official 2026 Tax Year Brackets' not in html
    assert 'Take-home pay (Idaho tax not included)' in html


def test_home_hero_state_picker_and_new_law_cards():
    html = client.get('/').get_data(as_text=True)
    # No zip box, no dead "Compare states" button, no claim we can't back up.
    assert 'zip code' not in html.lower()
    assert 'Trusted by thousands' not in html
    assert 'always up-to-date' not in html
    # State picker lists every state and posts to the redirect route.
    assert 'action="/tax-calculator/"' in html
    assert html.count('<option value="') >= 50
    # New-law cards carry caps read from rules_2026.json.
    for url, cap in [('/no-tax-on-overtime-calculator', '$12,500'),
                     ('/no-tax-on-tips-calculator', '$25,000'),
                     ('/senior-tax-deduction-calculator', '$6,000')]:
        assert re.search(r'class="law-card" href="%s">\s*<span class="law-cap">\%s<' % (url, cap), html), url


def test_state_picker_redirects():
    r = client.get('/tax-calculator/?state=ohio')
    assert r.status_code == 302 and r.headers['Location'].endswith('/tax-calculator/ohio')
    r = client.get('/tax-calculator/?state=nowhere')
    assert r.status_code == 302 and r.headers['Location'].endswith('/')
