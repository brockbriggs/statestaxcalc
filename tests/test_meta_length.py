"""R44: every sitemap page has a meta description of at most 165 characters."""
import html
import re
from app import app

client = app.test_client()


def test_every_sitemap_meta_description_at_most_165():
    sm = client.get('/sitemap.xml').get_data(as_text=True)
    urls = [u.replace('https://www.statestaxcalc.com', '') for u in re.findall(r'<loc>(.*?)</loc>', sm)]
    bad = []
    for u in urls:
        h = client.get(u).get_data(as_text=True)
        m = re.findall(r'<meta name="description" content="(.*?)"', h, re.S)
        if len(m) != 1 or not (50 <= len(html.unescape(m[0])) <= 165):
            bad.append((u, [len(html.unescape(x)) for x in m]))
    assert not bad, bad
