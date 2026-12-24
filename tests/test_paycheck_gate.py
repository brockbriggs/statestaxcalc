"""R14: paycheck pages gated on a sourced withholding method, not annual verification."""
import copy
import app
import taxcalc


def test_existing_pages_unchanged():
    ok = sorted(s['slug'] for s in app.STATES if app.paycheck_page_ok(s))
    assert 'illinois' in ok and 'texas' in ok and 'colorado' not in ok


def test_unverified_state_with_sourced_withholding_renders(monkeypatch):
    ohio = next(s for s in app.STATES if s['slug'] == 'colorado')
    assert not app.state_is_verified(ohio)
    monkeypatch.setitem(app.PAYCHECK_EXAMPLES, 'colorado', dict(app.PAYCHECK_EXAMPLES['illinois']))
    monkeypatch.setitem(taxcalc.RULES['state_withholding'], 'colorado',
                        copy.deepcopy(taxcalc.RULES['state_withholding']['illinois']))
    assert app.paycheck_page_ok(ohio)
    r = app.app.test_client().get('/paycheck-calculator/colorado')
    assert r.status_code == 200
    assert 'Colorado income tax calculator: not verified yet' in r.get_data(as_text=True)


def test_state_without_withholding_source_404s(monkeypatch):
    monkeypatch.setitem(app.PAYCHECK_EXAMPLES, 'colorado', dict(app.PAYCHECK_EXAMPLES['illinois']))
    rule = copy.deepcopy(taxcalc.RULES['state_withholding']['illinois'])
    rule.pop('source', None)
    monkeypatch.setitem(taxcalc.RULES['state_withholding'], 'colorado', rule)
    assert app.app.test_client().get('/paycheck-calculator/colorado').status_code == 404
    monkeypatch.delitem(taxcalc.RULES['state_withholding'], 'colorado')
    assert app.app.test_client().get('/paycheck-calculator/colorado').status_code == 404
