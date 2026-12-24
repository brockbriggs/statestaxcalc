"""State income tax withholding on paycheck pages: California (EDD 2026
Method B) and Illinois (IL-700-T 2026 formula). Hand-checked."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import taxcalc  # noqa: E402
from app import app  # noqa: E402

client = app.test_client()
CA = taxcalc.RULES['state_withholding']['california']
IL = taxcalc.RULES['state_withholding']['illinois']


def test_ca_rate_tables_are_internally_consistent():
    # Each printed "plus" = previous plus + previous rate x bracket width
    # (catches a mistyped number; EDD rounds each row to the cent).
    for freq, tables in CA['rate_tables'].items():
        for status, rows in tables.items():
            assert rows[0] == [0, 0.011, 0], (freq, status)
            for prev, row in zip(rows, rows[1:]):
                expect = prev[2] + prev[1] * (row[0] - prev[0])
                assert abs(expect - row[2]) <= 0.02, (freq, status, row)


def test_ca_exemption_and_estimated_tables_scale_with_allowances():
    annual_credit = 168.30  # Table 4, annual, 1 allowance
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    for freq, rows in CA['exemption_allowance'].items():
        for n, v in enumerate(rows):
            assert abs(v - annual_credit * n / periods[freq]) <= 0.011, (freq, n)
    for freq, rows in CA['estimated_deduction'].items():
        for n, v in enumerate(rows, start=1):
            assert abs(v - 1000 * n / periods[freq]) <= 0.6, (freq, n)


def test_ca_method_b_single_biweekly_example():
    # $2,500 biweekly, single, 1 allowance: > $727 low-income; 2,500 - 219 =
    # 2,281; row over 2,214: 84.16 + 8.8% x 67 = 90.056; - 6.47 = 83.586
    w = taxcalc.state_withholding('california', 2500, 'biweekly', 'single', 1)
    assert w['taxable'] == 2281 and w['row_over'] == 2214
    assert w['withholding'] == 83.59


def test_ca_low_income_exemption_and_married_columns():
    # Single weekly at the $363 limit: nothing withheld.
    assert taxcalc.state_withholding('california', 363, 'weekly', 'single', 1)['withholding'] == 0
    # Married monthly, 2 allowances: column "2 or more" -> low income 3,149,
    # std 951. $6,000: taxable 5,049 -> 75.95 + 4.4% x 673 = 105.562; - 28.05
    w = taxcalc.state_withholding('california', 6000, 'monthly', 'married', 2)
    assert w['column'] == 'married_2' and w['standard_deduction'] == 951
    assert w['withholding'] == 77.51
    # Same pay, 1 allowance -> column "0 or 1": std 476; 5,524 -> 75.95 +
    # 4.4% x 1,148 = 126.462; - 14.03 = 112.432
    assert taxcalc.state_withholding('california', 6000, 'monthly', 'married', 1)['withholding'] == 112.43


def test_ca_more_than_ten_allowances_uses_one_allowance_amount():
    # Table 4 footnote: 15 allowances weekly = 15 x $3.24 = $48.60
    w = taxcalc.state_withholding('california', 5000, 'weekly', 'married', 15)
    assert abs(w['credit'] - 48.60) < 0.001


def test_il_formula():
    # 0.0495 x (880 - 2,925/52) = 0.0495 x 823.75 = 40.775625
    assert taxcalc.state_withholding('illinois', 880, 'weekly', 'single', 1)['withholding'] == 40.78
    # IL-700-T's $300 weekly, 2 Line 1 + 1 Line 2: 0.0495 x (300 - 6,850/52) = 8.33
    assert taxcalc.state_withholding('illinois', 300, 'weekly', 'single', 2, 1)['withholding'] == 8.33
    assert IL['rate'] == 0.0495 and IL['line1_allowance'] == 2925


def test_california_paycheck_page_worked_example_in_html():
    html = client.get('/paycheck-calculator/california').get_data(as_text=True)
    # 2,500 - 216.15 federal - 155.00 SS - 36.25 Medicare - 83.59 CA - 32.50 SDI
    assert '$83.59' in html and '$32.50' in html and '$1,976.51' in html
    assert 'id="state-worksheet"' in html and '26methb.pdf' in html
    assert 'Why California takes no income tax' not in html


def test_illinois_paycheck_page_and_hub():
    html = client.get('/paycheck-calculator/illinois').get_data(as_text=True)
    # 880 - 63.68 federal - 54.56 SS - 12.76 Medicare - 40.78 IL = 708.22
    assert '$40.78' in html and '$708.22' in html and 'il-700-t' in html.lower()
    hub = client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/california' in hub and '$83.59 withheld' in hub
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    assert '/paycheck-calculator/illinois<' in xml and '/paycheck-calculator/california<' in xml


def test_user_inputs_change_state_withholding():
    html = client.get('/paycheck-calculator/illinois?pay_type=hourly&rate=22&hours=40'
                      '&frequency=weekly&filing=single&allowances=2&extra_allowances=0').get_data(as_text=True)
    # 0.0495 x (880 - 5,850/52) = 0.0495 x 767.50 = 37.99125
    assert '$37.99' in html


def test_income_tax_state_without_rule_has_no_paycheck_page():
    assert client.get('/paycheck-calculator/colorado').status_code == 404


NC = taxcalc.RULES['state_withholding']['north-carolina']


def test_nc_percentage_method_by_hand():
    # NC-30 2026: (wages - std deduction - allowances x amount) x 4.09%, nearest dollar.
    # Biweekly single $2,000, 1 allowance: 2,000 - 490.38 - 96.15 = 1,413.47 x .0409 = 57.81 -> $58
    r = taxcalc.state_withholding('north-carolina', 2000, 'biweekly', 'single', 1)
    assert r['net'] == 1413.47 and r['exact'] == 57.81 and r['withholding'] == 58.0
    # Married uses the same table as single; HOH its own. Weekly HOH $900, 0 allowances:
    # 900 - 367.79 = 532.21 x .0409 = 21.77 -> $22
    assert taxcalc.state_withholding('north-carolina', 2000, 'biweekly', 'married', 1)['withholding'] == 58.0
    assert taxcalc.state_withholding('north-carolina', 900, 'weekly', 'hoh', 0)['withholding'] == 22.0
    # Below the standard deduction: nothing withheld.
    assert taxcalc.state_withholding('north-carolina', 200, 'weekly', 'single', 0)['withholding'] == 0.0


def test_nc_period_amounts_match_annual_figures():
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    for freq, n in periods.items():
        assert abs(NC['standard_deduction']['single_married'][freq] * n - 12750) < 1  # $12,750 (states.json)
        assert abs(NC['standard_deduction']['hoh'][freq] * n - 19125) < 1          # $19,125
        assert abs(NC['allowance'][freq] * n - 2500) < 1                            # $2,500 per allowance


def test_north_carolina_paycheck_page():
    html = client.get('/paycheck-calculator/north-carolina').get_data(as_text=True)
    # 2,000 - 156.15 federal - 124.00 SS - 29.00 Medicare - 58.00 NC = 1,632.85
    assert '$58.00' in html and '$1,632.85' in html and '$1,413.47' in html
    assert 'ncdor.gov/income-tax-withholding-tables-and-instructions-employers' in html
    assert 'Form NC-4' in html and 'extra_allowances' not in html
    assert '/paycheck-calculator/north-carolina' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/north-carolina<' in client.get('/sitemap.xml').get_data(as_text=True)


GA = taxcalc.RULES['state_withholding']['georgia']


def test_ga_percentage_method_matches_guide_example():
    # GA 2026 Employer's Tax Guide p.51 Example #1: married, semimonthly $2,000, 1 dependent:
    # 2,000 - 1,250 - 208.33 = 541.67 x 4.99% = 27.03
    r = taxcalc.state_withholding('georgia', 2000, 'semimonthly', 'married', 1)
    assert r['net'] == 541.67 and r['withholding'] == 27.03
    # Married, both working: Table E column 3 ($625 semimonthly): 2,000 - 625 - 208.33 = 1,166.67 x .0499 = 58.22
    assert taxcalc.state_withholding('georgia', 2000, 'semimonthly', 'married', 1, both_working=True)['withholding'] == 58.22
    # Single and HOH share column 2. Biweekly $1,746.15: 1,746.15 - 576.92 = 1,169.23 x .0499 = 58.34
    assert taxcalc.state_withholding('georgia', 1746.15, 'biweekly', 'single', 0)['withholding'] == 58.34
    assert taxcalc.state_withholding('georgia', 1746.15, 'biweekly', 'hoh', 0)['withholding'] == 58.34
    # Below the standard deduction: nothing withheld.
    assert taxcalc.state_withholding('georgia', 250, 'weekly', 'single', 0)['withholding'] == 0.0


def test_ga_period_amounts_match_annual_figures():
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    for freq, n in periods.items():
        assert abs(GA['standard_deduction']['mfj_one_working'][freq] * n - 30000) < 1
        assert abs(GA['standard_deduction']['single_hoh'][freq] * n - 15000) < 1
        assert abs(GA['standard_deduction']['mfs_or_both_working'][freq] * n - 15000) < 1
        assert abs(GA['dependent'][freq] * n - 5000) < 1
    import json
    ga_state = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'georgia')
    assert GA['rate'] == ga_state['brackets']['single'][0][2] == 0.0499  # same 4.99% as the state page


def test_georgia_paycheck_page():
    html = client.get('/paycheck-calculator/georgia').get_data(as_text=True)
    # 1,846.15 - 125.69 federal - 114.46 SS - 26.77 Medicare - 58.34 GA - 100.00 401(k) = 1,420.89
    assert '$58.34' in html and '$1,420.89' in html and '$1,169.23' in html
    assert 'dor.georgia.gov/document/document/2026-employers-tax-guide' in html
    assert 'Form G-4' in html and 'both_working' in html and 'extra_allowances' not in html
    married = client.get('/paycheck-calculator/georgia?pay_type=salary&salary=48000&frequency=semimonthly'
                         '&filing=married&allowances=1&both_working=1').get_data(as_text=True)
    assert '$58.22' in married and 'both spouses working' in married
    assert '/paycheck-calculator/georgia' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/georgia<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_nc_example_sentence_reads_cleanly():
    html = client.get('/paycheck-calculator/north-carolina').get_data(as_text=True)
    assert 'number of allowance.' not in html and 'Form NC-4 with 1 allowance.' in html


VA = taxcalc.RULES['state_withholding']['virginia']


def test_va_formula_matches_guide_example():
    # VA withholding guide p.23: semimonthly $2,649, 5 exemptions:
    # 63,576 - 13,400 = 50,176; 720 + 5.75% x 33,176 = 2,627.62 -> 2,628; / 24 = 109.50
    r = taxcalc.state_withholding('virginia', 2649, 'semimonthly', 'married', 5)
    assert r['taxable'] == 50176.0 and r['annual_tax'] == 2628.0 and r['withholding'] == 109.50
    # Lower brackets: weekly $250, 0 exemptions: 13,000 - 8,750 = 4,250; 60 + 3% x 1,250 = 97.50 -> 98; / 52 = 1.88
    assert taxcalc.state_withholding('virginia', 250, 'weekly', 'single', 0)['withholding'] == 1.88
    # 65/blind exemptions are $800 each: monthly $1,000, 1 + 1: 12,000 - 8,750 - 930 - 800 = 1,520 x 2% = 30.40 -> 30; / 12 = 2.50
    assert taxcalc.state_withholding('virginia', 1000, 'monthly', 'single', 1, 1)['withholding'] == 2.50
    # Below the deductions: nothing withheld.
    assert taxcalc.state_withholding('virginia', 100, 'weekly', 'single', 1)['withholding'] == 0.0


def test_va_rules_match_state_page():
    import json
    va_state = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'virginia')
    assert VA['standard_deduction'] == va_state['std_deduction']['single'] == 8750
    assert VA['exemption'] == va_state['exemption_per_person'] == 930


def test_virginia_paycheck_page():
    html = client.get('/paycheck-calculator/virginia').get_data(as_text=True)
    # 2,115.38 - 50 health = 2,065.38 x 26 = 53,699.88 - 8,750 - 930 = 44,019.88;
    # 720 + 5.75% x 27,019.88 = 2,273.64 -> 2,274 / 26 = 87.46
    assert '$87.46' in html and '$44,019.88' in html and '$1,655.92' in html
    assert 'tax.virginia.gov/sites/default/files/vatax-pdf/employer-withholding-instructions.pdf' in html
    assert 'Form VA-4 with 1 exemption.' in html and 'extra_allowances' in html
    senior = client.get('/paycheck-calculator/virginia?pay_type=salary&salary=55000&frequency=biweekly'
                        '&filing=single&allowances=1&extra_allowances=1').get_data(as_text=True)
    assert '1 × $800' in senior
    assert '/paycheck-calculator/virginia' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/virginia<' in client.get('/sitemap.xml').get_data(as_text=True)


MO = taxcalc.RULES['state_withholding']['missouri']

# Verbatim rows of the DOR's 2026 Missouri Income Tax Withholding Table
# (Withholding Table - ALL_2026.pdf): (periods, at least, less than,
# single/spouse works/MFS, head of household, spouse doesn't work).
MO_TABLE_ROWS = [
    ('biweekly', 700, 715, (1, 0, 0)), ('biweekly', 1000, 1015, (11, 1, 0)),
    ('biweekly', 1495, 1510, (35, 20, 6)), ('biweekly', 1510, 1525, (35, 21, 6)),
    ('biweekly', 1990, 2005, (58, 43, 29)), ('biweekly', 2005, 2020, (59, 44, 29)),
    ('biweekly', 2500, 2515, (82, 67, 53)),
    ('monthly', 1470, 1500, (1, 0, 0)), ('monthly', 1500, 1530, (1, 0, 0)),
    ('monthly', 1980, 2010, (16, 0, 0)), ('monthly', 2490, 2520, (40, 10, 0)),
    ('monthly', 3000, 3030, (64, 32, 5)),
]


def test_mo_formula_matches_dor_2026_table():
    for freq, lo, hi, expected in MO_TABLE_ROWS:
        mid = (lo + hi) / 2
        got = (taxcalc.state_withholding('missouri', mid, freq, 'single')['withholding'],
               taxcalc.state_withholding('missouri', mid, freq, 'hoh')['withholding'],
               taxcalc.state_withholding('missouri', mid, freq, 'married')['withholding'])
        assert got == tuple(float(x) for x in expected), (freq, lo, got, expected)
    # Married, spouse works = the single column.
    assert taxcalc.state_withholding('missouri', 2507.5, 'biweekly', 'married', both_working=True)['withholding'] == 82.0
    # Monthly "4,890 AND OVER" row starts at 152 for single: 4,890 x 12 = 58,680 - 16,100 = 42,580 -> 151.73 -> 152
    assert taxcalc.state_withholding('missouri', 4890, 'monthly', 'single')['withholding'] == 152.0


def test_mo_rules_match_state_page():
    import json
    mo = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'missouri')
    assert [[lo, r] for lo, hi, r in mo['brackets']['single']] == MO['brackets']
    assert MO['standard_deduction']['single'] == mo['std_deduction']['single']
    assert MO['standard_deduction']['hoh'] == mo['std_deduction']['hoh']
    assert MO['standard_deduction']['spouse_not_working'] == mo['std_deduction']['married']


def test_missouri_paycheck_page():
    html = client.get('/paycheck-calculator/missouri').get_data(as_text=True)
    # $24 x 40 + 4 x $36 = 1,104 x 52 = 57,408 - 32,200 = 25,208; yearly tax 1,004.14 / 52 = 19.31 -> $19
    assert '$57,408.00' in html and '$1,004.14' in html and '$19.00' in html
    assert 'dor.mo.gov/forms/4282_2026.pdf' in html and 'Form MO W-4' in html
    assert 'name="allowances"' not in html and 'both_working' in html
    works = client.get('/paycheck-calculator/missouri?pay_type=hourly&rate=24&hours=40&overtime=4&frequency=weekly'
                       '&filing=married&both_working=1').get_data(as_text=True)
    assert 'married, spouse works' in works and '−$16,100' in works
    assert '/paycheck-calculator/missouri' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/missouri<' in client.get('/sitemap.xml').get_data(as_text=True)


WI = taxcalc.RULES['state_withholding']['wisconsin']


def test_wi_formula_matches_w166_examples_and_tables():
    f = lambda *a: taxcalc.state_withholding('wisconsin', *a)['withholding']
    # W-166 worked examples (pp. 26-27), to the cent.
    assert f(350, 'weekly', 'single', 1) == 7.59      # 18,200 - 6,651.60 - 400 = 11,148.40 x 3.54%
    assert f(500, 'weekly', 'single', 3) == 14.34     # 26,000 - 5,715.60 - 1,200 = 19,084.40
    assert f(1000, 'biweekly', 'married', 3) == 22.08 # 26,000 - 9,406.40 - 1,200 = 15,393.60
    # W-166 wage-bracket table cells (row midpoint, table rounds to the dime).
    cells = [(907.5, 'weekly', 'married', 0, 36.9), (907.5, 'weekly', 'married', 2, 36.1),
             (1005, 'biweekly', 'single', 0, 31.1), (1005, 'biweekly', 'single', 2, 29.7),
             (1505, 'biweekly', 'married', 2, 52.5), (1510, 'monthly', 'single', 2, 31.4)]
    for w, fq, fs, ex, want in cells:
        assert round(f(w, fq, fs, ex), 1) == want, (w, fq, fs, ex)
    # Deduction gone at high pay; head of household uses the single deduction.
    assert taxcalc.state_withholding('wisconsin', 4000, 'biweekly', 'single')['deduction'] == 0.0
    assert f(1500, 'biweekly', 'hoh', 1) == f(1500, 'biweekly', 'single', 1)
    assert f(10, 'weekly', 'single', 5) == 0.0


def test_wisconsin_paycheck_page():
    html = client.get('/paycheck-calculator/wisconsin').get_data(as_text=True)
    # 2,230.77 x 26 = 58,000.02; deduction 6,702 - 12% x 40,220.02 = 1,875.60; - 400 = 55,724.42;
    # 1,045.04 + 5.3% x 30,204.42 = 2,645.87; / 26 = 101.76
    assert '$58,000.02' in html and '−$1,875.60' in html and '$55,724.42' in html and '$101.76' in html
    assert 'pb166.pdf' in html and 'Form WT-4 with 1 exemption.' in html
    assert 'name="extra_allowances"' not in html
    m = client.get('/paycheck-calculator/wisconsin?pay_type=salary&salary=40000&frequency=biweekly'
                   '&filing=married&allowances=3').get_data(as_text=True)
    assert 'Form WT-4 married' in m and '3 × $400' in m
    assert '/paycheck-calculator/wisconsin' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/wisconsin<' in client.get('/sitemap.xml').get_data(as_text=True)


UT = taxcalc.RULES['state_withholding']['utah']


def test_ut_formula_matches_pub14_example_and_tables():
    f = lambda *a: taxcalc.state_withholding('utah', *a)['withholding']
    # Pub. 14 Example 2: biweekly single $2,600 -> line 2 115.70, line 6 0 -> $116.
    assert f(2600, 'biweekly', 'single') == 116.0
    # Pub. 14 2026 wage-bracket cells (row midpoints).
    assert f(1075, 'biweekly', 'single') == 38.0 and f(1075, 'biweekly', 'married') == 15.0
    assert f(4171, 'monthly', 'single') == 186.0 and f(4171, 'monthly', 'married') == 139.0
    # Head of household uses the single schedule; low pay withholds nothing.
    assert f(1500, 'biweekly', 'hoh') == f(1500, 'biweekly', 'single')
    assert f(300, 'biweekly', 'married') == 0.0
    # Per-period schedule amounts = the annual schedule ($485/$9,348 single,
    # $970/$18,696 married) split by pay periods, rounded to the dollar.
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    for fq in UT['base_allowance']:
        for col in ('single', 'married'):
            a = UT['annual_check'][col]
            assert UT['base_allowance'][fq][col] == round(a['base_allowance'] / periods[fq]), (fq, col)
            assert UT['phaseout_start'][fq][col] == round(a['phaseout_start'] / periods[fq]), (fq, col)


def test_ut_rate_matches_state_page():
    import json
    ut = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'utah')
    assert ut['brackets']['single'][0][2] == UT['rate'] == 0.0445
    assert ut['taxpayer_credit']['phaseout_rate'] == UT['phaseout_rate']


def test_utah_paycheck_page():
    html = client.get('/paycheck-calculator/utah').get_data(as_text=True)
    # $26 x 40 x 52 / 26 = 2,080; x 4.45% = 92.56; 37 - 1.3% x (2,080 - 719) = 19.31; 92.56 - 19.31 = 73.25 -> $73
    assert '$92.56' in html and '$1,361.00' in html and '$73.25' in html and '$73.00' in html
    assert 'files.tax.utah.gov/tax/forms/pubs/pub-14.pdf' in html
    assert 'name="allowances"' not in html and 'name="extra_allowances"' not in html
    assert '/paycheck-calculator/utah' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/utah<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_pa_flat_rate_keeps_401k_in_wages():
    import taxcalc
    # $55,000 / 26 = 2,115.38 gross; $100 401(k) is NOT subtracted for PA.
    p = taxcalc.paycheck('biweekly', 'single', salary=55000, pretax_401k=100,
                         state_wh={'slug': 'pennsylvania'})
    assert p['gross'] == 2115.38 and p['income_tax_wages'] == 2015.38
    assert p['state_withholding']['wages'] == 2115.38
    assert p['state_income_tax'] == 64.94          # 2,115.38 x 3.07% = 64.942
    # Section 125 health is still left out: 2,115.38 - 200 = 1,915.38 x 3.07% = 58.80
    p2 = taxcalc.paycheck('biweekly', 'single', salary=55000, pretax_health=200,
                          state_wh={'slug': 'pennsylvania'})
    assert p2['state_income_tax'] == 58.80
    # Weekly, no allowances: 1,000 x 3.07% = 30.70
    assert taxcalc.state_withholding('pennsylvania', 1000, 'weekly', 'married', 5)['withholding'] == 30.70


def test_pennsylvania_paycheck_page():
    html = client.get('/paycheck-calculator/pennsylvania').get_data(as_text=True)
    assert '$64.94' in html and '3.07%' in html
    assert 'Employee contributions to any retirement plan are always taxable as compensation.' in html
    assert '61-Pa-Code-SS-113-3' in html and 'local earned income tax' in html
    assert 'name="allowances"' not in html and 'name="extra_allowances"' not in html
    assert '/paycheck-calculator/pennsylvania' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/pennsylvania<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_ny_method_ii_matches_nys50_examples():
    import taxcalc
    sw = taxcalc.state_withholding
    # NYS-50-T-NYS (1/26) pp. 16 and 18, worked examples (to the cent).
    assert sw('new-york', 400, 'weekly', 'single', 3)['withholding'] == 8.01        # Table A 200.05
    assert sw('new-york', 50000, 'monthly', 'single', 3)['withholding'] == 3576.63  # line 10
    assert sw('new-york', 400, 'weekly', 'married', 4)['withholding'] == 6.69       # Table A 229.90
    assert sw('new-york', 50000, 'monthly', 'married', 3)['withholding'] == 3622.09 # line 11
    # Single semimonthly $5,000, 1 allowance: the guide prints $258.51 but its own
    # step 4 (165.00 x 0.0753 = 12.4245) rounds to 12.42, so 258.50.
    r = sw('new-york', 5000, 'semimonthly', 'single', 1)
    assert r['table_a'] == 350.00 and r['net'] == 4650.00 and r['withholding'] == 258.50
    # Head of household uses the single tables (IT-2104 'Single or Head of household').
    assert sw('new-york', 400, 'weekly', 'hoh', 3)['withholding'] == 8.01
    # More than 10 allowances: Table B + n x Table C. Biweekly single, 12: 284.60 + 12 x 38.50 = 746.60.
    assert sw('new-york', 3000, 'biweekly', 'single', 12)['table_a'] == 746.60
    assert sw('new-york', 100, 'biweekly', 'single', 0)['withholding'] == 0.0


def test_ny_pfl_and_dbl_lines():
    import taxcalc, app
    items = app.state_payroll_items('new-york')
    p = taxcalc.paycheck('biweekly', 'single', salary=65000, state_items=items,
                         state_wh={'slug': 'new-york', 'allowances': 1})
    lines = {l['key']: l for l in p['state_lines']}
    assert lines['ny_pfl']['amount'] == 10.80            # 2,500 x 0.432%
    assert lines['ny_dbl']['amount'] == 1.20             # 12.50 capped at 0.60 x 2 weeks
    assert lines['ny_dbl']['annual'] == 31.20            # 0.60 x 52
    assert p['state_income_tax'] == 111.20               # (2,176.90 - 535) x 5.4% + 22.54
    # Weekly $100: DBL 0.50 is under the 60-cent cap.
    q = taxcalc.paycheck('weekly', 'single', salary=5200, state_items=items)
    assert {l['key']: l['amount'] for l in q['state_lines']}['ny_dbl'] == 0.50
    # PFL yearly maximum: $411.91 at the $95,348.76 cap.
    big = taxcalc.paycheck('biweekly', 'single', salary=200000, state_items=items)
    assert {l['key']: l['annual'] for l in big['state_lines']}['ny_pfl'] == 411.91


def test_new_york_paycheck_page():
    html = client.get('/paycheck-calculator/new-york').get_data(as_text=True)
    assert '$111.20' in html and '$10.80' in html and '$1.20' in html and '$1,969.40' in html
    assert 'nys50_t_nys.pdf' in html and 'mark the Single or Head of household box on Form IT-2104.' in html
    assert '$411.91' in html and 'no more than sixty cents a week.' in html
    assert 'New York City' in html
    assert 'name="extra_allowances"' not in html and 'name="allowances"' in html
    assert '/paycheck-calculator/new-york' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/new-york<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_nj_percentage_method_hand_checked():
    import taxcalc
    sw = taxcalc.state_withholding
    # Biweekly single $60,000/26 = 2,307.69; 1 allowance $38.40 -> 2,269.29;
    # Rate A row over $1,538: $31.00 + 6.1% x 731.29 = 31.00 + 44.61 = 75.61.
    r = sw('new-jersey', 60000 / 26, 'biweekly', 'single', 1)
    assert r['table'] == 'A' and r['net'] == 2269.29 and r['withholding'] == 75.61
    # Monthly married, 2 allowances: 4,000 - 166.60 = 3,833.40; Rate B row over
    # $1,667: $25.00 + 2% x 2,166.40 = 68.33.
    r = sw('new-jersey', 4000, 'monthly', 'married', 2)
    assert r['table'] == 'B' and r['withholding'] == 68.33
    # Head of household uses Rate B (NJ-W4 box 4).
    assert sw('new-jersey', 1000, 'weekly', 'hoh', 0)['table'] == 'B'
    # Weekly single $300, 0 allowances: first row 1.5% = 4.50.
    assert sw('new-jersey', 300, 'weekly', 'single', 0)['withholding'] == 4.50


def test_nj_payroll_lines_and_caps():
    import taxcalc, app
    items = app.state_payroll_items('new-jersey')
    p = taxcalc.paycheck('biweekly', 'single', salary=60000, state_items=items,
                         state_wh={'slug': 'new-jersey', 'allowances': 1})
    a = {l['key']: l for l in p['state_lines']}
    assert a['nj_ui']['amount'] == 9.81 and a['nj_tdi']['amount'] == 4.38 and a['nj_fli']['amount'] == 5.31
    assert a['nj_ui']['annual'] == 190.40               # 0.425% x $44,800
    big = taxcalc.paycheck('biweekly', 'single', salary=250000, state_items=items)
    b = {l['key']: l['annual'] for l in big['state_lines']}
    assert b['nj_tdi'] == 325.09 and b['nj_fli'] == 393.53   # x $171,100
    assert p['net'] == 1842.96


def test_new_jersey_paycheck_page():
    html = client.get('/paycheck-calculator/new-jersey').get_data(as_text=True)
    assert '$75.61' in html and '$1,842.96' in html and 'Rate A' in html
    assert 'withholdingtables.pdf' in html and 'October 1, 2020' in html
    assert '$171,100' in html and '$44,800' in html
    assert 'name="extra_allowances"' not in html
    assert '/paycheck-calculator/new-jersey' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/new-jersey<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_mi_flat_rate_after_exemptions():
    import taxcalc
    sw = taxcalc.state_withholding
    # Weekly $1,000, 3 exemptions: 3 x 5,900 / 52 = 340.38; 659.62 x 4.25% = 28.03.
    r = sw('michigan', 1000, 'weekly', 'married', 3)
    assert r['exemption_total'] == 340.38 and r['withholding'] == 28.03
    # Biweekly $2,000, 1 exemption: 5,900 / 26 = 226.92; 1,773.08 x 4.25% = 75.36.
    assert sw('michigan', 2000, 'biweekly', 'single', 1)['withholding'] == 75.36
    # Exemptions larger than pay: $0.
    assert sw('michigan', 100, 'monthly', 'single', 2)['withholding'] == 0.0
    # 0 exemptions: flat 4.25%.
    assert sw('michigan', 3000, 'monthly', 'hoh', 0)['withholding'] == 127.50


def test_michigan_paycheck_page():
    html = client.get('/paycheck-calculator/michigan').get_data(as_text=True)
    assert '$28.03' in html and '$857.39' in html and '4.25%' in html
    assert 'after deducting the personal and dependency exemption allowance.' in html
    assert '446_Withholding-Guide_2026.pdf' in html and 'Detroit' in html
    assert 'name="extra_allowances"' not in html and 'name="allowances"' in html
    assert '/paycheck-calculator/michigan' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/michigan<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_in_dn1_constants_and_worked_example(monkeypatch):
    # DN #1 (R47 / 10-26) Tables A and B, row 1 and 2, every pay frequency.
    sw = taxcalc.state_withholding
    for freq, a1, b1 in (('weekly', 19.23, 28.85), ('biweekly', 38.46, 57.69),
                         ('semimonthly', 41.67, 62.50), ('monthly', 83.33, 125.00)):
        r = sw('indiana', 5000, freq, 'single', 1, 1)
        assert (r['personal_total'], r['dependent_total']) == (a1, b1)
    assert sw('indiana', 5000, 'biweekly', 'single', 2)['personal_total'] == 76.92
    assert sw('indiana', 5000, 'monthly', 'single', 2)['personal_total'] == 166.67
    # Notice example: weekly $800, 5 personal (Table A $96.15), 3 + 1 dependents
    # (Table B $86.54 + $28.85), 2 adopted children (Table C $115.38, not modeled:
    # taken off the wages here), county rate 0.01 -> taxable $473.08, state
    # $13.96, county $4.73. Our combined Table B rounds 1 cent differently.
    r = sw('indiana', 800 - 115.38, 'weekly', 'single', 5, 4, county='warrick')
    assert r['personal_total'] == 96.15 and abs(r['dependent_total'] - (86.54 + 28.85)) <= 0.011
    assert abs(r['net'] - 473.08) <= 0.011
    assert (r['state_tax'], r['county_rate'], r['county_tax']) == (13.96, 0.01, 4.73)
    assert r['withholding'] == 18.69


def test_in_county_pick_default_and_boone_override():
    sw = taxcalc.state_withholding
    assert sw('indiana', 2000, 'biweekly', 'single', 1)['county'] == 'marion'
    assert sw('indiana', 2000, 'biweekly', 'single', 1, county='nowhere')['county'] == 'marion'
    assert sw('indiana', 2000, 'biweekly', 'single', 1, county='boone')['county_rate'] == 0.0171
    r = sw('indiana', 2000, 'biweekly', 'single', 1, county='hamilton')
    assert r['county_rate'] == 0.011 and r['net'] == 1961.54 and r['county_tax'] == 21.58
    assert sw('indiana', 10, 'weekly', 'single', 3)['withholding'] == 0.0


def test_indiana_paycheck_page():
    html = client.get('/paycheck-calculator/indiana').get_data(as_text=True)
    assert '$97.49' in html and '$1,593.36' in html and 'Marion County' in html
    assert '2.95%' in html and 'dn01.pdf' in html and 'name="county"' in html
    assert 'Each employee is entitled to deduct $1,000 per year per exemption' in html
    assert 'name="extra_allowances"' in html and 'adopted-child' in html
    h2 = client.get('/paycheck-calculator/indiana?pay_type=salary&salary=52000&frequency=biweekly'
                    '&filing=single&allowances=1&extra_allowances=2&county=hamilton').get_data(as_text=True)
    assert 'Hamilton County tax' in h2 and '$74.77' in h2
    assert '/paycheck-calculator/indiana' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/indiana<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_ky_formula_matches_example_and_tables():
    sw = taxcalc.state_withholding
    # 2026 Withholding Formula, monthly example: $3,270 -> $104.65.
    r = sw('kentucky', 3270, 'monthly', 'single')
    assert (r['annual_wages'], r['taxable'], r['annual_tax'], r['withholding']) == (39240, 35880, 1255.80, 104.65)
    # Biweekly example: $1,500 -> $1,247.40 a year (the PDF prints $47; exact is $47.98).
    r = sw('kentucky', 1500, 'biweekly', 'married', 3)
    assert (r['annual_tax'], r['withholding']) == (1247.40, 47.98)
    # 42A003 (TCF)(10-2025) wage-bracket cells = formula at the bracket midpoint.
    for wages, freq, cell in ((415, 'weekly', 12.26), (1010, 'biweekly', 30.83),
                              (1010, 'semimonthly', 30.45), (1740, 'monthly', 51.10),
                              (3380, 'monthly', 108.50)):
        assert sw('kentucky', wages, freq, 'single')['withholding'] == cell
    assert sw('kentucky', 100, 'monthly', 'single')['withholding'] == 0.0


def test_kentucky_paycheck_page():
    html = client.get('/paycheck-calculator/kentucky').get_data(as_text=True)
    assert '$27.14' in html and '$689.72' in html and '3.5%' in html
    assert '2026 Kentucky Standard Deduction: $3,360' in html and 'Withholding%20Formula.pdf' in html
    assert 'name="allowances"' not in html and 'occupational license' in html
    assert '/paycheck-calculator/kentucky' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/kentucky<' in client.get('/sitemap.xml').get_data(as_text=True)


OK = taxcalc.RULES['state_withholding']['oklahoma']


def test_ok_tables_are_annual_table_per_period():
    # Packet OW-2 (2026): every printed per-period block = the annual block
    # (single 10,100/11,250/13,550, married 20,200/22,500/27,100) / pay periods.
    periods = {'weekly': 52, 'biweekly': 26, 'semimonthly': 24, 'monthly': 12}
    for col, rows in OK['annual_tables'].items():
        for freq, n in periods.items():
            got = OK['rate_tables'][col][freq]
            assert [r[0] for r in got] == [round(r[0] / n) for r in rows]
            assert [r[2] for r in got] == [round(r[2] / n, 2) for r in rows]
            assert OK['allowance'][freq] == round(1000 / n, 2)
    # Annual single table = 2026 standard deduction $6,350 + Form 511 0% band $3,750.
    assert OK['annual_tables']['single'][1][0] == 6350 + 3750


def test_ok_matches_ow2_example_and_wage_brackets():
    sw = taxcalc.state_withholding
    r = sw('oklahoma', 1825, 'semimonthly', 'married', 2)  # packet page 7 example
    assert (r['allowance_total'], r['net'], r['row_over'], r['exact'], r['withholding']) == \
        (83.34, 1741.66, 1129, 36.67, 37.0)
    # Wage-bracket cells (more than / not over, midpoint): 0 and 1 allowances.
    for wages, freq, col, allow, cell in ((217.5, 'weekly', 'single', 0, 1),
                                          (780.5, 'weekly', 'married', 0, 16),
                                          (780.5, 'weekly', 'married', 1, 15),
                                          (1173, 'biweekly', 'single', 0, 34),
                                          (1173, 'biweekly', 'single', 1, 32),
                                          (1271, 'semimonthly', 'single', 0, 36),
                                          (1271, 'semimonthly', 'single', 1, 34),
                                          (1262, 'monthly', 'single', 0, 15),
                                          (1262, 'monthly', 'single', 1, 11),
                                          (3383, 'monthly', 'married', 0, 69),
                                          (3383, 'monthly', 'married', 1, 65)):
        assert sw('oklahoma', wages, freq, col, allow)['withholding'] == cell, (wages, freq, col, allow)
    assert sw('oklahoma', 2000, 'biweekly', 'hoh', 1)['column'] == 'single'
    assert sw('oklahoma', 150, 'weekly', 'single', 0)['withholding'] == 0.0


def test_oklahoma_paycheck_page():
    html = client.get('/paycheck-calculator/oklahoma').get_data(as_text=True)
    assert '$62.00' in html and '$1,505.23' in html and 'WHTables-2026.pdf' in html
    assert 'must be rounded to $37.00.' in html and 'name="allowances"' in html
    assert 'name="extra_allowances"' not in html and 'Form OK-W-4' in html
    assert '/paycheck-calculator/oklahoma' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/oklahoma<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_mn_formula_matches_booklet_wage_tables():
    sw = taxcalc.state_withholding
    # 2026 booklet rows (verbatim), checked at each row's midpoint, 0/1/2 allowances.
    rows = (('weekly', 'single', 990, 1000, (52, 45, 38)),
            ('weekly', 'single', 1000, 1010, (53, 46, 39)),
            ('weekly', 'single', 1010, 1020, (54, 47, 40)),
            ('weekly', 'single', 1020, 1030, (54, 47, 40)),
            ('biweekly', 'single', 1000, 1020, (44, 33, 23)),
            ('monthly', 'married', 4600, 4640, (182, 158, 134)),
            ('monthly', 'married', 4640, 4680, (184, 160, 137)),
            ('monthly', 'married', 4680, 4720, (186, 162, 139)))
    for freq, col, lo, hi, cells in rows:
        for allow, cell in enumerate(cells):
            got = sw('minnesota', (lo + hi) / 2, freq, col, allow)['withholding']
            assert got == cell, (freq, col, lo, allow, got, cell)
    # The chart's 'add' amounts are the tax at each row start.
    for col in ('single', 'married'):
        t = taxcalc.RULES['state_withholding']['minnesota']['annual_tables'][col]
        for a, b in zip(t[1:], t[2:]):
            assert abs(a[2] + (b[0] - a[0]) * a[1] - b[2]) < 0.01
    assert sw('minnesota', 3000, 'biweekly', 'hoh', 0)['column'] == 'single'
    assert sw('minnesota', 80, 'weekly', 'single', 0)['withholding'] == 0.0


def test_minnesota_paycheck_page():
    html = client.get('/paycheck-calculator/minnesota').get_data(as_text=True)
    assert '$92.00' in html and '$2,238.97' in html and 'wh-inst-26.pdf' in html
    assert 'by $5,300.' in html and 'Form W-4MN' in html and 'name="allowances"' in html
    assert 'name="extra_allowances"' not in html
    assert '/paycheck-calculator/minnesota' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/minnesota<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_ks_matches_kw100_example_and_wage_brackets():
    sw = taxcalc.state_withholding
    # KW-100 example: $2,000 semimonthly, married (spouse no income), 1 dependent:
    # $763.33 + $96.67 = $860; $1,140 - $343 = $797 x 5.2% = $41.44 -> $41.
    r = sw('kansas', 2000, 'semimonthly', 'married', 1)
    assert r['personal_total'] == 763.33 and r['dependent_total'] == 96.67
    assert r['net'] == 1140.0 and r['exact'] == 41.44 and r['withholding'] == 41.0
    # Guide's per-period exemption amounts (KW-100 allowance table).
    for freq, single, joint, dep in (('weekly', 176.15, 352.31, 44.62),
                                     ('biweekly', 352.31, 704.62, 89.23),
                                     ('semimonthly', 381.67, 763.33, 96.67),
                                     ('monthly', 763.33, 1526.67, 193.33)):
        assert sw('kansas', 5000, freq, 'single', 0)['personal_total'] == single
        assert sw('kansas', 5000, freq, 'married', 0)['personal_total'] == joint
        assert sw('kansas', 5000, freq, 'single', 1)['dependent_each'] == dep
    # Wage-bracket cells (row midpoint): weekly single $985-$995, 0 exemptions = 50
    # (single table, no exemption subtracted); semimonthly married $1,970-$2,010 = 86.
    ks = taxcalc.RULES['state_withholding']['kansas']
    def cell(wages, freq, col, sub):
        rows = ks['rate_tables'][col][freq]
        net = max(0.0, wages - sub)
        row = [x for x in rows if net > x[0] or x[0] == 0][-1]
        return float(math.floor(row[2] + (net - row[0]) * row[1] + 0.5))
    assert cell(990, 'weekly', 'single', 0) == 50 and cell(990, 'weekly', 'single', 176.15) == 40
    assert cell(1990, 'semimonthly', 'married', 0) == 86
    assert cell(1990, 'semimonthly', 'married', 381.67) == 66
    assert cell(1990, 'semimonthly', 'married', 763.33) == 46
    assert cell(1950, 'semimonthly', 'married', 860) == 39
    # Every per-period table's base = annual table base / periods (rounded), and
    # bracket starts = annual starts / periods (to the dollar).
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    for col in ('single', 'married'):
        ann = ks['annual_tables'][col]
        for freq, rows in ks['rate_tables'][col].items():
            n = periods[freq]
            for a, b in zip(ann[1:], rows[1:]):
                assert abs(a[0] / n - b[0]) <= 1 and abs(a[2] / n - b[2]) < 0.01, (col, freq)
    # Annual tables match Kansas law: $3,605 / $8,240 standard deduction, 5.2% to
    # $23,000 / $46,000 of taxable income (data/states.json, verified 2026-12-05).
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'kansas')
    assert ks['annual_tables']['single'][1][0] == st['std_deduction']['single']
    assert ks['annual_tables']['married'][1][0] == st['std_deduction']['married']
    assert ks['annual_tables']['single'][2][0] - ks['annual_tables']['single'][1][0] == st['brackets']['single'][0][1]
    assert ks['annual_tables']['married'][2][0] - ks['annual_tables']['married'][1][0] == st['brackets']['married'][0][1]
    # Head of household: single table plus $2,320.
    h = sw('kansas', 2000, 'biweekly', 'hoh', 0)
    assert h['column'] == 'single' and h['personal_total'] == round((9160 + 2320) / 26, 2)
    assert sw('kansas', 100, 'weekly', 'single', 0)['withholding'] == 0.0


def test_kansas_paycheck_page():
    html = client.get('/paycheck-calculator/kansas').get_data(as_text=True)
    assert 'kw100.pdf' in html and 'Form K-4' in html and 'name="allowances"' in html
    assert 'name="extra_allowances"' not in html and 'by $2,320 a year' in html
    # Example: $50,000 biweekly single: $1,923.08 - $352.31 = $1,570.77;
    # $46 + 5.58% x $547.77 = $76.57 -> $77.
    assert '$1,570.77' in html and '$76.57' in html and '$77.00' in html
    assert '/paycheck-calculator/kansas' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/kansas<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_hi_matches_booklet_a_example_and_wage_brackets():
    sw = taxcalc.state_withholding
    # Booklet A p. 20: $500 weekly, single, 3 allowances: $26,000 - $3,432 -
    # $4,350 = $18,218; $288 + 5.5% x $3,818 = $497.99; / 52 = $9.58.
    r = sw('hawaii', 500, 'weekly', 'single', 3)
    assert r['net'] == 18218.0 and r['annual_tax'] == 497.99 and r['withholding'] == 9.58
    # Part 3 biweekly wage-bracket cells (row midpoint, table rounds to the dollar).
    for wages, col, allow, cell in ((2010, 'single', 0, 97), (2010, 'single', 3, 88),
                                    (2090, 'single', 0, 103), (1010, 'married', 0, 14)):
        got = sw('hawaii', wages, 'biweekly', col, allow)['withholding']
        assert math.floor(got + 0.5) == cell, (wages, col, allow, got, cell)
    # Each printed base = tax on the brackets below it (printed to the dollar).
    hi = taxcalc.RULES['state_withholding']['hawaii']
    for col in ('single', 'married'):
        t = hi['annual_tables'][col]
        for a, b in zip(t, t[1:]):
            assert abs(a[2] + (b[0] - a[0]) * a[1] - b[2]) < 1, (col, b)
    assert sw('hawaii', 3000, 'biweekly', 'hoh', 0)['column'] == 'single'
    assert sw('hawaii', 80, 'weekly', 'single', 0)['withholding'] == 0.0


def test_hawaii_paycheck_page():
    html = client.get('/paycheck-calculator/hawaii').get_data(as_text=True)
    assert '25BkltA.pdf' in html and 'Form HW-4' in html and 'name="allowances"' in html
    assert 'name="extra_allowances"' not in html and '$4,350' in html and '7.9%' in html
    assert '/paycheck-calculator/hawaii' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/hawaii<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_ms_formula_hand_checked_and_matches_state_tax():
    sw = taxcalc.state_withholding
    # $2,000 biweekly single: $52,000 - $6,000 - $2,300 = $43,700; ($43,700 -
    # $10,000) x 4% = $1,348; / 26 = $51.85 -> $52.
    r = sw('mississippi', 2000, 'biweekly', 'single')
    assert r['taxable'] == 43700.0 and r['annual_tax'] == 1348.0 and r['withholding'] == 52.0
    # Married, spouse not working, 2 dependents, monthly $5,000: $60,000 -
    # ($12,000 + $3,000) - $4,600 = $40,400; x 4% over $10,000 = $1,216; / 12 = $101.33 -> $101.
    r = sw('mississippi', 5000, 'monthly', 'married', 2)
    assert r['exemption_total'] == 15000 and r['annual_tax'] == 1216.0 and r['withholding'] == 101.0
    # Both spouses working: $2,300 deduction, $6,000 exemption (even split assumed).
    r = sw('mississippi', 1000, 'weekly', 'married', 0, both_working=True)
    assert r['standard_deduction'] == 2300 and r['base_exemption'] == 6000
    # Head of family $9,500 + one age-65 box: weekly $900 -> $46,800 - $11,000 - $3,400.
    r = sw('mississippi', 900, 'weekly', 'hoh', 0, extra_allowances=1)
    assert r['exemption_total'] == 11000 and r['taxable'] == 32400.0
    assert sw('mississippi', 300, 'weekly', 'single')['withholding'] == 0.0
    # A full year of wages withheld = the verified 2026 Mississippi tax on the same
    # income (data/states.json: same deduction, exemption, 4% over $10,000).
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'mississippi')
    for wages, filing in ((2000, 'single'), (3500, 'married'), (900, 'single'), (6000, 'married')):
        annual = sw('mississippi', wages, 'biweekly', filing)['annual_tax']
        assert abs(annual - taxcalc.state_income_tax(wages * 26, filing, st)['tax']) < 0.01, (wages, filing)


def test_mississippi_paycheck_page():
    html = client.get('/paycheck-calculator/mississippi').get_data(as_text=True)
    assert 'Computer%20Payroll%20Flowchart' in html and 'Form 89-350' in html
    assert 'name="allowances"' in html and 'name="extra_allowances"' in html and 'name="both_working"' in html
    # Example: $20/hour x 40 x 2 = $1,600 biweekly single: $41,600 - $8,300 =
    # $33,300; $23,300 x 4% = $932; / 26 = $35.85 -> $36.
    assert '$33,300.00' in html and '$932.00' in html and '$35.85' in html and '$36.00' in html
    assert '/paycheck-calculator/mississippi' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/mississippi<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_ct_tpg211_hand_checked_and_matches_state_tax():
    sw = taxcalc.state_withholding
    # $2,500 biweekly single (Code F): $65,000; Table A $0; Table B $2,000 + 5.5% x
    # $15,000 = $2,825; Table C (61,500-66,500] $50; Table D $0; Table E 0 -> $2,875 / 26.
    r = sw('connecticut', 2500, 'biweekly', 'single')
    assert r['code'] == 'F' and r['initial_tax'] == 2825.0 and r['addback'] == 50
    assert r['annual_tax'] == 2875.0 and r['withholding'] == 110.58
    # $1,500 monthly single: $18,000 - $15,000 = $3,000 x 2% = $60; Table E
    # (15,000-18,800] .75 -> $15 a year.
    r = sw('connecticut', 1500, 'monthly', 'single')
    assert r['exemption'] == 15000 and r['credit'] == 0.75 and r['annual_tax'] == 15.0
    # Table boundaries are "more than / up to or equal": $24,000 code A keeps $12,000.
    assert sw('connecticut', 1000, 'semimonthly', 'married', both_working=True)['exemption'] == 12000
    assert sw('connecticut', 1000, 'semimonthly', 'married', both_working=True)['code'] == 'A'
    assert sw('connecticut', 1000, 'semimonthly', 'married')['code'] == 'C'
    assert sw('connecticut', 1000, 'semimonthly', 'hoh')['code'] == 'B'
    # Spot cells copied from TPG-211 (Rev. 12/25).
    ct = taxcalc.RULES['state_withholding']['connecticut']
    assert [56000, 1000] in ct['table_a_exemption']['B'] and [71000, 1000] in ct['table_a_exemption']['C']
    assert [345000, 2860] in ct['table_d_recapture']['ADF'] and [500000, 2950] in ct['table_d_recapture']['ADF']
    assert [552000, 4460] in ct['table_d_recapture']['B'] and [1000000, 5900] in ct['table_d_recapture']['C']
    assert ct['table_d_recapture']['C'][-1] == [None, 6800] and ct['table_c_phaseout_addback']['F'][-1] == [None, 250]
    assert [64500, 0.01] in ct['table_e_credit']['F'] and [100500, 0.01] in ct['table_e_credit']['C']
    # A year of withholding = the verified 2026 Connecticut tax on the same wages
    # (data/states.json, built from the statute): F = single, C = joint, B = HOH.
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'connecticut')
    for filing, weekly in (('single', (400, 800, 1500, 2500, 4000, 9000, 25000)),
                           ('married', (600, 1500, 3000, 6000, 9000, 30000)),
                           ('hoh', (700, 1500, 2500, 5000, 12000))):
        for w in weekly:
            got = sw('connecticut', w, 'weekly', filing)['annual_tax']
            assert abs(got - taxcalc.state_income_tax(w * 52, filing, st)['tax']) < 0.01, (filing, w)
    assert sw('connecticut', 200, 'weekly', 'single')['withholding'] == 0.0


def test_connecticut_paycheck_page():
    html = client.get('/paycheck-calculator/connecticut').get_data(as_text=True)
    assert 'tpg-211_1225.pdf' in html and 'Form CT-W4' in html and 'name="both_working"' in html
    assert 'name="allowances"' not in html and 'name="extra_allowances"' not in html
    assert '$2,825.00' in html and '$2,875.00' in html and '$110.58' in html and 'Code F' in html
    assert '/paycheck-calculator/connecticut' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/connecticut<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_mt_matches_guide_examples_wage_brackets_and_2026_law():
    sw = taxcalc.state_withholding
    # Guide (V4 Nov 2025) examples: semimonthly 1a $1,375 -> $33; biweekly
    # line 2 $2,950 -> $86 + 5.65% x $504 = $114.48 -> $114; weekly 1a $475 ->
    # $8; semimonthly 1b $1,375 -> $2; biweekly 1b $5,950 -> $232.
    r = sw('montana', 1375, 'semimonthly', 'single')
    assert r['exact'] == 33.09 and r['withholding'] == 33.0
    r = sw('montana', 2950, 'biweekly', 'married', both_working=True)
    assert r['column'] == 'single' and r['exact'] == 114.48 and r['withholding'] == 114.0
    assert sw('montana', 475, 'weekly', 'single')['withholding'] == 8.0
    assert sw('montana', 1375, 'semimonthly', 'married')['withholding'] == 2.0
    assert sw('montana', 5950, 'biweekly', 'married')['withholding'] == 232.0
    assert sw('montana', 300, 'weekly', 'single')['withholding'] == 0.0
    assert sw('montana', 2000, 'monthly', 'hoh')['column'] == 'hoh'
    # Wage-bracket cells (top of range; the guide's tables round up): our
    # nearest-dollar formula is within $1 of every printed cell.
    mt = taxcalc.RULES['state_withholding']['montana']
    cells = [('monthly', 1400, 3, 0, 0), ('monthly', 2100, 36, 0, 5), ('monthly', 5250, 184, 121, 153),
             ('monthly', 5500, 199, 133, 164), ('semimonthly', 1100, 21, 0, 5),
             ('biweekly', 2500, 90, 60, 74), ('biweekly', 2600, 95, 64, 79),
             ('weekly', 320, 1, 0, 0), ('weekly', 1100, 38, 23, 30)]
    for freq, top, s, m, h in cells:
        for col, want in (('single', s), ('married', m), ('hoh', h)):
            got = sw('montana', top, freq, col)['withholding']
            assert abs(got - want) <= 1, (freq, top, col, got, want)
    # Annual tables = 2026 law: federal standard deduction (rules_2026.json)
    # + Montana's 4.7% band ($47,500 / $95,000 / $71,250, data/states.json).
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'montana')
    std = taxcalc.RULES['standard_deduction']
    for col in ('single', 'married', 'hoh'):
        ann = mt['annual_tables'][col]
        band = st['brackets'][col][0][1]
        assert ann[1][0] == std[col] and ann[2][0] == std[col] + band
        assert abs(ann[2][2] - band * 0.047) <= 0.5 and ann[2][1] == st['brackets'][col][1][2]
        # per-period thresholds = annual / periods, to the dollar
        for freq, n in taxcalc.RULES['withholding_pub15t']['pay_periods'].items():
            rows = mt['rate_tables'][col][freq]
            assert abs(rows[1][0] - ann[1][0] / n) <= 1 and abs(rows[2][0] - ann[2][0] / n) <= 1
            assert abs(rows[2][2] - ann[2][2] / n) <= 1


def test_montana_paycheck_page():
    html = client.get('/paycheck-calculator/montana').get_data(as_text=True)
    assert 'Montana_Employer_and_Information_Agent_Guide_with_Tax_Tables.pdf' in html
    assert 'Form MW-4' in html and 'name="allowances"' not in html and 'name="both_working"' in html
    # Example: $52,000 biweekly single: 4.7% x ($2,000 - $619) = $64.91 -> $65.
    assert '$64.91' in html and '$65.00' in html
    assert '/paycheck-calculator/montana' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/montana<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_nm_fyi104_example_printed_weekly_table_and_2026_law():
    sw = taxcalc.state_withholding
    nm = taxcalc.RULES['state_withholding']['new-mexico']
    # FYI-104 (Rev. 11/2025) example: $1,000 weekly, married: $12.77 + 4.3% x
    # ($1,000 - $790) = $21.80.
    r = sw('new-mexico', 1000, 'weekly', 'married')
    assert (r['row_over'], r['row_plus'], r['withholding']) == (790, 12.77, 21.80)
    assert sw('new-mexico', 500, 'weekly', 'married')['withholding'] == 3.49
    assert sw('new-mexico', 300, 'weekly', 'married')['withholding'] == 0.0
    # Printed Table 1 weekly married (over, base) rows = annual Table 7 / 52.
    printed = [(310, 0), (463, 2.31), (617, 7.23), (790, 12.77), (1098, 26.00), (1271, 33.44),
               (1963, 65.98), (2233, 78.63), (6367, 281.23)]
    n = 52
    got = [(int(math.floor(o / n + 0.5)), round(b / n, 2)) for o, _, b in nm['annual_tables']['married'][1:]]
    assert got == printed
    # Weekly zero brackets single $155, HOH $232; monthly single $671.
    assert sw('new-mexico', 1, 'weekly', 'single')['zero_up_to'] == 155
    assert sw('new-mexico', 1, 'weekly', 'hoh')['zero_up_to'] == 232
    assert sw('new-mexico', 1, 'monthly', 'single')['zero_up_to'] == 671
    # Annual table: each base = previous base + rate x width; zero bracket =
    # half the 2026 federal standard deduction; rate bands = NM 2026 brackets
    # (HB 252, data/states.json; head of household uses the joint widths).
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'new-mexico')
    std = taxcalc.RULES['standard_deduction']
    for col in ('single', 'married', 'hoh'):
        rows = nm['annual_tables'][col]
        assert rows[1][0] == std[col] / 2
        for a, b in zip(rows[1:], rows[2:]):
            assert abs(a[2] + a[1] * (b[0] - a[0]) - b[2]) < 0.01
        starts = {}
        for o, rate, _ in rows[1:]:
            starts.setdefault(rate, o - rows[1][0])
        law = {rate: lo for lo, hi, rate in st['brackets'][col]}
        assert starts == law, col


def test_new_mexico_paycheck_page():
    html = client.get('/paycheck-calculator/new-mexico').get_data(as_text=True)
    assert 'FYI-104' in html and 'name="allowances"' not in html
    assert 'New Mexico uses the same form' in html
    # Example: $48,000 biweekly single: $44.83 + 4.7% x ($1,846.15 - $1,598) = $56.49.
    assert '$1,598' in html and '$44.83' in html and '$56.49' in html
    assert '/paycheck-calculator/new-mexico' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/new-mexico<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_de_matches_guide_examples_and_statute_table():
    sw = taxcalc.state_withholding
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    # Employer's Guide sec. 17 examples, $25,000 a year: single 1 allowance
    # $722; married joint 3 allowances $339; married separate ($3,250) 2
    # allowances $612; per-period amounts as printed.
    want = {('single', 1): (722, {'weekly': 13.88, 'biweekly': 27.77, 'semimonthly': 30.08, 'monthly': 60.17}),
            ('married', 3): (339, {'weekly': 6.52, 'biweekly': 13.04, 'semimonthly': 14.13, 'monthly': 28.25}),
            ('single', 2): (612, {'weekly': 11.77, 'biweekly': 23.54, 'semimonthly': 25.50, 'monthly': 51.00})}
    for (filing, allow), (annual, per) in want.items():
        for freq, amt in per.items():
            r = sw('delaware', 25000 / periods[freq], freq, filing, allow)
            assert r['annual_tax'] == annual and r['withholding'] == amt, (filing, allow, freq, r)
    r = sw('delaware', 25000 / 52, 'weekly', 'single', 1)
    assert r['taxable'] == 21750 and r['tax'] == 832.0
    assert sw('delaware', 25000 / 52, 'weekly', 'married', 3)['tax'] == 669.0
    assert sw('delaware', 100, 'weekly', 'single', 5)['withholding'] == 0.0
    assert sw('delaware', 1000, 'weekly', 'hoh', 1)['standard_deduction'] == 3250
    # Table = Delaware law as stored for the state tax engine (data/states.json,
    # 30 Del. C. 1102(a)(14), 1108, 1110): starts, rates, cumulative bases.
    de = taxcalc.RULES['state_withholding']['delaware']
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'delaware')
    assert [(b[0], b[1]) for b in de['brackets']] == [(lo, rate) for lo, hi, rate in st['brackets']['single']]
    for a, b in zip(de['brackets'], de['brackets'][1:]):
        assert abs(a[2] + a[1] * (b[0] - a[0]) - b[2]) < 0.01
    assert de['standard_deduction'] == {'single': st['std_deduction']['single'], 'married': st['std_deduction']['married']}
    assert de['personal_credit'] == st['personal_credit']['single']


def test_delaware_paycheck_page():
    html = client.get('/paycheck-calculator/delaware').get_data(as_text=True)
    assert 'section1.shtml' in html and 'Delaware W-4' in html and 'name="allowances"' in html
    assert 'name="extra_allowances"' not in html and 'Wilmington' in html
    # Example: $55,000 biweekly single, 1 allowance: $2,115.38 x 26 = $54,999.88;
    # - $3,250 = $51,749.88; $1,001 + 5.55% x $26,749.88 = $2,485.62; - $110 =
    # $2,375.62; / 26 = $91.37.
    assert '$51,749.88' in html and '$2,375.62' in html and '$91.37' in html
    assert '/paycheck-calculator/delaware' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/delaware<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_wv_it100_tables_match_wage_brackets_and_sb392():
    sw = taxcalc.state_withholding
    wv = taxcalc.RULES['state_withholding']['west-virginia']
    # Hand-worked: $2,000 biweekly, 1 exemption: $1,923.08 taxable. One earner:
    # $42.54 + 4.22% x $385.08 = $58.79 -> $59. Two earner: $56.27 + 4.58% x
    # $192.08 = $65.07 -> $65.
    r = sw('west-virginia', 2000, 'biweekly', 'single', 1, both_working=True)
    assert r['net'] == 1923.08 and r['exact'] == 58.79 and r['withholding'] == 59.0
    r = sw('west-virginia', 2000, 'biweekly', 'single', 1)
    assert r['column'] == 'two_earner' and r['exact'] == 65.07 and r['withholding'] == 65.0
    # IT-100.2B (March 2026) wage-bracket cells (0/1/2 exemptions), formula at
    # the row midpoint within $1.
    cells = [('weekly', True, 500, 510, (13, 12, 11)), ('weekly', True, 600, 610, (16, 15, 14)),
             ('biweekly', True, 1520, 1620, (44, 41, 39)), ('biweekly', True, 2420, 2520, (82, 79, 75)),
             ('biweekly', False, 1520, 1620, (49, 46, 43)), ('biweekly', False, 2020, 2120, (72, 68, 65)),
             ('biweekly', False, 2420, 2520, (90, 87, 83)), ('semimonthly', True, 1480, 1580, (42, 39, 37)),
             ('semimonthly', False, 1480, 1580, (46, 43, 39)), ('monthly', True, 2100, 2140, (54, 49, 44)),
             ('monthly', False, 2020, 2060, (55, 49, 44)), ('monthly', False, 2100, 2140, (57, 52, 47))]
    for freq, one, lo, hi, want in cells:
        for ex, amt in enumerate(want):
            got = sw('west-virginia', (lo + hi) / 2, freq, 'single', ex, both_working=one)['withholding']
            assert abs(got - amt) <= 1, (freq, one, lo, ex, got, amt)
    # Tables follow SB 392: one-earner annual starts = 2026 brackets
    # (data/states.json); two-earner = 75% of them; same rates; bases
    # cumulative; per-period rows = annual / periods within $1.
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'west-virginia')
    law = st['brackets']['single']
    one, two = wv['annual_tables']['one_earner'], wv['annual_tables']['two_earner']
    assert [(r[0], r[1]) for r in one] == [(lo, rate) for lo, hi, rate in law]
    assert [r[0] for r in two] == [lo * 0.75 for lo, hi, rate in law]
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    for col, ann in (('one_earner', one), ('two_earner', two)):
        for a, b in zip(ann, ann[1:]):
            assert abs(a[2] + a[1] * (b[0] - a[0]) - b[2]) < 0.01
        for freq, n in periods.items():
            for a, b in zip(ann, wv['rate_tables'][col][freq]):
                assert abs(a[0] / n - b[0]) <= 1 and abs(a[2] / n - b[2]) <= 0.02 and a[1] == b[1]
            assert abs(wv['exemption'][freq] - 2000 / n) < 0.01


def test_west_virginia_paycheck_page():
    html = client.get('/paycheck-calculator/west-virginia').get_data(as_text=True)
    assert 'it100.2a.pdf' in html and 'WV/IT-104' in html and 'name="allowances"' in html
    assert 'name="both_working"' in html and 'name="extra_allowances"' not in html
    # Example: $52,000 biweekly single, 1 exemption, two earner table: $65.07 -> $65.
    assert '$1,923.08' in html and '$65.07' in html and '$65.00' in html
    assert '/paycheck-calculator/west-virginia' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/west-virginia<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_nd_annual_method_matches_booklet_wage_brackets_and_2026_law():
    sw = taxcalc.state_withholding
    nd = taxcalc.RULES['state_withholding']['north-dakota']
    # Hand-worked: $1,800 weekly single: 93,600 - 57,625 = 35,975 x 1.95% =
    # 701.51 / 52 = 13.49 -> $13 (the booklet's printed example says $14; its
    # table math and wage-bracket table give $13; see table_note).
    r = sw('north-dakota', 1800, 'weekly', 'single')
    assert r['annual_tax'] == 701.51 and r['exact'] == 13.49 and r['withholding'] == 13.0
    # 2026 booklet Section 2 wage-bracket cells (formula at the row midpoint).
    cells = [('weekly', 'married', 1775, 1800, 13), ('weekly', 'hoh', 1775, 1800, 5),
             ('weekly', 'single', 1775, 1800, 13), ('weekly', 'single', 1800, 1825, 14),
             ('weekly', 'hoh', 2000, 2025, 10), ('biweekly', 'single', 4225, 4250, 39),
             ('monthly', 'hoh', 8750, 8800, 44)]
    for freq, f, lo, hi, want in cells:
        assert sw('north-dakota', (lo + hi) / 2, freq, f)['withholding'] == want, (freq, f, lo)
    # Base amounts are cumulative; 0% part = 2026 0% bracket + half the federal
    # standard deduction; single/HOH 1.95% band = the 2026 tax brackets
    # (data/states.json); married band = half the joint band.
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'north-dakota')
    std = taxcalc.RULES['standard_deduction']
    for col, rows in nd['annual_tables'].items():
        assert abs(rows[1][1] * (rows[2][0] - rows[1][0]) - rows[2][2]) < 0.01
        b = st['brackets'][col]
        if col == 'married':
            assert rows[1][0] == b[1][0] / 2 + std['married'] / 2
            assert rows[2][0] - rows[1][0] == (b[2][0] - b[1][0]) / 2
        else:
            assert rows[1][0] == b[1][0] + std[col] / 2
            assert rows[2][0] - rows[1][0] == b[2][0] - b[1][0]
    assert sw('north-dakota', 1000, 'biweekly', 'single')['withholding'] == 0.0


def test_ri_percentage_method_matches_booklet_example_and_wage_brackets():
    sw = taxcalc.state_withholding
    ri = taxcalc.RULES['state_withholding']['rhode-island']
    # Booklet example: $2,195 weekly, 1 exemption: $2,175.77; $59.18 + 4.75% x
    # $597.77 = $87.57.
    r = sw('rhode-island', 2195, 'weekly', 'single', 1)
    assert r['net'] == 2175.77 and r['withholding'] == 87.57
    # Wage-bracket cells (row midpoint), 0/1/2 exemptions.
    cells = [('weekly', 600, 610, (22.69, 21.97, 21.25)), ('biweekly', 1200, 1220, (45.38, 43.93, 42.49)),
             ('monthly', 2400, 2440, (90.75, 87.63))]
    for freq, lo, hi, want in cells:
        for ex, amt in enumerate(want):
            assert sw('rhode-island', (lo + hi) / 2, freq, 'married', ex)['withholding'] == amt
    # Exemptions vanish over $290,800 a year.
    r = sw('rhode-island', 12000, 'biweekly', 'single', 2)
    assert r['phased_out'] and r['exemption_total'] == 0
    # Annual table = 2026 RI tax schedule (data/states.json); per-period rows =
    # annual / periods (starts to the dollar, bases within 1 cent); exemption =
    # $1,000 / periods.
    st = next(s for s in json.load(open('data/states.json'))['states'] if s['slug'] == 'rhode-island')
    assert [(r[0], r[1]) for r in ri['annual_table']] == [(lo, rate) for lo, hi, rate in st['brackets']['single']]
    periods = taxcalc.RULES['withholding_pub15t']['pay_periods']
    for freq, rows in ri['rate_tables'].items():
        n = periods[freq]
        assert abs(ri['exemption'][freq] - 1000 / n) < 0.01
        for a, b in zip(ri['annual_table'], rows):
            assert abs(a[0] / n - b[0]) <= 0.5 and a[1] == b[1]
        # base amounts are cumulative over the printed (rounded) row starts
        for a, b in zip(rows, rows[1:]):
            assert abs(a[2] + a[1] * (b[0] - a[0]) - b[2]) <= 0.01


def test_north_dakota_paycheck_page():
    html = client.get('/paycheck-calculator/north-dakota').get_data(as_text=True)
    assert '2026-income-tax-withholding-rates-booklet.pdf' in html
    assert 'name="allowances"' not in html and 'no allowances' in html
    # Example: $75,000 biweekly single: $75,000.12 a year; $338.81; $13.03 -> $13.
    assert '$75,000.12' in html and '$338.81' in html and '$13.03' in html and '$13.00' in html
    assert '/paycheck-calculator/north-dakota' in client.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/north-dakota<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_rhode_island_paycheck_page():
    html = client.get('/paycheck-calculator/rhode-island').get_data(as_text=True)
    assert '2026%20Withholding%20Tax%20Booklet.pdf' in html and 'Form RI W-4' in html
    assert 'name="allowances"' in html and 'name="extra_allowances"' not in html
    # Example: $52,000 biweekly, 1 exemption: $2,000 - $38.46 = $1,961.54 x 3.75% = $73.56.
    assert '$1,961.54' in html and '$73.56' in html
    # TDI 1.1% of $2,000 = $22.00
    assert 'Temporary Disability Insurance' in html and '$22.00' in html
    assert '/paycheck-calculator/rhode-island<' in client.get('/sitemap.xml').get_data(as_text=True)


def test_ma_circular_m_matches_wage_brackets_and_page():
    # Circular M (Rev. 12/25) wage-bracket cells, as printed; bracket midpoint.
    sw = taxcalc.state_withholding
    cells = [('weekly', 150, 160, [7.16, 2.93, 1.96, 1.00, .04, 0]),
             ('weekly', 500, 510, [23.33, 19.10, 18.13, 17.17, 16.21, 15.25]),
             ('weekly', 1000, 1010, [48.33, 44.10, 43.13, 42.17, 41.21, 40.25]),
             ('weekly', 1160, 1170, [56.33, 52.10, 51.13, 50.17, 49.21, 48.25]),
             ('biweekly', 2000, 2020, [96.65, 88.19, 86.27, 84.35, 82.42, 80.50, 78.58, 76.65, 74.73, 72.81, 70.88]),
             ('semimonthly', 2000, 2020, [96.33, 87.17, 85.08, 83.00, 80.92, 78.83, 76.75, 74.67, 72.58, 70.50, 68.42]),
             ('monthly', 2000, 2040, [93.27, 74.94, 70.77, 66.61, 62.44, 58.27, 54.11, 49.94, 45.77, 41.61, 37.44]),
             ('monthly', 4000, 4040, [192.67, 174.33, 170.17, 166.00, 161.83, 157.67, 153.50, 149.33, 145.17, 141.00, 136.83])]
    for freq, lo, hi, row in cells:
        for n, want in enumerate(row):
            assert sw('massachusetts', (lo + hi) / 2, freq, 'single', n)['withholding'] == want, (freq, lo, n)
    # Steps 6-7: HOH $2.31 and blind $2.12 a week come off the tax (weekly table notes)
    assert sw('massachusetts', 1005, 'weekly', 'hoh', 1, 1)['withholding'] == round(44.10 - 2.31 - 2.12, 2)
    # floor: 1+ exemption and under $308 biweekly -> nothing withheld
    assert sw('massachusetts', 300, 'biweekly', 'single', 1)['withholding'] == 0.0
    assert sw('massachusetts', 300, 'biweekly', 'single', 0)['withholding'] > 0
    # 4% surtax line: 9% on yearly amount over $1,107,750
    r = sw('massachusetts', 50000, 'biweekly', 'single', 1)
    annual = (50000 - 2000 / 26) * 26 - 4400
    assert r['surtax'] and r['annual_tax'] == round(1107750 * 0.05 + (annual - 1107750) * 0.09, 2)
    h = client.get('/paycheck-calculator/massachusetts').get_data(as_text=True)
    assert 'Circular M' in h and '$112.69' in h and 'Massachusetts Paid Family and Medical Leave' in h


# R99: South Carolina 2027 (WH-1603F Rev. 10/28/26; WH-1603 Rev. 11/19/26).
def test_south_carolina_2027_formula_example():
    # WH-1603F 2027 example: $1,000 a week, 3 allowances -> taxable $41,500.00,
    # yearly tax $1,550.35, weekly $29.81.
    r = taxcalc.state_withholding('south-carolina', 1000, 'weekly', 'single', 3, year=2027)
    assert r['annual_wages'] == 52000.00 and r['allowance_total'] == 6750.00
    assert r['sciad'] == 3750.00 and r['taxable'] == 41500.00
    assert r['annual_tax'] == 1550.35 and r['withholding'] == 29.81
    # filing status does not change it; no 2026 rule (old 3%/6% tables not used)
    assert taxcalc.state_withholding('south-carolina', 1000, 'weekly', 'married', 3, year=2027)['withholding'] == 29.81
    assert taxcalc.state_withholding('south-carolina', 1000, 'weekly', 'single', 3, year=2026) is None


def test_south_carolina_2027_weekly_table_cells():
    # WH-1603 2027 weekly table rows read 2026-12-14: the formula at the row's
    # upper wage, rounded to the dollar, equals the printed cell.
    cells = {(1180, 0): 50, (1180, 1): 44, (1180, 2): 41, (1180, 3): 39,
             (1220, 0): 52, (1220, 1): 46, (1220, 2): 44, (1220, 3): 41}
    for (wage, allow), cell in cells.items():
        w = taxcalc.state_withholding('south-carolina', wage, 'weekly', 'single', allow, year=2027)['withholding']
        assert math.floor(w + 0.5) == cell, (wage, allow, w)


def test_south_carolina_zero_allowances_and_low_bracket():
    # Zero allowances: no allowance and no SCIAD. 0-30 row: $1 at 0 allowances.
    r = taxcalc.state_withholding('south-carolina', 30, 'weekly', 'single', 0, year=2027)
    assert r['sciad'] == 0 and r['allowance_total'] == 0
    assert r['row_rate'] == 0.0199 and math.floor(r['withholding'] + 0.5) == 1
    # SCIAD is 10% of yearly wages below the $3,750 cap
    r = taxcalc.state_withholding('south-carolina', 500, 'biweekly', 'single', 1, year=2027)
    assert r['sciad'] == 1300.00 and r['taxable'] == 13000 - 2250 - 1300


def test_south_carolina_paycheck_page_is_2027_only():
    c = app.test_client()
    html = c.get('/paycheck-calculator/south-carolina').get_data(as_text=True)
    assert 'South Carolina Paycheck Calculator (2027)' in html
    assert '$29.81' in html and '$41,500.00' in html and '$1,550.35' in html
    assert 'WH1603F_2027.pdf' in html and 'see 2026' not in html
    # ?year=2026 still shows 2027 (no 2026 page with the old rates)
    html = c.get('/paycheck-calculator/south-carolina?year=2026').get_data(as_text=True)
    assert 'South Carolina Paycheck Calculator (2027)' in html
    hub = c.get('/paycheck-calculator').get_data(as_text=True)
    assert '/paycheck-calculator/south-carolina' in hub and '2027 tables (pay from Jan. 1, 2027)' in hub
    assert '/paycheck-calculator/south-carolina' in c.get('/sitemap.xml').get_data(as_text=True)
