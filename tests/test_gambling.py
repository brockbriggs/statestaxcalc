"""Gambling winnings tax calculator: 2026 90% loss limit (26 USC 165(d) as
amended by P.L. 119-21 sec. 70114). Hand-checked with the 2026 single
brackets (10% to $12,400, 12% to $50,400, 22% to $105,700) and $16,100
standard deduction."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import taxcalc  # noqa: E402
from app import app  # noqa: E402

client = app.test_client()


def test_10k_won_10k_lost_itemizer_pays_tax_on_1000():
    g = taxcalc.gambling_tax(60000, 10000, 10000, 'single', other_itemized=20000)
    assert g['allowed_losses'] == 9000 and g['itemizes']
    assert g['taxable_gambling'] == 1000
    # without: 60,000 - 20,000 = 40,000 -> 1,240 + 27,600 x 12% = 4,552
    # with: 70,000 - 29,000 = 41,000 -> 4,672; extra = 1,000 x 12% = 120
    assert g['tax_without'] == 4552 and g['tax_with'] == 4672
    assert g['extra_tax'] == 120 and g['old_rule_extra_tax'] == 0


def test_standard_deduction_gets_no_loss_deduction():
    g = taxcalc.gambling_tax(60000, 10000, 10000, 'single')
    assert not g['itemizes'] and g['losses_used'] == 0
    assert g['taxable_gambling'] == 10000
    # 43,900 -> 5,020; 53,900 -> 5,800 + 3,500 x 22% = 6,570
    assert g['extra_tax'] == 1550


def test_losses_capped_at_winnings():
    g = taxcalc.gambling_tax(50000, 5000, 20000, 'married', other_itemized=40000)
    assert g['allowed_losses'] == 5000 and g['taxable_gambling'] == 0


def test_withholding_offsets_extra_tax():
    g = taxcalc.gambling_tax(60000, 10000, 10000, 'single', 20000, withheld=500)
    assert g['still_owed'] == -380


def test_page_worked_example_and_sources():
    html = client.get('/gambling-winnings-tax-calculator').get_data(as_text=True)
    assert '$1,000' in html and '$120.00' in html and '$1,550.00' in html
    assert '2026-07519' in html and 'instructions/iw2g' in html
    assert 'H.R. 10357' in html
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert '/gambling-winnings-tax-calculator<' in xml


def test_page_user_inputs():
    html = client.get('/gambling-winnings-tax-calculator?filing=single&wages=60000'
                      '&winnings=10000&losses=10000&other_itemized=0&withheld=0').get_data(as_text=True)
    assert 'none of your losses count' in html and '$1,550.00' in html


def test_lottery_section_worked_example_matches_engine():
    """N4: lump sum vs annuity, federal only. Hand check (annuity year):
    60,000 + 20,000 - 16,100 = 63,900 taxable -> 1,240 + 4,560 + 13,500 x 22%
    = 8,770; without the prize 43,900 -> 5,020; prize adds 3,750.00, and 24%
    withheld (4,800.00) is 1,050.00 more than that."""
    from app import lottery_example
    lot = lottery_example()
    assert lot['ann']['extra_tax'] == 3750 and lot['ann_short'] == -1050
    lump = taxcalc.gambling_tax(60000, 600000, 0, 'single')
    assert lot['lump']['extra_tax'] == lump['extra_tax']
    assert lot['lump_withheld'] == 144000 and lot['top_rate'] == 0.37
    assert lot['lump_rate'] == 0.37
    html = client.get('/gambling-winnings-tax-calculator').get_data(as_text=True)
    assert '>Lottery winnings: federal tax</h2>' in html
    assert 'proceeds of more than $5,000 from a wagering transaction' in html
    assert 'the winnings minus the wager exceed $5,000.' in html
    assert 'uscode/text/26/3402' in html and '/quarterly-estimated-tax-calculator' in html
    assert '${:,.2f}'.format(lump['extra_tax']) in html
    assert '$3,750.00' in html and '$1,050.00 back' in html
    assert '${:,.2f} owed'.format(lump['extra_tax'] - 144000) in html
    assert 'State lottery withholding is not included' in html
