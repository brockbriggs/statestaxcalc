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
    assert t == 'Gift Tax Calculator 2026–2027: $19,000 / $20,000 Exclusion' and len(t) <= 65
    assert '2026 estate and gift tax exemption: $15 million' in page and '$20,000' in page


def test_gift_2027_line_from_rules():
    """N3: title and 2027 answer line come from rules_2027.json (Rev. Proc. 2026-35 secs. 3.44, 3.46)."""
    r27 = appmod.taxcalc.RULES_2027
    assert r27['gift_annual_exclusion']['amount'] == 20000
    be = r27['gift_estate_basic_exclusion']
    assert be['amount'] == 15480000 and '$15,480,000' in be['quote'] and be['source'].startswith('https://www.irs.gov/')
    t, page = title('/gift-tax-calculator')
    line = re.search(r'<p id="gift-2027">(.*?)</p>', page, re.S).group(1)
    assert 'annual gift exclusion is $20,000 per person (up from $19,000 in 2026)' in line
    assert 'lifetime estate and gift exemption is $15,480,000' in line and 'rp-26-35.pdf' in line
