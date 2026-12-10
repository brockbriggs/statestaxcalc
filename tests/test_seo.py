"""SEO checks over every sitemap URL (backlog: SEO checks as tests).
Each page: 200, a unique <title>, one meta description, a canonical that
points at itself, exactly one <h1>."""
import os
import re
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app  # noqa: E402

client = app.test_client()


def sitemap_paths():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    return [urlparse(u).path for u in re.findall(r'<loc>([^<]+)</loc>', xml)]


def page(path):
    r = client.get(path)
    return r.status_code, r.get_data(as_text=True)


def test_sitemap_pages_have_seo_basics():
    paths = sitemap_paths()
    assert len(paths) > 50
    titles, problems = {}, []
    for path in paths:
        code, html = page(path)
        if code != 200:
            problems.append(f'{path}: status {code}')
            continue
        t = re.findall(r'<title>(.*?)</title>', html, re.S)
        if len(t) != 1 or not t[0].strip():
            problems.append(f'{path}: {len(t)} <title>')
        else:
            titles.setdefault(t[0].strip(), []).append(path)
        md = re.findall(r'<meta name="description" content="([^"]*)"', html)
        if len(md) != 1 or not md[0].strip():
            problems.append(f'{path}: {len(md)} meta descriptions')
        can = re.findall(r'<link rel="canonical" href="([^"]+)"', html)
        if len(can) != 1 or urlparse(can[0]).path.rstrip('/') != path.rstrip('/'):
            problems.append(f'{path}: canonical {can}')
        h1 = re.findall(r'<h1[\s>]', html)
        if len(h1) != 1:
            problems.append(f'{path}: {len(h1)} <h1>')
    for t, ps in titles.items():
        if len(ps) > 1:
            problems.append(f'duplicate title {t!r}: {ps}')
    assert not problems, '\n'.join(problems)


def test_unverified_state_pages_show_no_state_tax_number():
    # YMYL rule: a state without verified 2026 sources shows no state tax amount.
    from app import STATES, state_is_verified
    unverified = [s for s in STATES if not state_is_verified(s)]
    assert unverified  # 16 held today; update this test when the last one verifies
    for s in unverified:
        code, html = page(f"/tax-calculator/{s['slug']}")
        assert code == 200
        assert f"{s['name']} state tax is not included yet" in html, s['slug']
        row = re.search(r'<tr data-row="state-missing">.*?</tr>', html, re.S)
        assert row and 'id="state_tax">—<' in row.group(0), s['slug']
        assert 'data-row="state"' not in html, s['slug']
