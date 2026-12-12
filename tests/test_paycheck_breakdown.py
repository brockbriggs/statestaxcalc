"""Paycheck breakdown bar (design 2026-12-11 c): display only, parts sum to gross."""
import pytest
import app

INP = dict(frequency='biweekly', filing='single', pay_type='salary', salary=60000.0,
           rate=0.0, hours=40.0, overtime=0.0, k401=100.0, health=50.0, step2=False,
           step3=0.0, step4c=0.0, wacares_exempt=False, allowances=1,
           extra_allowances=0, both_working=False, county=None)


@pytest.mark.parametrize('slug', ['texas', 'new-jersey', 'washington', 'california'])
def test_parts_sum_to_gross(slug):
    p = app.paycheck_for(slug, dict(INP))
    bd = app.paycheck_breakdown(p, 'X')
    assert sum(x['amount'] for x in bd['parts']) == pytest.approx(p['gross'], abs=0.005)
    assert bd['parts'][0]['amount'] == p['net']


def test_bar_on_pages():
    c = app.app.test_client()
    for slug in ('texas', 'new-jersey'):
        html = c.get(f'/paycheck-calculator/{slug}').get_data(as_text=True)
        assert 'id="paycheck_breakdown"' in html
        assert html.index('id="net"') < html.index('id="paycheck_breakdown"') < html.index('id="breakdown"')
