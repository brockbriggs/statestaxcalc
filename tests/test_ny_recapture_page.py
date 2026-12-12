"""R31: NY rate table + recapture explainer on /tax-calculator/new-york."""
import re
from app import app

client = app.test_client()


def test_ny_rate_table_and_recapture_example():
    h = client.get('/tax-calculator/new-york').get_data(as_text=True)
    assert 'id="state-rate-table"' in h
    sec = h.split('id="ny-recapture"', 1)[1].split('</section>', 1)[0]
    # $150,000 MFJ: 150,000 - 107,650 = 42,350 / 50,000 = 0.8470
    assert '$42,350' in sec and '0.8470' in sec
    # 133,950 taxable (150,000 - 16,050) x 5.4% = 7,233.30
    assert '$133,950 × 5.4% = $7,233.30' in sec
    table = float(re.search(r'Tax from the rate schedule: \$([\d,]+\.\d\d)', sec).group(1).replace(',', ''))
    rec = float(re.search(r'Recapture: \$[\d,\.]+ × 0\.8470 = \$([\d,]+\.\d\d)', sec).group(1).replace(',', ''))
    assert abs(rec - round((7233.30 - table) * 0.847, 2)) < 0.01
    assert '$282' in h  # same rounded recapture as the example math line
    # one worksheet band row, married: over $161,550 -> base $333, incremental $807
    assert '<td>$161,550</td><td class="text-end">$333</td><td class="text-end">$807</td>' in sec
    assert 'it2105i.pdf' in sec


def test_only_on_new_york():
    assert 'id="ny-recapture"' not in client.get('/tax-calculator/new-jersey').get_data(as_text=True)
