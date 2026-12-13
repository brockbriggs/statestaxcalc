"""R1: one host everywhere. statestaxcalc.com forwards to www (Brock checked 2026-12-13,
Inbox #29 item 2), so canonicals, sitemap, robots and JSON-LD all use app.SITE_URL."""
import re
from app import app, SITE_URL

client = app.test_client()


def test_site_url_is_www():
    assert SITE_URL == 'https://www.statestaxcalc.com'


def test_every_canonical_and_loc_uses_site_url():
    sm = client.get('/sitemap.xml').get_data(as_text=True)
    locs = re.findall(r'<loc>(.*?)</loc>', sm)
    assert locs and all(u.startswith(SITE_URL + '/') or u == SITE_URL for u in locs)
    for u in locs:
        path = u[len(SITE_URL):] or '/'
        h = client.get(path).get_data(as_text=True)
        canon = re.findall(r'<link rel="canonical" href="([^"]+)"', h)
        assert len(canon) == 1, path
        assert canon[0].startswith(SITE_URL + '/'), (path, canon[0])
        assert 'https://statestaxcalc.com' not in h, path


def test_robots_and_tracker_json_use_site_url():
    assert ('Sitemap: ' + SITE_URL + '/sitemap.xml') in client.get('/robots.txt').get_data(as_text=True)
    assert client.get('/states-that-tax-overtime-and-tips.json').get_json()['source_page'].startswith(SITE_URL + '/')
