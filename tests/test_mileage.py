"""IRS mileage rate 2026 page + deduction calculator (backlog R37)."""
import app
import taxcalc


def test_split_year_hand_checked():
    # 6,000 miles x $0.725 = $4,350; 6,000 x $0.76 = $4,560; total $8,910.
    m = taxcalc.mileage_deduction(6000, 6000, 50000, 'single')
    assert (m['deduction_h1'], m['deduction_h2'], m['deduction']) == (4350.0, 4560.0, 8910.0)
    # SE tax saved: 8,910 x 92.35% x 15.3% = 1,258.94
    assert m['saved_se_tax'] == 1258.94
    assert m['saved_total'] == round(m['saved_se_tax'] + m['saved_income_tax'], 2)


def test_rates_from_rules():
    mr = taxcalc.RULES['standard_mileage_rate']
    assert (mr['business_jan_jun'], mr['business_jul_dec']) == (0.725, 0.76)


def test_page_renders_example_and_input():
    c = app.app.test_client()
    t = c.get('/mileage-deduction-calculator').get_data(as_text=True)
    assert '$8,910.00' in t and '72.5¢' in t and '76¢' in t
    assert 'irs.gov' in t
    t = c.get('/mileage-deduction-calculator?miles_h1=100&miles_h2=200&profit=1000').get_data(as_text=True)
    assert '$224.50' in t  # 100 x 0.725 + 200 x 0.76


def test_in_sitemap():
    assert '/mileage-deduction-calculator' in app.app.test_client().get('/sitemap.xml').get_data(as_text=True)
