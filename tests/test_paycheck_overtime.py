"""R66: overtime hours in the hourly paycheck form on /paycheck-calculator. Hand-checked."""
import app as appmod

URL = '/paycheck-calculator?pay_type=hourly&rate=25&hours=40&overtime=10&frequency=weekly&filing=single&state=texas'


def test_hourly_overtime_gross_and_withholding():
    html = appmod.app.test_client().get(URL).get_data(as_text=True)
    # gross: 25 x 40 + 25 x 1.5 x 10 = 1,000 + 375 = 1,375
    assert '$1,375.00' in html
    # Pub. 15-T 2026 weekly single: 1,375 x 52 = 71,500 - 8,600 = 62,900;
    # row 57,900: 5,800 + 22% x 5,000 = 6,900 / 52 = 132.69
    assert '−$132.69' in html
    # SS 6.2% = 85.25, Medicare 1.45% = 19.94; net 1,137.12
    assert '$1,137.12' in html
    assert 'id="hub-ot-note"' in html and 'no-tax-on-overtime-calculator?filing=single&amp;wages=71500' in html


def test_no_note_without_overtime():
    html = appmod.app.test_client().get(URL.replace('overtime=10', 'overtime=0')).get_data(as_text=True)
    assert 'id="hub-ot-note"' not in html and '$1,000.00' in html
