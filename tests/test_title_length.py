"""R43: every sitemap page's <title> is at most 65 characters."""
import html
import re
from app import app, fit_title

client = app.test_client()


def test_every_sitemap_title_at_most_65():
    sm = client.get('/sitemap.xml').get_data(as_text=True)
    urls = [u.replace('https://www.statestaxcalc.com', '') for u in re.findall(r'<loc>(.*?)</loc>', sm)]
    assert len(urls) > 100
    long = []
    for u in urls:
        h = client.get(u).get_data(as_text=True)
        t = html.unescape(re.search(r'<title>(.*?)</title>', h, re.S).group(1))
        if len(t) > 65 or t != t.strip():
            long.append((len(t), u, t))
    assert not long, long


def test_fit_title_drops_brand_only_when_long():
    assert fit_title('Short Title | StatesTaxCalc') == 'Short Title | StatesTaxCalc'
    t = 'X' * 55 + ' | StatesTaxCalc'
    assert fit_title(t) == 'X' * 55
