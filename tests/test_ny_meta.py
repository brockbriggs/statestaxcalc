"""R105 (2026-12-16): the New York page's meta description leads with the NYC and
NY State rate ranges, rendered from data/states.json (no typed numbers)."""
import re
from app import app, STATES


def _ny():
    return next(s for s in STATES if s["slug"] == "new-york")


def test_ny_meta_leads_with_rate_ranges_from_data():
    html = app.test_client().get("/tax-calculator/new-york").get_data(as_text=True)
    meta = re.search(r'<meta name="description" content="(.*?)"', html, re.S).group(1)
    ny = _ny()
    nyc = [r[2] for r in ny["nyc_tax"]["schedule"]["single"]]
    nys = [r[2] for r in ny["brackets"]["single"]]
    pct = lambda r: "{:g}%".format(round(r * 100, 3))
    head = meta[:120]
    assert f"{pct(min(nyc))}–{pct(max(nyc))}" in head  # 3.078%–3.876%
    assert f"{pct(min(nys))}–{pct(max(nys))}" in head  # 3.9%–10.9%
    assert "W-2 box 17" in head
    assert len(meta) <= 165
