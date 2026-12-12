"""R32: California rate table from states.json, BHST note, SDI link."""
from app import app

client = app.test_client()


def test_ca_rate_table_bhst_and_sdi():
    h = client.get('/tax-calculator/california').get_data(as_text=True)
    sec = h.split('id="state-rates"', 1)[1].split('</section>', 1)[0]
    # single 8% row from FTB 2026 schedule X
    assert '$59,498 – $75,197' in sec
    assert 'data-bhst' in sec and 'Behavioral Health Services Tax' in sec
    assert 'href="/paycheck-calculator/california"' in sec and '1.3%' in sec
    assert 'data-bhst' not in client.get('/tax-calculator/oregon').get_data(as_text=True)
