import taxcalc
from app import app


def test_weighted_rate_backlog_example():
    # 29 CFR 778.115: (30 x $15 + 15 x $20) / 45 h = $16.67; 5 OT h x $8.33
    w = taxcalc.weighted_overtime([(15.0, 30.0), (20.0, 15.0)])
    assert w['straight'] == 750.00
    assert round(w['regular_rate'], 2) == 16.67
    assert w['ot_hours'] == 5
    assert w['premium'] == round(750 / 45 * 0.5 * 5, 2) == 41.67
    assert w['total'] == 791.67
    assert w['qualified_premium'] == w['premium']


def test_778_110_example():
    # 29 CFR 778.110(b): $598 straight time for 46 h -> $13 rate, total $637
    w = taxcalc.weighted_overtime([(598 / 46, 46.0)])
    assert round(w['regular_rate'], 2) == 13.00
    assert w['total'] == 637.00


def test_under_40_no_premium_and_single_rate_matches_simple():
    assert taxcalc.weighted_overtime([(20.0, 25.0), (30.0, 10.0)])['premium'] == 0
    simple = taxcalc.overtime_pay(25.0, 40.0, 10.0)
    w = taxcalc.weighted_overtime([(25.0, 50.0)])
    assert w['total'] == simple['total']
    assert w['qualified_premium'] == simple['qualified_premium']


def test_page_renders_example_and_user_mode():
    c = app.test_client()
    html = c.get('/overtime-calculator').get_data(as_text=True)
    assert 'id="two-rates"' in html and '$16.67' in html and '$791.67' in html
    html = c.get('/overtime-calculator?mode=multi&r1=10&h1=44.5&r2=8&h2=8&weeks=1').get_data(as_text=True)
    assert '$509.00' in html and '$9.70' in html and '$60.60' in html
