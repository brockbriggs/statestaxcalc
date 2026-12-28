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


EMPTY = {'offers': []}


def test_no_paid_row_on_any_sitemap_page_with_empty_file(monkeypatch):
    monkeypatch.setattr(app_module, 'AFFILIATES', EMPTY)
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


# M6: state calculator and state paycheck pages (85% of impressions, GSC 11-23..12-20).
STATE_OFFER = dict(FIXTURE['offers'][0], id='state-fixture', pages=['state:*'])
STATE_PATHS = ['/tax-calculator/florida', '/paycheck-calculator/texas']


def _paid_box(html):
    box = html.split('class="next-steps-list"', 1)[1]
    assert box.index('next-steps-paid') < box.index('<li>')
    return box


@pytest.mark.parametrize('pages', [['state:*'], STATE_PATHS])
def test_state_offer_shows_on_state_pages(monkeypatch, pages):
    monkeypatch.setattr(app_module, 'AFFILIATES', {'offers': [dict(STATE_OFFER, pages=pages)]})
    for path in STATE_PATHS:
        resp = client.get(path)
        assert resp.status_code == 200, path
        html = resp.get_data(as_text=True)
        assert 'Paid link' in html, path
        assert 'href="https://example.com/go" rel="sponsored nofollow noopener"' in html, path
        assert 'This link does not change any number on this page.' in html, path
        _paid_box(html)
        # never inside a calculator form
        for form in re.findall(r'<form\b.*?</form>', html, re.S):
            assert 'example.com/go' not in form and 'Paid link' not in form, path
    about = client.get('/about').get_data(as_text=True)
    assert LIVE in about and NO_ADS not in about


def test_state_wildcard_does_not_reach_other_pages(monkeypatch):
    monkeypatch.setattr(app_module, 'AFFILIATES', {'offers': [STATE_OFFER]})
    for path in ['/doordash-tax-calculator', '/no-tax-on-overtime-calculator',
                 '/1099-tax-calculator/california', '/paycheck-calculator', '/']:
        html = client.get(path).get_data(as_text=True)
        assert 'example.com/go' not in html and 'sponsored' not in html, path
    assert app_module.affiliate_offer('/tax-calculator/not-a-state') is None


@pytest.mark.parametrize('change', [{'approved_date': ''}, {'approved_date': None},
                                    {'source_url': ''}, {'url': ''},
                                    {'description': 'Hurry, file now.'}])
def test_state_offer_hidden_when_incomplete(monkeypatch, change):
    monkeypatch.setattr(app_module, 'AFFILIATES', {'offers': [dict(STATE_OFFER, **change)]})
    html = client.get('/tax-calculator/florida').get_data(as_text=True)
    assert 'Paid link' not in html and 'example.com/go' not in html
    assert NO_ADS in client.get('/about').get_data(as_text=True)


# M9: filing-season pages (GSC 11-30..12-27: 1,846 impressions, 8 of 42 clicks).
FILING_PAGES = ['/2026-tax-brackets', '/tax-refund-calculator', '/w4-calculator',
                '/child-tax-credit-calculator']
FILING_OFFER = dict(FIXTURE['offers'][0], id='filing-fixture', pages=FILING_PAGES)


@pytest.mark.parametrize('path', FILING_PAGES)
def test_filing_season_page_hidden_without_offer(monkeypatch, path):
    monkeypatch.setattr(app_module, 'AFFILIATES', EMPTY)
    resp = client.get(path)
    assert resp.status_code == 200, path
    html = resp.get_data(as_text=True)
    assert 'Paid link' not in html and 'next-steps-paid' not in html, path
    assert 'sponsored' not in html, path


@pytest.mark.parametrize('path', FILING_PAGES)
def test_filing_season_page_shows_row_with_approved_offer(monkeypatch, path):
    monkeypatch.setattr(app_module, 'AFFILIATES', {'offers': [FILING_OFFER]})
    resp = client.get(path)
    assert resp.status_code == 200, path
    html = resp.get_data(as_text=True)
    assert 'Paid link' in html, path
    assert 'href="https://example.com/go" rel="sponsored nofollow noopener"' in html, path
    _paid_box(html)
    for form in re.findall(r'<form\b.*?</form>', html, re.S):
        assert 'example.com/go' not in form and 'Paid link' not in form, path


def test_filing_offer_does_not_reach_unlisted_pages(monkeypatch):
    monkeypatch.setattr(app_module, 'AFFILIATES', {'offers': [FILING_OFFER]})
    for path in ['/2027-tax-brackets', '/earned-income-credit-calculator', '/doordash-tax-calculator']:
        html = client.get(path).get_data(as_text=True)
        assert 'example.com/go' not in html and 'sponsored' not in html, path
