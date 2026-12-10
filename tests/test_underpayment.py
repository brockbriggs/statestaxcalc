from app import app
import taxcalc

client = app.test_client()


def test_one_late_installment():
    # Required annual = min(90% x 12,000 = 10,800; 100% x 8,000) = 8,000 -> 2,000 a quarter.
    # Q1 paid $0 on Apr 15; Q2 $4,000 on Jun 15 pays Q1's 2,000 first (oldest first).
    # 2,000 x 6% x 61 days (Apr 15 -> Jun 15) / 365 = 20.05.
    r = taxcalc.underpayment_penalty(12000, 8000, 100000, 0, (0, 4000, 2000, 2000))
    assert r['installment'] == 2000
    assert len(r['chunks']) == 1 and r['chunks'][0]['days'] == 61
    assert r['penalty'] == 20.05


def test_example_quarters_and_rate_split():
    r = taxcalc.underpayment_penalty(12000, 8000, 100000, 0, (1000, 1000, 1000, 1000))
    c = r['chunks']
    # Q1 1,000 short Apr 15 -> Jun 15: 1,000 x 6% x 61/365 = 10.03
    assert (c[0]['amount'], c[0]['days'], c[0]['penalty']) == (1000, 61, 10.03)
    # Q2 1,000 Jun 15 -> Sep 15: 16 days at 6% + 76 at 7% = (0.96 + 5.32)/365 x 1,000 = 17.21
    assert (c[1]['days'], c[1]['penalty']) == (92, 17.21)
    # Q4 2,000 open Jan 15 -> Mar 31, 2027: 76 days x 8% = 2,000 x 0.08 x 76/365 = 33.32
    assert (c[-1]['amount'], c[-1]['days'], c[-1]['penalty']) == (2000, 76, 33.32)
    assert r['penalty'] == 182.41 and r['still_open'] == 4000


def test_withholding_even_and_small_tax():
    # 8,000 withheld = 2,000 each due date -> nothing short.
    assert taxcalc.underpayment_penalty(12000, 8000, 100000, 8000)['penalty'] == 0
    # Tax minus withholding under $1,000 -> no penalty.
    r = taxcalc.underpayment_penalty(10000, None, 0, 9500)
    assert r['small'] and r['penalty'] == 0
    # High prior AGI -> 110% of prior tax: min(10,800, 8,800) = 8,800.
    assert taxcalc.underpayment_penalty(12000, 8000, 200000)['installment'] == 2200


def test_page():
    html = client.get('/underpayment-penalty-calculator').get_data(as_text=True)
    assert '$182.41' in html and '$2,000' in html and 'not set yet' in html
    for s in ['govinfo.gov/link/uscode/26/6654', 'interest-rates-increase-for-the-first-quarter-of-2027',
              '8% for underpayments', 'section 6654 or 6655']:
        assert s in html, s
    html = client.get('/underpayment-penalty-calculator?current_tax=12000&prior_tax=8000&withholding=8000&q1=0&q2=0&q3=0&q4=0').get_data(as_text=True)
    assert '$0.00' in html
    assert '/underpayment-penalty-calculator<' in client.get('/sitemap.xml').get_data(as_text=True)
