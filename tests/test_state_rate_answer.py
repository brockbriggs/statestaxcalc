"""R70: 'What is the <State> income tax rate in 2026?' answer from states.json brackets."""
import app as appmod

ST = {s['slug']: s for s in appmod.STATES}
c = appmod.app.test_client()


def pct(r):
    return ('%.3f' % (r * 100)).rstrip('0').rstrip('.') + '%'


def test_california_sentence_matches_brackets():
    b = ST['california']['brackets']['single']
    want = (f"California taxes 2026 taxable income at rates from {pct(b[0][2])} to {pct(b[-2][2])}, "
            f"plus {pct(b[-1][2])} on taxable income over ${b[-1][0]:,.0f}. "
            f"For a single filer the {pct(b[-2][2])} rate starts at ${b[-2][0]:,.0f}.")
    assert appmod.state_rate_answer(ST['california']) == want
    assert want == ('California taxes 2026 taxable income at rates from 1% to 12.3%, plus 13.3% on taxable '
                    'income over $1,000,000. For a single filer the 12.3% rate starts at $768,213.')
    assert want in c.get('/tax-calculator/california').get_data(as_text=True)


def test_oklahoma_sentence_matches_brackets():
    b = ST['oklahoma']['brackets']['single']
    want = (f"Oklahoma taxes 2026 taxable income at rates from {pct(b[1][2])} to {pct(b[-1][2])}. "
            f"The first ${b[0][1]:,.0f} (single) is taxed at 0%. "
            f"For a single filer the {pct(b[-1][2])} rate starts at ${b[-1][0]:,.0f}.")
    assert appmod.state_rate_answer(ST['oklahoma']) == want
    html = c.get('/tax-calculator/oklahoma').get_data(as_text=True)
    assert 'What is the Oklahoma income tax rate in 2026?' in html and want in html


def test_flat_and_no_tax_states():
    assert appmod.state_rate_answer(ST['illinois']) == 'Illinois has a flat income tax: 4.95% of taxable income in 2026.'
    assert 'id="rate-answer"' not in c.get('/tax-calculator/texas').get_data(as_text=True)
