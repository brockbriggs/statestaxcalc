"""R106 (2026-12-16): "In 2027" line on verified state pages with an enacted, sourced change."""
import re
from app import app, STATES

SHOWN = {"indiana", "montana", "virginia", "mississippi", "north-carolina"}


def test_states_with_2027_line_have_sources():
    have = {s["slug"] for s in STATES if s.get("change_2027")}
    assert have == SHOWN
    for s in STATES:
        ch = s.get("change_2027")
        if not ch:
            continue
        assert s.get("verified"), s["slug"]
        assert ch["url"].startswith("https://") and ch["quote"] and ch["where"]
        assert re.match(r"\d{4}-\d{2}-\d{2}$", ch["read"])


def test_line_renders_only_where_sourced():
    c = app.test_client()
    for slug in SHOWN:
        html = c.get(f"/tax-calculator/{slug}").get_data(as_text=True)
        assert "data-change-2027" in html, slug
    for slug in ("kentucky", "georgia", "nebraska", "illinois"):
        html = c.get(f"/tax-calculator/{slug}").get_data(as_text=True)
        assert "data-change-2027" not in html, slug


def test_2026_math_unchanged_for_nc():
    nc = next(s for s in STATES if s["slug"] == "north-carolina")
    assert nc["brackets"]["single"][0][2] == 0.0399
