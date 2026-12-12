import re
from urllib.parse import urlencode
import app as appmod
from app import app

Q = {'pay_type': 'hourly', 'rate': '23.5', 'hours': '40', 'overtime': '6',
     'frequency': 'biweekly', 'filing': 'single'}


def _net(html, anchor):
    part = html[html.index(anchor):]
    return re.search(r'\$([\d,]+\.\d\d)', part).group(1)


def test_hub_example_renders_without_js():
    html = app.test_client().get('/paycheck-calculator').get_data(as_text=True)
    assert 'Hourly Paycheck Calculator by State (2026)' in html
    assert 'id="hourly"' in html and '<form' in html
    p = appmod.paycheck_for('texas', appmod.HOURLY_EXAMPLE['inp'])
    assert _net(html, 'Take-home pay per check') == '{:,.2f}'.format(p['net'])


def test_hub_matches_every_state_page():
    c = app.test_client()
    pages = [s['slug'] for s in appmod.STATES if appmod.paycheck_page_ok(s)]
    assert len(pages) >= 39
    for slug in pages:
        hub = c.get('/paycheck-calculator?' + urlencode(dict(Q, state=slug))).get_data(as_text=True)
        net = _net(hub, 'Take-home pay per check')
        expected = appmod.paycheck_for(slug, appmod.paycheck_inputs(Q))['net']
        assert net == '{:,.2f}'.format(expected), slug
        page = c.get(f'/paycheck-calculator/{slug}?' + urlencode(Q)).get_data(as_text=True)
        assert '$' + net in page, slug
        assert f'/paycheck-calculator/{slug}?pay_type=hourly' in hub
