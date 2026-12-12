"""R33: every state tax page shows its own overtime/tips row from data/state_conformity.json."""
from app import app, STATES

client = app.test_client()


def test_block_on_all_51_pages():
    for s in STATES:
        h = client.get(f"/tax-calculator/{s['slug']}").get_data(as_text=True)
        assert f'data-conf-row="{s["slug"]}"' in h, s['slug']
        assert 'href="/states-that-tax-overtime-and-tips"' in h


def test_sourced_state_shows_quote_and_link():
    h = client.get('/tax-calculator/california').get_data(as_text=True)
    assert 'California does not conform to the deduction for the overtime paid.' in h
    assert 'href="/no-tax-on-overtime-calculator/california"' in h


def test_unverified_state_says_so():
    h = client.get('/tax-calculator/arkansas').get_data(as_text=True)
    block = h.split('id="overtime-tips"', 1)[1].split('</section>', 1)[0]
    assert block.count('not yet verified') == 2
