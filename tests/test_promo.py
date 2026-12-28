"""LazyBooks paid link: where it shows, the three layouts, and the counter."""
import os
import re
import sys
from datetime import date, timedelta

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import app as app_module  # noqa: E402
import promo  # noqa: E402

client = app_module.app.test_client()
LINK = 'https://lazybooks.com?fpr=brock-8ea316'
PAGES = ['/1099-tax-calculator', '/self-employment-tax-calculator',
         '/quarterly-estimated-tax-calculator', '/s-corp-tax-calculator']
UA = {'User-Agent': 'Mozilla/5.0 (iPhone) Safari/604.1'}


@pytest.fixture(autouse=True)
def temp_db(monkeypatch, tmp_path):
    monkeypatch.setattr(promo, 'DB_PATH', str(tmp_path / 'x' / 'promo.db'))


def html(path):
    r = client.get(path)
    assert r.status_code == 200, path
    return r.get_data(as_text=True)


@pytest.mark.parametrize('path', PAGES)
@pytest.mark.parametrize('layout', promo.LAYOUTS)
def test_each_layout_is_labeled_and_sponsored(path, layout):
    h = html(f'{path}?layout={layout}')
    assert h.count(LINK) == 1 and f'data-layout="{layout}"' in h
    assert f'href="{LINK}" rel="sponsored nofollow noopener"' in h
    assert '>Paid link</span>' in h and 'This link does not change any number on this page.' in h
    assert 'js/promo.js' in h
    for form in re.findall(r'<form\b.*?</form>', h, re.S):
        assert LINK not in form


@pytest.mark.parametrize('path', ['/', '/doordash-tax-calculator', '/uber-tax-calculator', '/w4-calculator',
                                  '/2026-tax-brackets', '/paycheck-calculator/texas', '/no-tax-on-overtime-calculator'])
def test_not_on_other_pages(path):
    h = html(path)
    assert LINK not in h and 'Paid link<' not in h and 'promo.js' not in h


def test_state_pages_hide_it_until_self_employed_mode():
    h = html('/tax-calculator/texas')
    assert h.count(LINK) == 1
    assert re.search(r'data-self-employed-only hidden>\s*.*?' + re.escape(LINK), h, re.S)
    assert app_module.affiliate_offer('/tax-calculator/texas') is None


def test_rotation_is_even_and_daily():
    days = [promo.layout_for(date(2026, 12, 28) + timedelta(d)) for d in range(30)]
    assert {days.count(x) for x in promo.LAYOUTS} == {10} and days[0] != days[1]


def post(headers=UA, **kw):
    d = {'offer': 'lazybooks', 'layout': 'facts', 'page': PAGES[0], 'event': 'view', **kw}
    assert client.post('/promo-count', data=d, headers=headers).status_code == 204


def test_counter_adds_up_and_stats_page_shows_it():
    for _ in range(4):
        post()
    post(event='click')
    post(page='/tax-calculator/texas')
    assert promo.totals('layout') == [{'offer': 'lazybooks', 'key': 'facts', 'view': 5, 'click': 1}]
    r = client.get('/promo-stats')
    assert r.headers['X-Robots-Tag'] == 'noindex' and '20.0%' in r.get_data(as_text=True)
    assert '/promo-stats' not in client.get('/sitemap.xml').get_data(as_text=True)


@pytest.mark.parametrize('bad', [{'layout': 'x'}, {'event': 'x'}, {'offer': 'x'}, {'offer': ''},
                                 {'page': '/w4-calculator'}, {'page': '/tax-calculator/nowhere'},
                                 {'headers': {'User-Agent': 'Googlebot/2.1'}},
                                 {'headers': dict(UA, **{'Sec-Fetch-Site': 'cross-site'})}])
def test_counter_ignores_junk(bad):
    post(**bad)
    assert promo.totals('page') == []


def test_counter_failure_never_breaks_the_site(monkeypatch):
    monkeypatch.setattr(promo, 'DB_PATH', '/proc/nope/promo.db')
    post()
    assert client.get('/promo-stats').status_code == 200


def test_privacy_page_says_what_is_counted():
    h = html('/privacy')
    assert 'how many times each paid link is seen and clicked' in h
    assert 'no analytics or tracking script' not in h
    assert 'may earn a commission' in html('/about')
