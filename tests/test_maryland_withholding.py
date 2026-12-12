"""R17: Maryland paycheck page (2026 Withholding Guide percentage method, state + local)."""
import app
from taxcalc import RULES, state_withholding

MD = RULES['state_withholding']['maryland']


def table(rows, local):
    """Annual combined table rows [over, base, rate] as printed in the guide."""
    out, base = [], 0.0
    for i, (lo, rate) in enumerate(rows):
        if i:
            prev_lo, prev_rate = rows[i - 1]
            base = round(base + (lo - prev_lo) * (prev_rate + local), 2)
        out.append([lo, base, round(rate + local, 4)])
    return out


def test_rows_reproduce_guide_tables():
    # Guide 3.20% table base amounts (single and joint) and 2.25% single.
    assert [r[1] for r in table(MD['state_rates']['single'], 0.032)] == [0, 7950.0, 10000.0, 12112.5, 20812.5, 43187.5, 90437.5]
    assert [r[1] for r in table(MD['state_rates']['married'], 0.032)] == [0, 11925.0, 13975.0, 18200.0, 24725.0, 51575.0, 108275.0]
    assert [r[1] for r in table(MD['state_rates']['single'], 0.0225)] == [0, 7000.0, 8812.5, 10687.5, 18437.5, 38437.5, 80937.5]


def test_hand_checked_examples():
    # $2,307.69 biweekly ($60k), single, 1 exemption, Montgomery 3.20%:
    # (2,307.69 - 130.76 - 123.08) x 26 = 53,400.10; state 4.75% = 2,536.50 + local 3.20% = 1,708.80; / 26 = 163.28
    r = state_withholding('maryland', 2307.69, 'biweekly', 'single', 1, county='montgomery')
    assert r['annual_taxable'] == 53400.1 and r['withholding'] == 163.28
    # Carroll 3.03% rounds up to the 3.05% table.
    r = state_withholding('maryland', 3000, 'weekly', 'married', 0, county='carroll')
    assert r['table_local_rate'] == 0.0305
    # (3,000 - 65.38) x 52 = 152,600.24: 150,000 x 7.80% = 11,700 + 2,600.24 x 8.05% = 209.32
    assert r['annual_tax'] == 11909.32 and r['withholding'] == round(11909.32 / 52, 2)
    # Under $5,000 a year: nothing withheld.
    assert state_withholding('maryland', 95, 'weekly', 'single', 0)['withholding'] == 0.0


def test_maryland_page_live():
    c = app.app.test_client()
    html = c.get('/paycheck-calculator/maryland').get_data(as_text=True)
    assert 'Maryland state + local income tax withheld per check' in html and '$163.28' in html
    assert 'Anne Arundel and Frederick' in html
    assert 'Maryland income tax calculator: not verified yet' in html
    assert '/paycheck-calculator/maryland<' in c.get('/sitemap.xml').get_data(as_text=True)
