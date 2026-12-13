"""R45: every sitemap page has parseable JSON-LD; calculator pages include WebApplication."""
import json
import re
from app import app

client = app.test_client()


def _ld(h):
    m = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    assert len(m) == 1
    return json.loads(m[0])


def test_every_sitemap_page_has_jsonld():
    sm = client.get('/sitemap.xml').get_data(as_text=True)
    for u in [u.replace('https://www.statestaxcalc.com', '') for u in re.findall(r'<loc>(.*?)</loc>', sm)]:
        d = _ld(client.get(u).get_data(as_text=True))
        types = [g['@type'] for g in d['@graph']]
        assert 'BreadcrumbList' in types, u
        if 'calculator' in u:
            app_ld = next(g for g in d['@graph'] if g['@type'] == 'WebApplication')
            assert app_ld['applicationCategory'] == 'FinanceApplication'
            assert app_ld['offers']['price'] == '0'
        assert 'aggregateRating' not in json.dumps(d) and 'review' not in json.dumps(d).lower()


def test_about_has_organization_and_nested_breadcrumb():
    d = _ld(client.get('/about').get_data(as_text=True))
    assert any(g['@type'] == 'Organization' for g in d['@graph'])
    d = _ld(client.get('/paycheck-calculator/ohio').get_data(as_text=True))
    items = d['@graph'][0]['itemListElement']
    assert [i['position'] for i in items] == [1, 2, 3]
    assert items[1]['item'] == 'https://www.statestaxcalc.com/paycheck-calculator'
    assert items[2]['item'] == 'https://www.statestaxcalc.com/paycheck-calculator/ohio'
