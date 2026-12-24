"""/privacy (BACKLOG M2): footer link on every sitemap page, no sitemap page
sets a cookie, and the ads / email sections show only when switched on in
data/site_config.json."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import app as app_module  # noqa: E402

client = app_module.app.test_client()
GOOGLE = 'https://policies.google.com/technologies/partner-sites'


def sitemap_paths():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    return [u.replace(app_module.SITE_URL, '') or '/' for u in re.findall(r'<loc>([^<]+)</loc>', xml)]


def test_privacy_in_sitemap_and_live():
    assert '/privacy' in sitemap_paths()
    r = client.get('/privacy')
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert 'Last updated 2026-12-19' in html
    assert 'compareStates' in html
    assert 'server logs' in html


def test_footer_link_and_no_cookies_on_every_sitemap_page():
    paths = sitemap_paths()
    assert len(paths) > 50
    no_link, cookies = [], []
    for path in paths:
        r = client.get(path)
        assert r.status_code == 200, path
        if 'href="/privacy"' not in r.get_data(as_text=True):
            no_link.append(path)
        if r.headers.getlist('Set-Cookie'):
            cookies.append(path)
    assert not no_link, no_link
    assert not cookies, cookies


def test_site_config_live_values():
    # Buttondown switched on 2026-12-24 (Brock, Inbox #29 item 13: username statestaxcalc); AdSense still off.
    assert app_module.site_config('adsense_client') == ''
    assert app_module.site_config('buttondown_username') == 'statestaxcalc'
    html = client.get('/privacy').get_data(as_text=True)
    assert 'Buttondown' in html
    assert GOOGLE not in html


def test_sections_render_when_switched_on(monkeypatch):
    monkeypatch.setattr(app_module, 'SITE_CONFIG',
                        {'adsense_client': 'ca-pub-0000000000000000',
                         'buttondown_username': 'example'})
    html = client.get('/privacy').get_data(as_text=True)
    assert 'Buttondown' in html and 'unsubscribe link' in html
    assert GOOGLE in html and 'may use cookies' in html


def test_site_config_ignores_blank_and_non_string(monkeypatch):
    monkeypatch.setattr(app_module, 'SITE_CONFIG', {'adsense_client': '  ', 'buttondown_username': None})
    assert app_module.site_config('adsense_client') == ''
    assert app_module.site_config('buttondown_username') == ''
    assert app_module.site_config('missing') == ''
