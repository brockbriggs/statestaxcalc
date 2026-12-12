"""R36: 'Is overtime taxed in Texas?' on /paycheck-calculator/texas, hand-checked."""
from app import app

client = app.test_client()


def test_texas_overtime_section():
    h = client.get('/paycheck-calculator/texas').get_data(as_text=True)
    assert 'id="overtime">Is overtime taxed in Texas?' in h
    # 5 OT hours x $37.50 x 52 / 26 = $375.00 per biweekly check
    assert '$375.00' in h
    assert '$23.25' in h   # 6.2% Social Security on $375
    assert '$5.44' in h    # 1.45% Medicare on $375 (5.4375)
    assert '$45.00' in h   # 12% Worksheet 1A bracket x $375
    # premium 0.5 x $25 x 5 x 52 = $3,250; 12% bracket -> $390 at filing
    assert '$3,250' in h and '$390' in h
    assert 'href="/no-tax-on-overtime-calculator"' in h


def test_section_only_on_texas():
    assert 'data-tx-overtime' not in client.get('/paycheck-calculator/florida').get_data(as_text=True)
