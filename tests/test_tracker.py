"""50-state tips/overtime tracker: /states-that-tax-overtime-and-tips (+ .csv, .json)."""
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from app import app, tracker_rows, tracker_flat, CONFORMITY  # noqa: E402

client = app.test_client()
URL = '/states-that-tax-overtime-and-tips'
ANSWERS = {'yes', 'partial', 'no', 'no income tax'}


def test_51_rows_and_every_answer_has_source_and_date():
    rows = tracker_rows()
    assert len(rows) == 51
    assert len({r['slug'] for r in rows}) == 51
    for r in rows:
        for kind in ('tips', 'overtime'):
            k = r[kind]
            if k is None:
                continue  # shown as "not yet verified"
            assert k['answer'] in ANSWERS, (r['state'], kind)
            assert k['source'].startswith('https://'), (r['state'], kind)
            assert k['source_name'] and k['quote'] and k['short'], (r['state'], kind)
            assert r['checked'], r['state']


def test_conformity_json_answers_are_known_values():
    for s in CONFORMITY['states']:
        assert s['source'].startswith('https://') and s.get('checked')
        for kind in ('tips', 'overtime'):
            if s[kind]:
                assert s[kind]['answer'] in {'yes', 'partial', 'no'}, (s['name'], kind)


def test_unsourced_states_are_not_guessed():
    rows = {r['slug']: r for r in tracker_rows()}
    # No primary source found yet (2026-12-11 research): must stay unverified.
    for slug in ('ohio', 'illinois', 'missouri', 'oklahoma', 'arkansas'):
        assert rows[slug]['tips'] is None and rows[slug]['overtime'] is None
    assert rows['mississippi']['tips']['answer'] == 'no' and rows['mississippi']['overtime'] is None
    assert rows['texas']['tips']['answer'] == 'no income tax'
    assert rows['colorado']['tips']['answer'] == 'yes' and rows['colorado']['overtime']['answer'] == 'no'
    assert rows['alabama']['overtime']['answer'] == 'partial'
    assert rows['hawaii']['tips']['answer'] == 'yes' and rows['hawaii']['overtime']['answer'] == 'no'


def test_page_renders_table_counts_and_links():
    html = client.get(URL).get_data(as_text=True)
    assert html.count('data-tracker-state=') == 51
    assert '<h1' in html and 'Which States Tax Overtime and Tips?' in html
    row = html[html.index('data-tracker-state="ohio"'):]
    assert 'Not yet verified' in row[:row.index('data-tracker-state=', 10)]
    row = html[html.index('data-tracker-state="colorado"'):]
    row = row[:row.index('data-tracker-state=', 10)]
    assert 'tax.colorado.gov' in row and 'Partly' not in row
    assert 'href="/states-that-tax-overtime-and-tips.csv"' in html
    assert 'href="/states-that-tax-overtime-and-tips.json"' in html
    assert 'How to cite' in html
    # summary counts add up to 51 per kind
    rows = tracker_rows()
    for kind in ('tips', 'overtime'):
        assert sum(1 for r in rows if r[kind] is None) + sum(1 for r in rows if r[kind]) == 51


def test_downloads_match_page_data():
    flat = tracker_flat(tracker_rows())
    body = client.get(URL + '.csv').get_data(as_text=True)
    got = list(csv.DictReader(io.StringIO(body)))
    assert len(got) == 51 and got[0]['state'] == flat[0]['state']
    assert [g['tips'] for g in got] == [f['tips'] for f in flat]
    for g in got:
        if g['tips'] != 'not yet verified':
            assert g['tips_source'].startswith('https://') and g['checked']
        if g['overtime'] != 'not yet verified':
            assert g['overtime_source'].startswith('https://') and g['checked']
    j = json.loads(client.get(URL + '.json').get_data(as_text=True))
    assert len(j['states']) == 51 and j['states'] == flat


def test_linked_from_overtime_tips_and_directory_and_in_sitemap():
    for u in ('/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator', '/all-calculators'):
        assert 'href="/states-that-tax-overtime-and-tips"' in client.get(u).get_data(as_text=True), u
    assert 'https://www.statestaxcalc.com/states-that-tax-overtime-and-tips<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_r46_searched_states_show_dated_note_not_a_guess():
    rows = {r['slug']: r for r in tracker_rows()}
    from app import app
    for slug in ('arkansas', 'connecticut', 'illinois', 'kansas'):
        r = rows[slug]
        assert r['tips'] is None and r['overtime'] is None
        assert r['note'].startswith('Searched 2026-12-11') and r['note_source'].startswith('https://')
        html = app.test_client().get(f'/tax-calculator/{slug}').get_data(as_text=True)
        assert r['note'][:40] in html.replace('&#39;', "'").replace('&amp;', '&')


def test_r47_r48_rows():
    rows = {r['slug']: r for r in tracker_rows()}
    assert rows['new-mexico']['tips']['answer'] == 'no' and rows['new-mexico']['overtime']['answer'] == 'no'
    assert 'nmlegis.gov' in rows['new-mexico']['tips']['source']
    for slug in ('louisiana', 'missouri', 'nebraska'):
        assert rows[slug]['tips'] is None and rows[slug]['overtime'] is None
        assert rows[slug]['note'].startswith('Searched 2026-12-11')


def test_r48_rows():
    rows = {r['slug']: r for r in tracker_rows()}
    for slug in ('ohio', 'oklahoma', 'west-virginia'):
        assert rows[slug]['tips'] is None and rows[slug]['overtime'] is None
        assert rows[slug]['note'].startswith('Searched 2026-12-11')
    assert rows['mississippi']['overtime'] is None and 'Overtime: searched' in rows['mississippi']['note']
