"""Design 2026-12-16: the example/estimate line sits under the H1 (id=example_note),
not inside the result card, on the W-4, refund, child tax credit and DoorDash pages."""
import re
import pytest
from app import app

ROUTES = ["/w4-calculator", "/tax-refund-calculator",
          "/child-tax-credit-calculator", "/doordash-tax-calculator",
          "/gambling-winnings-tax-calculator", "/w2-vs-1099-calculator"]  # + 2026-12-16 b


@pytest.mark.parametrize("route", ROUTES)
def test_example_note_above_result_card(route):
    html = app.test_client().get(route).get_data(as_text=True)
    note = html.find('id="example_note"')
    card = html.find('id="results"')
    h1 = html.find("<h1")
    assert -1 < h1 < note < card
    assert "(fictional)" in html[note:card]
    # the card itself no longer opens with the example sentence
    card_html = html[card:card + 400]
    assert "Example:" not in card_html and "Worked example" not in card_html
