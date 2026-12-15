"""Bracket ladder on /2026-tax-brackets and /2027-tax-brackets (design 2026-12-15 b).
Display only: slices must add up to taxable income and their tax to bracket_tax."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest  # noqa: E402
import app  # noqa: E402
import taxcalc  # noqa: E402

client = app.app.test_client()


@pytest.mark.parametrize('rules', [taxcalc.RULES, taxcalc.RULES_2027])
@pytest.mark.parametrize('filing', taxcalc.FILING_STATUSES)
@pytest.mark.parametrize('taxable', [0.0, 1.0, 12400.0, 58900.0, 250000.0, 900000.0])
def test_slices_add_up(rules, filing, taxable):
    br = rules['federal_brackets'][filing]
    lad = app.bracket_ladder(taxable, br)
    assert sum(p['amount'] for p in lad['parts']) == pytest.approx(taxable)
    assert sum(p['tax'] for p in lad['parts']) == pytest.approx(taxcalc.bracket_tax(taxable, br))
    if taxable:
        assert sum(float(p['width']) for p in lad['parts']) == pytest.approx(100.0, abs=0.05)


def test_2026_example_ladder():
    # single $75,000 - $16,100 = $58,900: 12,400 at 10%, 38,000 at 12%, 8,500 at 22% = $7,670
    lad = app.bracket_ladder(58900.0, taxcalc.RULES['federal_brackets']['single'])
    assert [(p['key'], p['amount']) for p in lad['parts']] == [('r10', 12400.0), ('r12', 38000.0), ('r22', 8500.0)]
    html = client.get('/2026-tax-brackets').get_data(as_text=True)
    assert 'id="bracket_ladder"' in html and '$58,900 of taxable income, by bracket' in html
    assert '22% bracket · $1,870 tax' in html


def test_2027_page_has_ladder_and_zero_income_has_none():
    html = client.get('/2027-tax-brackets').get_data(as_text=True)
    assert 'id="bracket_ladder"' in html and 'of 2027 taxable income, by bracket' in html
    html0 = client.get('/2026-tax-brackets?filing=single&income=0').get_data(as_text=True)
    assert 'id="bracket_ladder"' not in html0
