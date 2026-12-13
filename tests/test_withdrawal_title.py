"""R68: early withdrawal penalty title."""
import html as h
import re
import app as appmod

c = appmod.app.test_client()


def title(url):
    page = c.get(url).get_data(as_text=True)
    return h.unescape(re.search(r'<title>(.*?)</title>', page, re.S).group(1).strip()).split(' | ')[0], page


def test_withdrawal_title():
    t, page = title('/401k-withdrawal-tax-calculator')
    assert t == '401(k) & IRA Early Withdrawal Penalty + Tax Calculator (2026)' and len(t) <= 65
    assert 'section 72(t)' in page and 'IRA early withdrawal penalty' in page
