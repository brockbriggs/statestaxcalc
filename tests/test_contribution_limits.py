"""R65: contribution limits page + tax saved by a 401(k) contribution. Hand-checked."""
import app as appmod
from taxcalc import contribution_tax_saved, RULES, RULES_2027


def test_limits_stored():
    l26, l27 = RULES['contribution_limits'], RULES_2027['contribution_limits']
    assert (l26['deferral'], l26['catch_up_50'], l26['catch_up_60_63'], l26['ira'], l26['hsa_self'], l26['hsa_family']) == \
        (24500, 8000, 11250, 7500, 4400, 8750)
    assert (l27['deferral'], l27['catch_up_50'], l27['catch_up_60_63'], l27['ira'], l27['hsa_self'], l27['hsa_family']) == \
        (25500, 8500, 11750, 7500, 4500, 9000)


def test_tax_saved_single_70k_6k_2026():
    # without: 70,000 - 16,100 = 53,900 -> 5,800 + 22% x 3,500 = 6,570
    # with: 47,900 -> 1,240 + 12% x 35,500 = 5,500; saved 1,070
    r = contribution_tax_saved(70000, 6000, 'single', 40, 2026)
    assert r['tax_without'] == 6570.0 and r['tax_with'] == 5500.0 and r['saved'] == 1070.0


def test_caps_by_age_and_year():
    assert contribution_tax_saved(200000, 99999, 'single', 40, 2026)['contribution'] == 24500
    assert contribution_tax_saved(200000, 99999, 'single', 55, 2026)['contribution'] == 32500
    assert contribution_tax_saved(200000, 99999, 'single', 61, 2027)['contribution'] == 37250


def test_page():
    html = appmod.app.test_client().get('/401k-contribution-limits').get_data(as_text=True)
    assert '$1,070' in html and '$24,500' in html and '$25,500' in html and '$9,000' in html


def test_hsa_2027_h2_and_meta_from_rules():
    """N2: HSA 2027 answer + meta render from rules_2027 (no hand-typed numbers)."""
    import re
    l26, l27 = RULES['contribution_limits'], RULES_2027['contribution_limits']
    usd = lambda x: '${:,.0f}'.format(x)
    html = appmod.app.test_client().get('/401k-contribution-limits').get_data(as_text=True)
    assert '>HSA contribution limit 2027</h2>' in html
    sec = html.split('>HSA contribution limit 2027</h2>', 1)[1].split('<h2', 1)[0]
    assert usd(l27['hsa_self']) in sec and usd(l27['hsa_family']) in sec
    assert 'https://www.irs.gov/pub/irs-drop/rp-26-24.pdf' in sec
    meta = re.search(r'<meta name="description" content="(.*?)"', html, re.S).group(1)
    for v in (l26['hsa_self'], l26['hsa_family'], l27['hsa_self'], l27['hsa_family']):
        assert usd(v) in meta
    assert len(meta) <= 165
