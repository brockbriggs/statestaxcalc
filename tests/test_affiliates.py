"""Paid-link slot (BACKLOG M1): hidden while data/affiliates.json is empty;
with an approved offer, shown only on the 5 gig pages, labeled, rel sponsored."""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import app as app_module  # noqa: E402

client = app_module.app.test_client()

GIG_PAGES = {'/doordash-tax-calculator', '/uber-tax-calculator', '/1099-tax-calculator',
             '/self-employment-tax-calculator', '/quarterly-estimated-tax-calculator'}
FIXTURE = {'offers': [{
    'id': 'fixture', 'name': 'Example Tax Filing Co', 'url': 'https://example.com/go',
    'pages': sorted(GIG_PAGES) + ['/no-tax-on-overtime-calculator', '/1099-tax-calculator/california'],
    'description': 'File a Schedule C return online.', 'approved_date': '2026-12-19',
    'source_url': 'https://example.com/affiliate-program'}]}
NO_ADS = 'The site has no ads and no paid links today.'
LIVE = "Paid links are labeled 'Paid link'; they never change a calculation."


def sitemap_paths():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    return [u.replace(app_module.SITE_URL, '') or '/' for u in re.findall(r'<loc>([^<]+)</loc>', xml)]


def test_shipped_file_is_empty():
    assert app_module.AFFILIATES == {'offers': []}


def test_no_paid_row_on_any_sitemap_page_with_empty_file():
    for path in sitemap_paths():
        html = client.get(path).get_data(as_text=True)
        assert 'Paid link' not in html and 'sponsored' not in html, path
    about = client.get('/about').get_data(as_text=True)
    assert NO_ADS in about and LIVE not in about


@pytest.fixture
def with_offer(monkeypatch):
    monkeypatch.setattr(app_module, 'AFFILIATES', FIXTURE)


def test_fixture_offer_only_on_gig_pages(with_offer):
    for path in sitemap_paths() + ['/1099-tax-calculator/california']:
        html = client.get(path).get_data(as_text=True)
        if path in GIG_PAGES:
            assert 'Paid link' in html, path
            assert 'href="https://example.com/go" rel="sponsored nofollow noopener"' in html, path
            # first row of the next-step box
            box = html.split('class="next-steps-list"', 1)[1]
            assert box.index('next-steps-paid') < box.index('<li>'), path
        else:
            assert 'next-steps-paid' not in html and 'example.com/go' not in html, path
            assert 'sponsored' not in html, path


def test_about_follows_offer(with_offer):
    about = client.get('/about').get_data(as_text=True)
    assert LIVE in about and NO_ADS not in about


@pytest.mark.parametrize('change', [
    {'url': ''}, {'approved_date': ''}, {'approved_date': None},
    {'description': 'The best way to file.'}, {'name': 'Free Filing'},
    {'description': 'Today only: file now.'}])
def test_offer_rejected_when_incomplete_or_pressure_words(monkeypatch, change):
    offer = dict(FIXTURE['offers'][0], **change)
    monkeypatch.setattr(app_module, 'AFFILIATES', {'offers': [offer]})
    assert app_module.affiliate_offer('/doordash-tax-calculator') is None
    assert 'Paid link' not in client.get('/doordash-tax-calculator').get_data(as_text=True)
    assert NO_ADS in client.get('/about').get_data(as_text=True)


def test_page_must_be_listed_on_offer(monkeypatch):
    offer = dict(FIXTURE['offers'][0], pages=['/uber-tax-calculator'])
    monkeypatch.setattr(app_module, 'AFFILIATES', {'offers': [offer]})
    assert app_module.affiliate_offer('/uber-tax-calculator')['id'] == 'fixture'
    assert app_module.affiliate_offer('/doordash-tax-calculator') is None
