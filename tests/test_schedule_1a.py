"""Schedule 1-A guide (/schedule-1-a). Line numbers: IRS draft 2026 Schedule 1-A."""
from app import app
import taxcalc
from taxcalc import schedule_1a

client = app.test_client()


def test_worked_example_by_hand():
    # Single, MAGI $108,400, tips $3,200, overtime $6,000, car interest $2,400, born 1960.
    L = schedule_1a('single', 108400, 3200, 6000, 2400, 1)
    assert L['12'] == 0 and L['15'] == 3200          # under $150,000: full tips
    assert L['24'] == 0 and L['27'] == 6000          # full overtime
    assert L['33'] == 8400 and L['34'] == 9          # 8.4 rounded UP
    assert L['35'] == 1800 and L['36'] == 600        # 2,400 - 9 x 200
    assert L['39'] == 33400 and L['40'] == 2004 and L['41'] == 3996  # 6,000 - 6% x 33,400
    assert L['43'] == 3996 and L['44'] == 13796


def test_phaseouts_round_down_for_tips_and_overtime():
    # MAGI $158,400 single: excess 8,400 -> 8 (down) -> $800 off tips and overtime.
    L = schedule_1a('single', 158400, 3200, 6000, 0, 0)
    assert L['13'] == 8 and L['15'] == 2400 and L['25'] == 8 and L['27'] == 5200
    # caps: tips $25,000 any status; overtime $12,500 single / $25,000 joint
    assert schedule_1a('married', 100000, 40000, 40000)['9'] == 25000
    assert schedule_1a('married', 100000, 0, 40000)['21'] == 25000
    assert schedule_1a('single', 100000, 0, 40000)['21'] == 12500


def test_lines_agree_with_engine():
    for f, magi in [('single', 90000), ('single', 171234), ('married', 312500), ('hoh', 160999)]:
        L = schedule_1a(f, magi, 9000, 14000, 7000, 2 if f == 'married' else 1)
        t, o = taxcalc.RULES['no_tax_on_tips'], taxcalc.RULES['no_tax_on_overtime']
        assert L['15'] == taxcalc._phaseout_per_1000(min(9000, t['cap']), magi, t['phaseout_start'][f], 100)
        assert L['27'] == taxcalc._phaseout_per_1000(min(14000, o['cap'][f]), magi, o['phaseout_start'][f], 100)
        assert L['36'] == taxcalc.car_loan_interest_deduction(7000, magi, f)
        n = 2 if f == 'married' else 1
        assert abs(L['43'] - n * taxcalc.senior_deduction_per_person(magi, f)) < 0.01


def test_page_renders_example_in_raw_html():
    html = client.get('/schedule-1-a').get_data(as_text=True)
    assert '<h1' in html and 'Schedule 1-A (2026)' in html
    for s in ['$13,796', '$3,996', '$600', '$1,800', 'line 13a', 'DRAFT—NOT FOR FILING',
              'code “TP”' if False else 'box 12, code &#34;TP&#34;']:
        assert s in html, s
    assert 'irs.gov/pub/irs-dft/f1040s1a--dft.pdf' in html
    assert 'https://www.statestaxcalc.com/schedule-1-a' in client.get('/sitemap.xml').get_data(as_text=True)
