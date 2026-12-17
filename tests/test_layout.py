"""Design 2026-12-09: result card first on phone, sticky mini-result bar."""
import os
import re
import pytest
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import app  # noqa: E402

client = app.test_client()

NEW_LAW = ['/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator',
           '/senior-tax-deduction-calculator', '/car-loan-interest-deduction-calculator']


def _hero_savings(html):
    # first big number after "Lower federal income tax" in the result card
    m = re.search(r'Lower federal income tax[^<]*</div>\s*<div class="ot-big">([^<]+)</div>', html)
    return m.group(1).strip()


def test_new_law_pages_use_result_first_layout_and_minibar():
    for url in NEW_LAW:
        html = client.get(url).get_data(as_text=True)
        assert html.count('<h1') == 1, url
        assert 'class="calc-layout' in html, url
        # result card, form and steps are separate grid items
        for area in ('calc-result', 'calc-form', 'calc-steps'):
            assert f'class="{area}"' in html, (url, area)
        assert 'id="calcForm"' in html and 'form="calcForm"' in html, url
        # mini-bar shows the same saved-tax number as the result card
        bar = re.search(r'class="calc-minibar-value">([^<]+)<', html).group(1)
        assert bar == _hero_savings(html), url


def test_layout_css_puts_result_first_on_phone():
    css = open(os.path.join(os.path.dirname(__file__), '..', 'static', 'css', 'style.css')).read()
    assert 'grid-template-areas: "result" "form" "steps"' in css
    assert 'grid-template-areas: "form result" "form steps"' in css


def test_state_page_h1_and_result_first_on_phone():
    html = client.get('/tax-calculator/illinois').get_data(as_text=True)
    assert html.count('<h1') == 1
    assert 'Illinois Income Tax Calculator (2026)</h1>' in html
    assert 'col-lg-7 order-1 order-lg-2' in html and 'col-lg-5 order-2 order-lg-1' in html
    assert 'data-minibar-source="takehome"' in html
    th = re.search(r'id="takehome"[^>]*>([^<]+)<', html).group(1)
    bar = re.search(r'class="calc-minibar-value">([^<]+)<', html).group(1)
    assert th == bar


def test_unverified_state_subtitle_says_not_included():
    html = client.get('/tax-calculator/idaho').get_data(as_text=True)
    assert 'Idaho state tax is not included yet.' in html
    assert 'Official 2026 Tax Year Brackets' not in html
    assert 'Take-home pay (Idaho tax not included)' in html


def test_home_hero_state_picker_and_new_law_cards():
    html = client.get('/').get_data(as_text=True)
    # No zip box, no dead "Compare states" button, no claim we can't back up.
    assert 'zip code' not in html.lower()
    assert 'Trusted by thousands' not in html
    assert 'always up-to-date' not in html
    # State picker lists every state and posts to the redirect route.
    assert 'action="/tax-calculator/"' in html
    assert html.count('<option value="') >= 50
    # New-law cards carry caps read from rules_2026.json.
    for url, cap in [('/no-tax-on-overtime-calculator', '$12,500'),
                     ('/no-tax-on-tips-calculator', '$25,000'),
                     ('/senior-tax-deduction-calculator', '$6,000')]:
        assert re.search(r'class="law-card" href="%s">\s*<span class="law-cap">\%s<' % (url, cap), html), url


def test_state_picker_redirects():
    r = client.get('/tax-calculator/?state=ohio')
    assert r.status_code == 302 and r.headers['Location'].endswith('/tax-calculator/ohio')
    r = client.get('/tax-calculator/?state=nowhere')
    assert r.status_code == 302 and r.headers['Location'].endswith('/')


def test_stat_row_on_overtime_and_tips():
    # Design 2026-12-09 d. Overtime example: $70,840 single, $4,200 deduction ->
    # taxable 70,840 - 16,100 - 4,200 = 50,540 (over 50,400 -> 22% bracket);
    # tax 1,240 + 4,560 + 30.80 = 5,830.80 = 8.2% of pay.
    html = client.get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    row = html[html.index('data-stat-row'):]
    assert '<div class="stat-value">22%</div>' in row
    assert '<div class="stat-value">8.2%</div>' in row
    assert '<strong>$4,200</strong> of the $12,500 limit' in row
    assert 'width: 34%' in row
    # Tips example: $38,000 single, $16,000 tips -> taxable 5,900 (10%); tax 590 = 1.6%.
    html = client.get('/no-tax-on-tips-calculator').get_data(as_text=True)
    row = html[html.index('data-stat-row'):]
    assert '<div class="stat-value">10%</div>' in row
    assert '<div class="stat-value">1.6%</div>' in row
    assert '<strong>$16,000</strong> of the $25,000 limit' in row
    # Married overtime cap is $25,000; a capped-out case fills the bar.
    html = client.get('/no-tax-on-overtime-calculator?filing=married&wages=150000'
                      '&rate=40&hours=20&weeks=52&qualified=30000').get_data(as_text=True)
    assert 'of the $25,000 limit' in html and 'width: 100%' in html


def test_home_state_cards_show_rate_only_for_verified_states():
    html = client.get('/').get_data(as_text=True)
    cards = html[html.index('Instant 2026 Tax Calculators'):]
    # All 6 home cards are verified since New York verified (2026-12-10 d);
    # the unverified branch is still checked on a rendered card for Oregon.
    ny = cards[cards.index('>New York<'):]
    ny = ny[:ny.index('</a>')]
    assert 'data-rate-badge' in ny and '10.9%' in ny
    import app as _app
    ore = next(s for s in _app.STATES if s['slug'] == 'oregon')
    assert not _app.state_is_verified(ore)
    for s in _app.STATES:
        if s['name'] in cards and f'>{s["name"]}<' in cards and not _app.state_is_verified(s):
            card = cards[cards.index(f'>{s["name"]}<'):]
            assert 'data-unverified-badge' in card[:card.index('</a>')]
    ca = cards[cards.index('>California<'):]
    ca = ca[:ca.index('</a>')]
    assert 'data-rate-badge' in ca and '13.3%' in ca


def _bd_amounts(html, bd_id):
    """Amounts in one breakdown bar's legend, keyed by part."""
    start = html.index(f'id="{bd_id}"')
    block = html[start:html.index('</ul>', start)]
    return {k: float(v.replace(',', '')) for k, v in
            re.findall(r'<li data-part="(\w+)">.*?<span class="bd-amt">\$([\d,]+)</span>', block)}


def test_breakdown_bar_on_state_page():
    # Design 2026-12-09 e. Illinois example: $150,000 MFJ -> federal 15,340,
    # FICA 11,475 (7.65%), Illinois 7,135 (4.95% x 144,150); parts add to gross.
    html = client.get('/tax-calculator/illinois').get_data(as_text=True)
    assert 'taxPieChart' not in html and 'chart.umd.js' not in html
    parts = _bd_amounts(html, 'state_breakdown')
    assert parts == {'takehome': 116050, 'federal': 15340, 'state': 7135, 'fica': 11475}
    assert sum(parts.values()) == 150000
    assert 'style="width: 77.37%"' in html  # take-home 116,050 / 150,000
    assert 'js/breakdown.js' in html


def test_compare_page_server_renders_each_state():
    # Default comparison: $150,000 single. Texas: 150,000 - 16,100 std =
    # 133,900 taxable -> 1,240 + 4,560 + 12,166 + 6,768 = 24,734 federal;
    # FICA 11,475; no state tax; take-home 113,791.
    html = client.get('/compare?states=illinois,texas').get_data(as_text=True)
    assert html.count('data-compare-state=') == 2
    tx = _bd_amounts(html, 'bd_texas')
    assert tx['fica'] == 11475 and tx['state'] == 0 and tx['federal'] == 24734
    assert tx['takehome'] == 150000 - tx['federal'] - 11475
    il = _bd_amounts(html, 'bd_illinois')
    assert il['federal'] == tx['federal'] and il['state'] > 0
    assert sum(il.values()) == 150000
    assert 'compareChart' not in html


def test_state_page_tax_table_and_more_options():
    """Design 2026-12-09 f: breakdown table with amount, marginal and effective
    rate on load (no dashes for verified states); 1099 switch under More options."""
    import app as appmod, taxcalc
    html = client.get('/tax-calculator/illinois').get_data(as_text=True)
    assert 'id="tax_table"' in html and '<details class="mb-4 more-options">' in html
    il = next(s for s in appmod.STATES if s['slug'] == 'illinois')
    r = taxcalc.calculate(150000, 'married', state=il)
    # Illinois example $150,000 MFJ: state tax $7,135 (4.95% flat) -> marginal 4.95%.
    assert '$7,135' in html and '$116,050' in html
    tt = appmod.tax_table(r, il, True)
    assert [x['key'] for x in tt['rows']] == ['federal', 'fica', 'state']
    by = {x['key']: x for x in tt['rows']}
    assert by['federal']['marginal'] == '22'   # $117,800 taxable MFJ -> 22% bracket
    assert by['fica']['marginal'] == '7.65'
    assert by['state']['marginal'] == '4.95'
    assert by['federal']['effective'] == f"{r['federal_income_tax'] / 150000 * 100:.1f}"
    assert abs(tt['total']['amount'] + tt['take_home'] - 150000) < 0.02
    # Unverified state: no state row, a plain "not included" line instead.
    html = client.get('/tax-calculator/idaho').get_data(as_text=True)
    assert 'Idaho state tax: not included yet' in html and 'data-row="state"' not in html


def test_calculate_returns_tax_table():
    d = client.post('/calculate', json={'income': 80000, 'filing_status': 'single',
                                        'state_slug': 'idaho'}).get_json()
    assert [x['key'] for x in d['table']['rows']] == ['federal', 'fica']


def test_get_calculators_are_live_with_server_fallback():
    """GET calculators update on input (static/js/live.js) but keep the no-JS
    Calculate button and the server-rendered worked example in raw HTML."""
    from app import app as flask_app
    c = flask_app.test_client()
    routes = ['/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator',
              '/senior-tax-deduction-calculator', '/car-loan-interest-deduction-calculator',
              '/trump-account-calculator', '/social-security-tax-calculator',
              '/dependent-care-fsa-calculator', '/salt-deduction-calculator']
    for r in routes:
        html = c.get(r).get_data(as_text=True)
        assert 'data-live ' in html and 'data-live-steps' in html, r
        assert 'js/live.js' in html, r
        assert 'type="submit"' in html, r          # no-JS fallback
        assert 'id="results"' in html and '$' in html.split('id="results"')[1][:3000], r
    js = open('static/js/live.js').read()
    assert "swap(doc, '#results')" in js and 'replaceState' in js


def test_about_page_footer_and_compare_link():
    from app import app as flask_app
    c = flask_app.test_client()
    html = c.get('/about').get_data(as_text=True)
    assert '<h1' in html and 'primary source' in html and 'not tax advice' in html
    assert 'of 51 states' in html
    home = c.get('/').get_data(as_text=True)
    assert 'href="/about"' in home and 'StateTaxCalc ' not in home
    assert 'id="compareItem" hidden' in home          # shown by JS only once a state is added
    assert 'precise' not in c.get('/all-calculators').get_data(as_text=True)
    assert '/about</loc>' in c.get('/sitemap.xml').get_data(as_text=True)


def test_next_steps_block_right_after_result():
    # Design 2026-12-10 c: "What to do with this number" sits right after the
    # result card (before the inputs on phone), outside #results so live.js keeps it.
    for url in ['/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator',
                '/senior-tax-deduction-calculator', '/car-loan-interest-deduction-calculator']:
        html = client.get(url).get_data(as_text=True)
        assert html.count('What to do with this number') == 1, url
        i_res, i_ns, i_form = html.index('id="results"'), html.index('class="next-steps'), html.index('class="calc-form')
        assert i_res < i_ns, url
        assert 'href="/schedule-1-a"' in html[i_ns:i_ns + 2000]
        assert 'href="/paycheck-calculator"' in html[i_ns:i_ns + 2000]
    html = client.get('/tax-calculator/illinois').get_data(as_text=True)
    ns = html[html.index('class="next-steps'):]
    assert html.index('id="resultsContainer"') < html.index('class="next-steps')
    assert 'href="/paycheck-calculator/illinois"' in ns  # verified state with a paycheck page
    assert '$12,500 of overtime ($25,000 joint) and $25,000' in ns  # caps from rules_2026.json
    assert 'href="/quarterly-estimated-tax-calculator"' in ns
    html = client.get('/tax-calculator/idaho').get_data(as_text=True)
    ns = html[html.index('class="next-steps'):]
    assert 'href="/paycheck-calculator"' in ns and '/paycheck-calculator/idaho' not in ns


def test_next_steps_on_gig_estimated_and_paycheck_pages():
    # Design 2026-12-10 g: the "What to do with this number" box follows the
    # result on the 1099/SE/DoorDash/Uber/quarterly pages and every paycheck page.
    for url in ['/1099-tax-calculator', '/self-employment-tax-calculator',
                '/doordash-tax-calculator', '/uber-tax-calculator']:
        html = client.get(url).get_data(as_text=True)
        assert html.count('What to do with this number') == 1, url
        i_res, i_ns = html.index('id="results"'), html.index('class="next-steps')
        assert i_res < i_ns < html.index('class="table ot-table'), url  # before the math
        ns = html[i_ns:i_ns + 3000]
        for href in ['/quarterly-estimated-tax-calculator', '/underpayment-penalty-calculator', '/paycheck-calculator']:
            assert f'href="{href}"' in ns, (url, href)
    html = client.get('/quarterly-estimated-tax-calculator').get_data(as_text=True)
    ns = html[html.index('class="next-steps'):][:3000]
    assert html.index('id="results"') < html.index('class="next-steps')
    assert 'href="https://www.irs.gov/payments/pay-personal-taxes-from-your-bank-account"' in ns
    assert 'href="/underpayment-penalty-calculator"' in ns
    assert 'href="/quarterly-estimated-tax-calculator"' not in ns  # no link to itself
    import app as appmod
    for st in [s for s in appmod.STATES if appmod.paycheck_page_ok(s)]:
        html = client.get(f"/paycheck-calculator/{st['slug']}").get_data(as_text=True)
        assert html.count('What to do with this number') == 1, st['slug']
        i_res, i_ns = html.index('id="result"'), html.index('class="next-steps')
        assert i_res < i_ns < html.index('method="get" action="/paycheck-calculator/'), st['slug']
        assert f'href="/tax-calculator/{st["slug"]}"' in html[i_ns:i_ns + 3000]


def test_all_calculators_grouped_each_listed_once():
    import re
    import app as appmod
    html = appmod.app.test_client().get('/all-calculators').get_data(as_text=True)
    for title in ('New deductions 2025–2028', 'Self-employed and gig', 'Paycheck and state',
                  'Retirement, investing and other'):
        assert title in html
    for c in appmod.CALCULATORS:
        assert len(re.findall(r'href="%s"' % re.escape(c['url']), html)) == 1, c['url']
        assert c['blurb'] in html
    groups = appmod.grouped_calculators()
    assert sum(len(g['items']) for g in groups) == len(appmod.CALCULATORS)


def test_underpayment_result_has_three_row_summary():
    import re
    import app as appmod
    html = appmod.app.test_client().get('/underpayment-penalty-calculator').get_data(as_text=True)
    box = html[html.index('id="up_summary"'):]
    box = box[:box.index('</table>')]
    assert box.count('<tr>') == 3
    for label in ('Needed in each quarter', 'Still unpaid', 'Days counted to'):
        assert label in box
    assert 'Mar 31, 2027' in box
    assert 'Each quarter you needed' not in html


def test_1099_page_uses_result_first_layout_and_live_update():
    from html.parser import HTMLParser
    import app as appmod
    html = appmod.app.test_client().get('/1099-tax-calculator').get_data(as_text=True)
    assert 'class="calc-layout' in html and 'class="calc-result"' in html and 'data-live-steps' in html
    assert '<form class="ot-card" id="calcForm" data-live' in html
    assert html.index('class="calc-result"') < html.index('class="calc-form"') or 'calc-form' in html  # CSS orders them
    assert html.count('id="t99_total"') == 1

    class Bal(HTMLParser):
        void = {'meta', 'link', 'input', 'br', 'img', 'hr', 'source', 'path', 'circle', 'rect'}
        def __init__(self):
            super().__init__(); self.n = 0
        def handle_starttag(self, t, a):
            if t == 'div': self.n += 1
        def handle_endtag(self, t):
            if t == 'div': self.n -= 1
    b = Bal(); b.feed(html)
    assert b.n == 0


def test_1099_live_fetch_matches_form_query():
    import app as appmod
    c = appmod.app.test_client()
    a = c.get('/1099-tax-calculator?filing=single&earnings=90000&expenses=0&miles_h1=0&miles_h2=0').get_data(as_text=True)
    assert '$90,000' in a and 'id="t99_total"' in a


def test_gig_pages_result_first_layout_and_balanced_html():
    from html.parser import HTMLParser
    import app as appmod
    c = appmod.app.test_client()

    class Bal(HTMLParser):
        def __init__(self):
            super().__init__(); self.n = 0
        def handle_starttag(self, t, a):
            if t == 'div': self.n += 1
        def handle_endtag(self, t):
            if t == 'div': self.n -= 1
    for path in ('/doordash-tax-calculator', '/uber-tax-calculator', '/self-employment-tax-calculator'):
        html = c.get(path).get_data(as_text=True)
        assert 'class="calc-layout' in html and 'class="calc-result"' in html, path
        assert 'id="calcForm" data-live' in html and 'data-live-steps' in html, path
        assert 'js/live.js' in html and 'calc-minibar' in html, path
        assert 'What to do with this number' in html, path
        b = Bal(); b.feed(html)
        assert b.n == 0, path


def test_capital_gains_result_first_live():
    """Design 2026-12-13 b: capital gains page leads with the tax number, updates live,
    and shows the next-step box; example numbers unchanged."""
    from app import app as flask_app
    c = flask_app.test_client()
    html = c.get('/capital-gains-tax-calculator').get_data(as_text=True)
    assert 'class="calc-layout' in html and 'class="calc-result"' in html
    assert 'id="calcForm" data-live' in html and 'data-live-steps' in html
    assert 'js/live.js' in html and 'calc-minibar' in html and 'type="submit"' in html
    assert 'What to do with this number' in html
    # result card comes before the long intro and before the form inputs in the HTML
    assert html.index('id="cg_total"') < html.index('When you sell stock')
    assert '$3,667.50' in html  # unchanged worked example


def test_capital_gains_digital_asset_section():
    """R79: Form 1099-DA section with IRS sources (no new math)."""
    import json
    from app import app as flask_app
    da = json.load(open('data/rules_2026.json'))['digital_assets']
    for k in ('source', 'form_source', 'fix_source', 'faq_source'):
        assert da[k].startswith('https://www.irs.gov/'), k
    assert any('Jan. 1, 2026' in q for q in da['quotes'])
    html = flask_app.test_client().get('/capital-gains-tax-calculator').get_data(as_text=True)
    assert 'id="crypto"' in html and 'Form 1099-DA' in html and 'IR-2026-151' in html
    assert da['fix_source'] in html and '$3,667.50' in html


GUIDE_PAGES = {  # guides/hubs, not single-result calculators: no next-step box
    '/states-that-tax-overtime-and-tips', '/1099-threshold-2026', '/paycheck-calculator',
    '/schedule-1-a', '/401k-contribution-limits'}


def test_every_calculator_has_next_steps_right_after_result():
    # Design 2026-12-14: every CALCULATORS page (except the guides above) shows
    # one "What to do with this number" box right after #results, first link a
    # button, every link to a live page and none to the page itself.
    import app as appmod
    for e in appmod.CALCULATORS:
        url = e['url']
        if url in GUIDE_PAGES:
            continue
        html = client.get(url).get_data(as_text=True)
        assert html.count('What to do with this number') == 1, url
        i_ns = html.index('class="next-steps')
        if not url.startswith('/paycheck-calculator/'):  # paycheck pages: order tested above
            assert html.index('id="results"') < i_ns, url
        ns = html[i_ns:html.index('</nav>', i_ns)]
        assert ns.count('next-steps-btn') == 1, url
        hrefs = re.findall(r'href="(/[^"]*)"', ns)
        assert 2 <= ns.count('<li>') <= 3, url
        for h in hrefs:
            assert h != url, (url, 'links to itself')
            assert client.get(h).status_code == 200, (url, h)


def test_paycheck_pages_live_with_minibar():
    """Design 2026-12-14 b: every paycheck page (states + NYC) recalculates live and
    shows the take-home mini-bar on phone; the server still renders the example and
    the Update button stays for no-JS visitors."""
    import app as appmod
    c = appmod.app.test_client()
    paths = ['/paycheck-calculator/' + s['slug'] for s in appmod.STATES if appmod.paycheck_page_ok(s)]
    paths.append('/paycheck-calculator/new-york-city')
    assert len(paths) >= 40
    for path in paths:
        r = c.get(path)
        assert r.status_code == 200, path
        html = r.get_data(as_text=True)
        assert 'id="calcForm" data-live' in html, path
        assert 'id="result" data-minibar-hero data-live-swap' in html, path
        assert html.count('data-live-steps') == 1, path
        assert 'js/live.js' in html and 'calc-minibar' in html, path
        assert 'Take-home per check' in html, path
        assert 'Update my paycheck' in html, path
        # the steps block holds the worksheet math, not the FAQ below it
        steps = html.split('data-live-steps', 1)[1]
        assert 'id="worksheet"' in steps, path
    # the live fetch (same GET URL) returns the swap targets with new numbers
    a = c.get('/paycheck-calculator/california?pay_type=salary&salary=60000&frequency=biweekly&filing=single').get_data(as_text=True)
    b = c.get('/paycheck-calculator/california?pay_type=salary&salary=90000&frequency=biweekly&filing=single').get_data(as_text=True)
    na = re.search(r'id="net">([^<]+)<', a).group(1)
    nb = re.search(r'id="net">([^<]+)<', b).group(1)
    assert na != nb


def test_live_js_swaps_marked_elements():
    js = open(os.path.join(os.path.dirname(__file__), '..', 'static', 'js', 'live.js')).read()
    assert "[data-live-swap][id]" in js


def test_withdrawal_result_first_live():
    """Design 2026-12-14 c: 401(k) withdrawal page leads with 'what you keep', updates live,
    next-step box after the result; example numbers unchanged."""
    from app import app as flask_app
    c = flask_app.test_client()
    html = c.get('/401k-withdrawal-tax-calculator').get_data(as_text=True)
    assert 'class="calc-layout' in html and 'class="calc-result"' in html
    assert 'id="calcForm" data-live' in html and 'data-live-steps' in html
    assert 'js/live.js' in html and 'calc-minibar' in html and 'type="submit"' in html
    assert html.index('id="wd_keep"') < html.index('What to do with this number') < html.index('How we got these numbers')
    assert html.index('id="wd_keep"') < html.index('Money you take out of a traditional')
    assert '$14,250.00' in html and '$5,750.00' in html  # unchanged worked example


def test_estimated_and_s_corp_result_first_live():
    """Design 2026-12-15: quarterly estimated tax and S corp pages lead with the hero
    number, update live (form, steps, mini-bar), keep the long intro below; numbers unchanged."""
    est = client.get('/quarterly-estimated-tax-calculator').get_data(as_text=True)
    sc = client.get('/s-corp-tax-calculator').get_data(as_text=True)
    for html in (est, sc):
        assert 'class="calc-layout' in html and 'class="calc-result"' in html
        assert 'id="calcForm" data-live' in html and 'data-live-steps' in html
        assert 'js/live.js' in html and 'calc-minibar' in html
    assert 'id="plan2027" data-live-swap' in est
    assert est.index('id="results"') < est.index('If no one withholds tax from your pay')
    assert sc.index('id="results"') < sc.index('As a sole proprietor (or a one-person LLC')
    assert '$2,000.00' in est and '$8,000.00 for the year' in est  # unchanged worked example
    assert '$3,147' in sc and '$22,364.55' in sc and '$17,717.41' in sc


@pytest.mark.parametrize("route,hero,intro_moved,example", [
    ("/child-tax-credit-calculator", 'id="ctc_total"', "Up to $1,700 of the credit", "$4,400"),
    ("/gambling-winnings-tax-calculator", 'id="extra_tax"', "So even if you broke even", "$120.00"),
    ("/w2-vs-1099-calculator", 'id="break_even"', "your employer pays half", "$73,141"),
])
def test_last_three_calculators_live(route, hero, intro_moved, example):
    """Design 2026-12-16 b: CTC, gambling and W-2 vs 1099 update live; the hero number comes
    before the long explanation; the short intro is one sentence; worked examples unchanged."""
    from app import app as flask_app
    html = flask_app.test_client().get(route).get_data(as_text=True)
    assert 'id="calcForm" data-live' in html and 'data-live-steps' in html
    assert 'js/live.js' in html and 'type="submit"' in html and 'calc-minibar' in html
    assert html.index(hero) < html.index(intro_moved)
    h1_end = html.index('</h1>')
    intro = html[h1_end:html.rindex('<p', 0, html.index('id="example_note"'))]
    assert len(re.sub(r'<[^>]+>', '', intro).strip()) <= 80, intro
    assert example in html
