from app import app
import taxcalc


def test_tp_overrides_tips_estimate():
    c = app.test_client()
    base = c.get('/no-tax-on-tips-calculator?filing=single&wages=40000&tips=3000').get_data(as_text=True)
    tp = c.get('/no-tax-on-tips-calculator?filing=single&wages=40000&tips=3000&tp=9000').get_data(as_text=True)
    r = taxcalc.calculate(40000, 'single', tips=9000)
    assert r['tips_deduction'] == 9000
    assert '(W-2 box 12, code TP, entered)' in tp and 'code TP, entered' not in base
    assert '$9,000' in tp


def test_tp_capped_at_25000():
    r = taxcalc.calculate(60000, 'single', tips=30000)
    assert r['tips_deduction'] == 25000
    html = app.test_client().get('/no-tax-on-tips-calculator?filing=single&wages=60000&tips=1000&tp=30000').get_data(as_text=True)
    assert '$25,000' in html


def test_tt_overrides_hours_estimate():
    html = app.test_client().get(
        '/no-tax-on-overtime-calculator?filing=single&wages=60000&rate=30&hours=10&weeks=52&qualified=5000'
    ).get_data(as_text=True)
    assert '$5,000 (entered)' in html
    assert 'W-2 box 12, code TT amount' in html


def test_w2_quotes_rendered():
    t = taxcalc.RULES['no_tax_on_tips']['w2_2026']
    html = app.test_client().get('/no-tax-on-tips-calculator').get_data(as_text=True)
    assert 'id="w2"' in html and t['form_url'] in html
    o = taxcalc.RULES['no_tax_on_overtime']['w2_2026']
    html = app.test_client().get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    assert o['quotes']['form'] in html
