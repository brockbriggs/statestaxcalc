"""R61: state refund or amount owed from W-2 box 17 on state pages. No new tax number."""
import app as appmod

c = appmod.app.test_client()


def post(**kw):
    body = {'income': 80000, 'filing_status': 'single'}
    body.update(kw)
    return c.post('/calculate', json=body).get_json()


def test_new_york_refund_and_owe():
    base = post(state_slug='new-york')
    tax = base['state_tax']
    assert base['state_refund'] is None
    r = post(state_slug='new-york', state_withheld=tax + 300)
    assert r['state_refund'] == 300.0 and r['state_withheld'] == round(tax + 300, 2)
    o = post(state_slug='new-york', state_withheld=tax - 125)
    assert o['state_refund'] == -125.0


def test_illinois_refund_and_owe():
    tax = post(state_slug='illinois')['state_tax']
    # Illinois 4.95% flat: hand check 80,000 - 2,925 exemption = 77,075 x 4.95% = 3,815.21
    assert round(tax, 2) == 3815.21
    assert post(state_slug='illinois', state_withheld=4000)['state_refund'] == round(4000 - 3815.21, 2)
    assert post(state_slug='illinois', state_withheld=3000)['state_refund'] == round(3000 - 3815.21, 2)


def test_no_tax_state_and_blank_input():
    assert post(state_slug='texas', state_withheld=500)['state_refund'] is None
    assert post(state_slug='illinois', state_withheld='')['state_refund'] is None


def test_page_has_input_and_hidden_line():
    html = c.get('/tax-calculator/new-york').get_data(as_text=True)
    assert 'id="state_withheld"' in html and 'id="state_refund_line"' in html
    assert 'with your W-2 box 17 refund' in html  # meta (R105, was 'NY refund or amount owed')
    assert 'id="state_withheld"' not in c.get('/tax-calculator/texas').get_data(as_text=True)


def test_local_tax_left_out_of_box_17_compare():
    r = post(state_slug='new-york', nyc=True, state_withheld=5000)
    nyc = r['state_detail']['nyc']['tax']
    assert r['state_refund'] == round(5000 - (r['state_tax'] - nyc), 2)
    i = post(state_slug='indiana', state_withheld=3000)
    assert i['state_refund'] == round(3000 - (i['state_tax'] - i['state_detail']['county']['tax']), 2)
