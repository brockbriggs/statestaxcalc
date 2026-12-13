"""R67: gift/estate title and heading."""
import html as h
import re
import app as appmod

c = appmod.app.test_client()


def title(url):
    page = c.get(url).get_data(as_text=True)
    return h.unescape(re.search(r'<title>(.*?)</title>', page, re.S).group(1).strip()).split(' | ')[0], page


def test_gift_title():
    t, page = title('/gift-tax-calculator')
    assert t == 'Gift Tax Calculator 2026: $19,000 Exclusion, $15M Exemption' and len(t) <= 65
    assert '2026 estate and gift tax exemption: $15 million' in page and '$20,000' in page
