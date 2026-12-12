import taxcalc

R = taxcalc.RULES_2027['state_withholding']['missouri']


def test_dor_2027_example_married_spouse_works_monthly():
    # 2027 Missouri Withholding Tax Formula example: $35,000 a year, married,
    # spouse works, monthly -> taxable 18,400, "$57.00 Monthly".
    w = taxcalc.state_withholding('missouri', 35000 / 12, frequency='monthly',
                                  filing='married', both_working=True, year=2027)
    assert w['standard_deduction'] == 16600
    assert w['taxable'] == 18400.00
    # hand check: 6 bands of 1,392 at 2..4.5% + (18,400 - 9,744) x 4.7%
    hand = 1392 * (0.02 + 0.025 + 0.03 + 0.035 + 0.04 + 0.045) + 8656 * 0.047
    assert round(hand, 2) == w['annual_tax'] == 678.27
    assert w['withholding'] == R['example']['withholding'] == 57.0


def test_2027_columns_and_top_bracket():
    assert R['standard_deduction'] == {'single': 16600, 'spouse_works': 16600,
                                       'hoh': 24925, 'spouse_not_working': 33200}
    assert R['brackets'][-1] == [9744, 0.047]
    assert all(b[0] == 1392 * i for i, b in enumerate(R['brackets']))
    w = taxcalc.state_withholding('missouri', 2000, frequency='biweekly', filing='hoh', year=2027)
    taxable = 2000 * 26 - 24925
    tax = 1392 * 0.195 + (taxable - 9744) * 0.047
    assert w['withholding'] == float(int(tax / 26 + 0.5))


def test_2026_unchanged():
    w = taxcalc.state_withholding('missouri', 35000 / 12, frequency='monthly',
                                  filing='married', both_working=True)
    assert w['standard_deduction'] == 16100
