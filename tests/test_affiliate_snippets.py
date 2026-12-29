"""BACKLOG M10: the ready-to-paste offers in docs/affiliate_research.md pass
app._offer_ok once url/approved_date are filled, and stay hidden while empty."""
import copy
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import app as app_module  # noqa: E402

DOC = os.path.join(ROOT, 'docs', 'affiliate_research.md')
M9_PAGES = {'/2026-tax-brackets', '/tax-refund-calculator', '/w4-calculator',
            '/child-tax-credit-calculator'}
GIG_PAGES = {'/doordash-tax-calculator', '/uber-tax-calculator', '/1099-tax-calculator',
             '/self-employment-tax-calculator', '/quarterly-estimated-tax-calculator'}


def snippets():
    text = open(DOC, encoding='utf-8').read()
    section = text.split('## Ready to paste', 1)[1]
    return [json.loads(b) for b in re.findall(r'```json\n(.*?)\n```', section, re.S)]


def test_four_programs_present():
    assert sorted(s['name'] for s in snippets()) == ['Found', 'H&R Block', 'MileIQ', 'TaxSlayer']


def test_hidden_until_filled_and_ok_once_filled():
    for s in snippets():
        assert s['url'] == '' and s['approved_date'] == '', s['name']
        assert not app_module._offer_ok(s), s['name']
        filled = copy.deepcopy(s)
        filled['url'] = 'https://example.com/go'
        filled['approved_date'] = '2026-12-28'
        assert app_module._offer_ok(filled), s['name']


def test_no_savings_or_advice_language():
    for s in snippets():
        words = (s['name'] + ' ' + s['description']).lower()
        for bad in ('save', 'saving', 'cheap', 'discount', 'you should', '$', '%'):
            assert bad not in words, (s['name'], bad)


def test_pages_and_sources():
    doc = open(DOC, encoding='utf-8').read().split('## Ready to paste', 1)[0]
    for s in snippets():
        pages = set(s['pages'])
        if s['name'] in ('H&R Block', 'TaxSlayer'):
            assert pages == M9_PAGES | {app_module.STATE_WILDCARD}
        else:
            assert pages == GIG_PAGES
        assert pages - {app_module.STATE_WILDCARD} <= app_module.AFFILIATE_PAGES
        assert s['source_url'] in doc, s['source_url']  # recorded in Round 3/4


def test_pending_programs_are_not_live():
    live = {o['name'] for o in app_module.AFFILIATES['offers']}
    assert not live & {s['name'] for s in snippets()}
