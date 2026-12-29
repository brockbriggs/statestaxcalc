from flask import Flask, render_template, request, jsonify, abort, redirect
from markupsafe import Markup
import html as html_lib
import json
import math
import os
import re
from config import SECRET_KEY
import markdown
from data.blog_posts import blogs
from datetime import datetime, date as _date
import promo
import taxcalc

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY

with open('data/states.json') as f:
    STATES = json.load(f)['states']

with open('data/state_conformity.json') as f:
    CONFORMITY = json.load(f)

# Paid-link slot (BACKLOG M1). Each offer: id, name, url, pages,
# description (one plain line), approved_date, source_url (the program's own
# page). Monetization never touches taxcalc.py or data/rules_*.json.
with open('data/affiliates.json') as f:
    AFFILIATES = json.load(f)

# Site switches (BACKLOG M2): ads (M5) and the email list (M3) are off while
# their value is empty. Read through site_config() so features share one source.
with open('data/site_config.json') as f:
    SITE_CONFIG = json.load(f)


def site_config(key):
    """Return a site switch value as a stripped string ('' means off)."""
    v = SITE_CONFIG.get(key) or ''
    return v.strip() if isinstance(v, str) else ''


app.jinja_env.globals['site_config'] = site_config


# Exact paths only: /1099-tax-calculator/<state> shares a template but is not listed.
AFFILIATE_PAGES = frozenset({
    '/doordash-tax-calculator', '/uber-tax-calculator', '/1099-tax-calculator',
    '/self-employment-tax-calculator', '/quarterly-estimated-tax-calculator',
    # M9: filing-season pages (GSC 11-30..12-27, data/raw/gsc_statestaxcalc_pages_
    # 2026-11-30_2026-12-27.csv: 1,846 impressions, 8 clicks across the four).
    '/2026-tax-brackets', '/tax-refund-calculator', '/w4-calculator',
    '/child-tax-credit-calculator',
    '/s-corp-tax-calculator',  # business owners (LazyBooks, 2026-12-28)
})
# State pages (BACKLOG M6): every /tax-calculator/<state> and
# /paycheck-calculator/<state> path. An offer lists them one by one or with
# the pages value STATE_WILDCARD.
STATE_PAGE_PREFIXES = ('/tax-calculator/', '/paycheck-calculator/')
STATE_WILDCARD = 'state:*'
_PRESSURE_WORDS = ('best', 'free', 'today only', 'limited time', 'act now', 'hurry')


def _offer_ok(o):
    if not (o.get('url') and o.get('approved_date') and o.get('source_url')
            and o.get('name') and o.get('description')):
        return False
    words = (o['name'] + ' ' + o['description']).lower()
    return not any(re.search(r'\b' + re.escape(w) + r'\b', words) for w in _PRESSURE_WORDS)


def is_state_page(page):
    """True for /tax-calculator/<state> and /paycheck-calculator/<state>
    (plus /paycheck-calculator/new-york-city) when the state exists."""
    for prefix in STATE_PAGE_PREFIXES:
        if page.startswith(prefix):
            slug = page[len(prefix):]
            if prefix == '/paycheck-calculator/' and slug == 'new-york-city':
                return True
            return any(s['slug'] == slug for s in STATES)
    return False


def _offer_covers(o, page):
    pages = o.get('pages') or []
    return page in pages or (STATE_WILDCARD in pages and is_state_page(page))


def affiliate_offer(page):
    """The paid offer for this exact path, or None. Returns an offer only when
    url, approved_date and source_url are set, the page is listed on the offer
    (or the offer lists 'state:*' and this is a state page), the page is one of
    AFFILIATE_PAGES or a state page, and the copy has no pressure words."""
    if page not in AFFILIATE_PAGES and not is_state_page(page):
        return None
    for o in AFFILIATES.get('offers', []):
        if _offer_covers(o, page) and _offer_ok(o):
            return o
    return None


def self_employed_offer(page):
    """Offer for /tax-calculator/<state>, shown only while the visitor has
    self-employed (1099) mode on. Needs self_employed_state on the offer."""
    if not (page.startswith('/tax-calculator/') and is_state_page(page)):
        return None
    return next((o for o in AFFILIATES.get('offers', [])
                 if o.get('self_employed_state') and _offer_ok(o)), None)


def paid_layout():
    """Today's layout, or the one named in ?layout= (preview, not counted)."""
    asked = request.args.get('layout')
    return asked if asked in promo.LAYOUTS else promo.layout_for(promo.today())


@app.route('/promo-count', methods=['POST'])
def promo_count():
    f = request.form
    offer, layout, page, event = (f.get(k, '') for k in ('offer', 'layout', 'page', 'event'))
    shown = affiliate_offer(page) or {}, self_employed_offer(page) or {}
    if (event in promo.EVENTS and layout in promo.LAYOUTS and offer
            and offer in [o.get('id') for o in shown]
            and request.headers.get('Sec-Fetch-Site', 'same-origin') == 'same-origin'
            and not promo.is_bot(request.headers.get('User-Agent'))):
        promo.record(offer, layout, page, event)
    return '', 204


@app.route('/promo-stats')
def promo_stats():
    resp = app.make_response(render_template(
        'promo_stats.html', layout=promo.layout_for(promo.today()),
        tables=[('layout', promo.totals('layout')), ('page', promo.totals('page'))]))
    resp.headers['X-Robots-Tag'] = 'noindex'
    resp.headers['Cache-Control'] = 'no-store'
    return resp


def paid_links_live():
    for o in AFFILIATES.get('offers', []):
        if not _offer_ok(o):
            continue
        pages = o.get('pages') or []
        if (o.get('self_employed_state') or AFFILIATE_PAGES.intersection(pages) or STATE_WILDCARD in pages
                or any(is_state_page(p) for p in pages)):
            return True
    return False


def state_conformity(kind):
    """Rows for "Does my state tax overtime/tips?" (kind = 'overtime' or 'tips').
    Only sourced states: the ones in data/state_conformity.json, plus the
    no-income-tax states from data/states.json with their own source."""
    rows = []
    for st in CONFORMITY['states']:
        k = st[kind]
        if not k:
            continue
        rows.append({'name': st['name'], 'slug': st['slug'], 'answer': k['answer'],
                     'short': k['short'], 'quote': k['quote'],
                     'source': k.get('source', st['source']),
                     'source_name': k.get('source_name', st['source_name'])})
    no_tax = [{'name': s['name'], 'slug': s['slug'], 'source': s['source'],
               'quote': s['sources'][0]['quote']}
              for s in STATES if s.get('has_income_tax') is False and s.get('sources')]
    return {'rows': rows, 'no_tax': no_tax, 'verified': CONFORMITY['verified'], 'kind': kind,
            'flow_quote': CONFORMITY['flow_through']['quote'],
            'flow_source': CONFORMITY['flow_through']['source']}


# State pages for the federal overtime/tips deduction: only states whose
# conformity row is sourced AND whose state tax engine is verified.
OT_TIPS_STATE_PAGES = ('california',)


def state_ot_tips(kind, slug, r, amount, filing):
    """State tax still owed on the amount the federal deduction covers
    (kind 'overtime': the qualified premium; 'tips': qualified tips).
    State tax with the amount minus state tax without it, from the verified
    state engine; payroll items (e.g. CA SDI) at their sourced rate.
    Returns None when the page should 404."""
    if slug not in OT_TIPS_STATE_PAGES:
        return None
    state = next((s for s in STATES if s['slug'] == slug), None)
    conf = next((c for c in CONFORMITY['states'] if c['slug'] == slug), None)
    if not state or not conf or not conf.get(kind) or not state_is_verified(state):
        return None
    amount = max(0.0, min(amount, r['agi']))
    with_amt = taxcalc.state_income_tax(r['agi'], filing, state)
    without = taxcalc.state_income_tax(r['agi'] - amount, filing, state)
    on_amount = round(with_amt['tax'] - without['tax'], 2)
    items = []
    for it in taxcalc.RULES.get('state_payroll', {}).get(slug, []) or []:
        base = amount if it.get('wage_cap') is None else 0.0
        if it.get('wage_cap') is None:
            items.append({'name': it['name'], 'rate': it['rate'],
                          'tax': round(base * it['rate'] * it.get('employee_share', 1.0), 2),
                          'source': it['source'], 'source_name': it['source_name'],
                          'quote': it['quotes'][0]['text'] if it.get('quotes') else ''})
    k = conf[kind]
    return {'slug': slug, 'name': state['name'], 'kind': kind, 'amount': amount,
            'answer': k['answer'], 'short': k['short'], 'quote': k['quote'],
            'source': k.get('source', conf['source']),
            'source_name': k.get('source_name', conf['source_name']), 'checked': conf['checked'],
            'with': with_amt, 'without': without, 'on_amount': on_amount,
            'rate': round(on_amount / amount * 100, 2) if amount > 0 else 0.0,
            'items': items, 'items_total': round(sum(i['tax'] for i in items), 2),
            'federal_savings': r['new_law_savings'],
            'net': round(r['new_law_savings'] - on_amount, 2),
            'state_source': state.get('source'), 'state_verified': state.get('verified')}


TRACKER_URL = '/states-that-tax-overtime-and-tips'
TRACKER_FIELDS = ['state', 'tips', 'tips_detail', 'overtime', 'overtime_detail',
                  'tips_source', 'overtime_source', 'checked', 'note']


def tracker_rows():
    """One row per state + DC (51) for the 50-state tracker page and its
    CSV/JSON downloads. A kind with no primary source is 'not yet verified',
    never a guess. No-income-tax states use data/states.json's own source."""
    conf = {s['slug']: s for s in CONFORMITY['states']}
    rows = []
    for st in sorted(STATES, key=lambda x: x['name']):
        slug = st['slug']
        row = {'state': st['name'], 'slug': slug, 'checked': None, 'note': ''}
        if st.get('has_income_tax') is False and st.get('sources'):
            for kind in ('tips', 'overtime'):
                row[kind] = {'answer': 'no income tax',
                             'short': 'Not taxed: no state income tax on wages.',
                             'quote': st['sources'][0]['quote'],
                             'source': st['source'], 'source_name': st.get('source_name', st['name'])}
            row['checked'] = st.get('verified')
        elif slug in conf:
            c = conf[slug]
            for kind in ('tips', 'overtime'):
                k = c[kind]
                row[kind] = None if not k else {
                    'answer': k['answer'], 'short': k['short'], 'quote': k['quote'],
                    'source': k.get('source', c['source']),
                    'source_name': k.get('source_name', c['source_name'])}
            row['checked'] = c.get('checked', CONFORMITY['verified'])
            row['note'] = c.get('year_note', '')
            row['note_source'], row['note_source_name'] = c['source'], c['source_name']
        else:
            row['tips'] = row['overtime'] = None
        rows.append(row)
    return rows


def tracker_flat(rows):
    """Rows for the CSV/JSON downloads (same data as the page)."""
    out = []
    for r in rows:
        def g(kind, key):
            k = r[kind]
            return k[key] if k else ('not yet verified' if key == 'answer' else '')
        out.append({'state': r['state'], 'tips': g('tips', 'answer'), 'tips_detail': g('tips', 'short'),
                    'overtime': g('overtime', 'answer'), 'overtime_detail': g('overtime', 'short'),
                    'tips_source': g('tips', 'source'), 'overtime_source': g('overtime', 'source'),
                    'checked': r['checked'] or '', 'note': r['note']})
    return out

# Every standalone calculator page, in the order shown on the home page,
# /all-calculators and each page's "Related calculators" block. Add new
# calculators here so they are linked site-wide and listed in the sitemap.
CALCULATORS = [
    {'url': '/no-tax-on-overtime-calculator', 'name': 'No Tax on Overtime Calculator',
     'blurb': 'New 2026 deduction for overtime pay, up to $12,500.'},
    {'url': '/no-tax-on-tips-calculator', 'name': 'No Tax on Tips Calculator',
     'blurb': 'New deduction for tips, up to $25,000.'},
    {'url': '/states-that-tax-overtime-and-tips', 'name': 'States That Tax Overtime and Tips (50-State Table)',
     'blurb': 'Which states follow the federal tips and overtime deductions, with the official source for each.'},
    {'url': '/senior-tax-deduction-calculator', 'name': 'Senior Tax Deduction Calculator (65+)',
     'blurb': 'The new $6,000 deduction for people 65 and older.'},
    {'url': '/social-security-tax-calculator', 'name': 'Social Security Tax Calculator',
     'blurb': 'How much of your Social Security is taxed, and the tax on it.'},
    {'url': '/doordash-tax-calculator', 'name': 'DoorDash Tax Calculator (1099)',
     'blurb': 'Self-employment and income tax for Dashers.'},
    {'url': '/uber-tax-calculator', 'name': 'Uber & Lyft Tax Calculator (1099)',
     'blurb': 'Tax on rideshare pay after app fees and miles.'},
    {'url': '/quarterly-estimated-tax-calculator', 'name': 'Quarterly Estimated Tax Calculator',
     'blurb': 'How much to pay each quarter, and when.'},
    {'url': '/s-corp-tax-calculator', 'name': 'S Corp Tax Calculator',
     'blurb': 'Sole proprietor vs S corp: what you would save.'},
    {'url': '/1099-tax-calculator', 'name': '1099 Tax Calculator',
     'blurb': 'Self-employment and income tax for any 1099 income.'},
    {'url': '/substantial-presence-test-calculator', 'name': 'Substantial Presence Test Calculator (2026)',
     'blurb': 'Are you a U.S. resident for tax? The 31-day and 183-day test, with the 1/3 and 1/6 math.'},
    {'url': '/1099-threshold-2026', 'name': '1099 Threshold 2026 Checker',
     'blurb': 'Will you get a 1099-NEC, 1099-MISC or 1099-K? New $2,000 rule.'},
    {'url': '/self-employment-tax-calculator', 'name': 'Self-Employment Tax Calculator',
     'blurb': 'Schedule SE line by line, with a W-2 job too.'},
    {'url': '/home-office-deduction-calculator', 'name': 'Home Office Deduction Calculator',
     'blurb': 'Simplified ($5/sq ft) vs. regular method, and the tax it saves.'},
    {'url': '/earned-income-credit-calculator', 'name': 'Earned Income Credit Calculator (2026)',
     'blurb': 'Your 2026 EITC by number of children, with the phase-out math.'},
    {'url': '/capital-gains-tax-calculator', 'name': 'Capital Gains Tax Calculator',
     'blurb': 'Tax on selling stock, crypto or property at 0%, 15% or 20%.'},
    {'url': '/car-loan-interest-deduction-calculator', 'name': 'Car Loan Interest Deduction Calculator',
     'blurb': 'New deduction for interest on a new U.S.-built car, up to $10,000.'},
    {'url': '/child-tax-credit-calculator', 'name': 'Child Tax Credit Calculator',
     'blurb': 'The 2026 $2,200-per-child credit, and how much comes back as a refund.'},
    {'url': '/education-tax-credit-calculator', 'name': 'American Opportunity + Lifetime Learning Credit Calculator',
     'blurb': 'College credits for 2026: up to $2,500 per student or $2,000 per return, and the part you get back.'},
    {'url': '/overtime-calculator', 'name': 'Overtime Pay Calculator',
     'blurb': 'Time-and-a-half pay per week and year, and how much is tax-free.'},
    {'url': '/paycheck-calculator', 'name': 'Paycheck Calculator (by state)',
     'blurb': 'Take-home pay per check, state by state.'},
    {'url': '/paycheck-calculator/texas', 'name': 'Texas Paycheck Calculator',
     'blurb': 'Take-home pay per check: federal withholding, Social Security, Medicare.'},
    {'url': '/paycheck-calculator/florida', 'name': 'Florida Paycheck Calculator',
     'blurb': 'Take-home pay per check in a state with no income tax.'},
    {'url': '/paycheck-calculator/california', 'name': 'California Paycheck Calculator',
     'blurb': 'Take-home pay per check: federal and California withholding, SDI, FICA.'},
    {'url': '/w2-vs-1099-calculator', 'name': 'W-2 vs 1099 Calculator',
     'blurb': 'Employee or contractor: take-home pay and the break-even contract rate.'},
    {'url': '/gambling-winnings-tax-calculator', 'name': 'Gambling Winnings Tax Calculator',
     'blurb': 'Tax on 2026 winnings under the new 90% loss rule.'},
    {'url': '/401k-withdrawal-tax-calculator', 'name': '401(k) & IRA Withdrawal Tax Calculator',
     'blurb': 'Income tax and the 10% early withdrawal penalty on a withdrawal.'},
    {'url': '/401k-contribution-limits', 'name': '401(k), IRA and HSA Contribution Limits (2026 and 2027)',
     'blurb': 'Every limit for 2026 and 2027 with catch-ups, and the federal tax a 401(k) contribution saves.'},
    {'url': '/scholarship-tax-credit-calculator', 'name': 'Federal Scholarship Tax Credit Calculator (2027)',
     'blurb': 'The new $1,700 credit for 2027 gifts to scholarship groups vs. the same gift as a charitable deduction.'},
    {'url': '/rmd-calculator', 'name': 'RMD Calculator (2026)',
     'blurb': 'Required minimum distribution from an IRA or 401(k) and the federal tax on it.'},
    {'url': '/kiddie-tax-calculator', 'name': 'Kiddie Tax Calculator (2026)',
     'blurb': "Investment income of a child over $2,700 taxed at the parent rate: Form 8615, line by line."},
    {'url': '/savers-match-calculator', 'name': "Saver's Match Calculator (2027)",
     'blurb': 'The new 2027 federal match of up to $1,000 per person, and the 2026 credit it replaces.'},
    {'url': '/trump-account-calculator', 'name': 'Trump Account Calculator',
     'blurb': 'Growth of the $1,000 seed plus yearly deposits, to age 18.'},
    {'url': '/dependent-care-fsa-calculator', 'name': 'Dependent Care FSA vs. Credit Calculator',
     'blurb': 'New 2026 $7,500 FSA limit vs. the bigger child care credit: which saves more.'},
    {'url': '/salt-deduction-calculator', 'name': 'SALT Deduction Calculator (2026)',
     'blurb': 'The new $40,400 cap, the phase-down over $505,000, and whether to itemize.'},
    {'url': '/amt-calculator', 'name': 'AMT Calculator (2026)',
     'blurb': 'Alternative minimum tax with the new 50% exemption phase-out, SALT add-back and stock options.'},
    {'url': '/bonus-tax-calculator', 'name': 'Bonus Tax Calculator (2026 and 2027)',
     'blurb': 'The 22% federal withholding on a bonus or severance (37% over $1 million) vs. the tax you really owe on it.'},
    {'url': '/tax-refund-calculator', 'name': 'Tax Refund Calculator (2026)',
     'blurb': 'Your 2026 federal refund or amount owed from your W-2, kids, and the new overtime, tips and senior deductions.'},
    {'url': '/w4-calculator', 'name': 'W-4 Calculator (2026)',
     'blurb': 'Will your withholding cover your tax? The Step 4(c) or Step 4(b) change that hits your refund target.'},
    {'url': '/charitable-deduction-calculator', 'name': 'Charitable Deduction Calculator (2026)',
     'blurb': 'New $1,000 / $2,000 deduction without itemizing, the 0.5% floor if you itemize, and tax saved.'},
    {'url': '/underpayment-penalty-calculator', 'name': 'Underpayment Penalty Calculator (2026)',
     'blurb': 'IRS penalty for paying quarterly taxes late or short, quarter by quarter.'},
    {'url': '/schedule-1-a', 'name': 'Schedule 1-A Guide (2026)',
     'blurb': 'Line-by-line walk-through of the new deductions form.'},
    {'url': '/gift-tax-calculator', 'name': 'Gift Tax Calculator (2026)',
     'blurb': 'Whether a gift needs Form 709, how much of the $15 million lifetime amount it uses, and any tax.'},
    {'url': '/roth-conversion-tax-calculator', 'name': 'Roth Conversion Tax Calculator (2026)',
     'blurb': 'Extra federal tax from converting an IRA to a Roth, including Social Security and the senior deduction.'},
    {'url': '/mileage-deduction-calculator', 'name': 'IRS Mileage Rate 2026 + Deduction Calculator',
     'blurb': '72.5 cents a mile Jan.–June, 76 cents July–Dec.: your deduction and the tax it saves.'},
    {'url': '/2027-tax-brackets', 'name': '2027 Tax Brackets vs. 2026',
     'blurb': 'IRS 2027 brackets and standard deduction, and how much your tax changes.'},
    {'url': '/2026-tax-brackets', 'name': '2026 Tax Brackets: Which Bracket Am I In?',
     'blurb': 'IRS 2026 brackets and standard deduction, your bracket, tax and effective rate.'},
]


# /all-calculators headings: URL -> group. Any calculator not listed here lands in the last group,
# so a new CALCULATORS entry is never dropped from the page.

# R69: topical links shown first in the "Related calculators" block, so each
# calculator gets contextual inbound links from its neighbors (report:
# scripts/internal_links.py -> docs/internal_links.md).
TOPIC_LINKS = {'/401k-contribution-limits': ['/savers-match-calculator',
                               '/401k-withdrawal-tax-calculator',
                               '/roth-conversion-tax-calculator',
                               '/2027-tax-brackets'],
 '/401k-withdrawal-tax-calculator': ['/rmd-calculator', '/401k-contribution-limits',
                                     '/roth-conversion-tax-calculator',
                                     '/capital-gains-tax-calculator'],
 '/roth-conversion-tax-calculator': ['/rmd-calculator', '/401k-withdrawal-tax-calculator',
                                     '/401k-contribution-limits',
                                     '/2026-tax-brackets', '/2027-tax-brackets'],
 '/rmd-calculator': ['/401k-withdrawal-tax-calculator',
                     '/social-security-tax-calculator',
                     '/roth-conversion-tax-calculator'],
 '/kiddie-tax-calculator': ['/trump-account-calculator',
                            '/capital-gains-tax-calculator',
                            '/gift-tax-calculator'],
 '/savers-match-calculator': ['/401k-contribution-limits',
                              '/trump-account-calculator',
                              '/earned-income-credit-calculator'],
 '/trump-account-calculator': ['/kiddie-tax-calculator', '/savers-match-calculator',
                               '/child-tax-credit-calculator',
                               '/gift-tax-calculator'],
 '/child-tax-credit-calculator': ['/earned-income-credit-calculator',
                                  '/dependent-care-fsa-calculator',
                                  '/tax-refund-calculator',
                                  '/kiddie-tax-calculator'],
 '/earned-income-credit-calculator': ['/child-tax-credit-calculator',
                                      '/tax-refund-calculator',
                                      '/savers-match-calculator'],
 '/dependent-care-fsa-calculator': ['/child-tax-credit-calculator',
                                    '/earned-income-credit-calculator',
                                    '/w4-calculator'],
 '/tax-refund-calculator': ['/w4-calculator',
                            '/child-tax-credit-calculator',
                            '/earned-income-credit-calculator',
                            '/bonus-tax-calculator',
                            '/scholarship-tax-credit-calculator'],
 '/w4-calculator': ['/tax-refund-calculator', '/bonus-tax-calculator', '/dependent-care-fsa-calculator', '/2027-tax-brackets'],
 '/charitable-deduction-calculator': ['/salt-deduction-calculator',
                                      '/scholarship-tax-credit-calculator',
                                      '/gift-tax-calculator'],
 '/salt-deduction-calculator': ['/charitable-deduction-calculator',
                                '/scholarship-tax-credit-calculator',
                                '/amt-calculator',
                                '/2026-tax-brackets'],
 '/scholarship-tax-credit-calculator': ['/charitable-deduction-calculator',
                                        '/salt-deduction-calculator',
                                        '/child-tax-credit-calculator'],
 '/gift-tax-calculator': ['/kiddie-tax-calculator', '/charitable-deduction-calculator',
                          '/trump-account-calculator',
                          '/capital-gains-tax-calculator',
                          '/scholarship-tax-credit-calculator', '/2027-tax-brackets'],
 '/amt-calculator': ['/salt-deduction-calculator', '/capital-gains-tax-calculator', '/2026-tax-brackets'],
 '/2026-tax-brackets': ['/2027-tax-brackets', '/amt-calculator', '/bonus-tax-calculator'],
 '/capital-gains-tax-calculator': ['/amt-calculator',
                                   '/gambling-winnings-tax-calculator',
                                   '/2026-tax-brackets',
                                   '/kiddie-tax-calculator'],
 '/gambling-winnings-tax-calculator': ['/capital-gains-tax-calculator',
                                       '/1099-threshold-2026',
                                       '/tax-refund-calculator'],
 '/bonus-tax-calculator': ['/w4-calculator', '/2026-tax-brackets', '/401k-contribution-limits'],
 '/w2-vs-1099-calculator': ['/1099-tax-calculator', '/1099-threshold-2026', '/mileage-deduction-calculator'],
 '/1099-threshold-2026': ['/w2-vs-1099-calculator',
                          '/gambling-winnings-tax-calculator',
                          '/mileage-deduction-calculator'],
 '/1099-tax-calculator': ['/w2-vs-1099-calculator', '/self-employment-tax-calculator',
                          '/quarterly-estimated-tax-calculator', '/mileage-deduction-calculator'],
 '/self-employment-tax-calculator': ['/w2-vs-1099-calculator', '/s-corp-tax-calculator',
                                     '/quarterly-estimated-tax-calculator'],
 '/doordash-tax-calculator': ['/mileage-deduction-calculator', '/w2-vs-1099-calculator',
                              '/quarterly-estimated-tax-calculator'],
 '/uber-tax-calculator': ['/mileage-deduction-calculator', '/w2-vs-1099-calculator',
                          '/quarterly-estimated-tax-calculator'],
 '/s-corp-tax-calculator': ['/self-employment-tax-calculator', '/w2-vs-1099-calculator',
                            '/home-office-deduction-calculator'],
 '/quarterly-estimated-tax-calculator': ['/underpayment-penalty-calculator', '/1099-tax-calculator',
                                         '/gambling-winnings-tax-calculator'],
 '/underpayment-penalty-calculator': ['/quarterly-estimated-tax-calculator', '/w4-calculator',
                                      '/gambling-winnings-tax-calculator', '/bonus-tax-calculator'],
 '/overtime-calculator': ['/no-tax-on-overtime-calculator', '/bonus-tax-calculator', '/w4-calculator'],
 '/mileage-deduction-calculator': ['/1099-threshold-2026',
                                   '/w2-vs-1099-calculator',
                                   '/home-office-deduction-calculator']}

# R87 (2026-12-14): round 2, so the nine calculators with 3 contextual links get >= 5.
# Only topical neighbors: retirement income (senior, Social Security, RMD, 401(k)),
# QCDs (RMD -> charitable), kids' accounts and credits, 2027 planning.
for _src, _extra in {
        '/senior-tax-deduction-calculator': ['/social-security-tax-calculator', '/rmd-calculator',
                                             '/401k-withdrawal-tax-calculator',
                                             '/charitable-deduction-calculator',
                                             '/roth-conversion-tax-calculator'],
        '/social-security-tax-calculator': ['/senior-tax-deduction-calculator', '/rmd-calculator',
                                            '/401k-withdrawal-tax-calculator'],
        '/2027-tax-brackets': ['/2026-tax-brackets', '/amt-calculator', '/401k-contribution-limits',
                               '/gift-tax-calculator', '/savers-match-calculator',
                               '/roth-conversion-tax-calculator'],
        '/charitable-deduction-calculator': ['/amt-calculator', '/rmd-calculator'],
        '/rmd-calculator': ['/charitable-deduction-calculator'],
        '/earned-income-credit-calculator': ['/dependent-care-fsa-calculator'],
        '/tax-refund-calculator': ['/dependent-care-fsa-calculator'],
        '/scholarship-tax-credit-calculator': ['/gift-tax-calculator'],
        '/401k-withdrawal-tax-calculator': ['/savers-match-calculator'],
        '/child-tax-credit-calculator': ['/trump-account-calculator'],
        '/dependent-care-fsa-calculator': ['/trump-account-calculator'],
        '/doordash-tax-calculator': ['/home-office-deduction-calculator']}.items():
    TOPIC_LINKS.setdefault(_src, [])
    TOPIC_LINKS[_src] += [u for u in _extra if u not in TOPIC_LINKS[_src] and u != _src]

# R107 (2026-12-16): round 3, so six calculators with 4 contextual links get >= 6.
# Topical neighbors only: the new-law deductions (car loan), lump-sum withholding and
# brackets (gambling), itemizing and MAGI (SALT), gig income (1099 threshold), kids'
# money (kiddie tax, scholarship credit).
for _src, _extra in {
        '/no-tax-on-overtime-calculator': ['/car-loan-interest-deduction-calculator'],
        '/no-tax-on-tips-calculator': ['/car-loan-interest-deduction-calculator'],
        '/senior-tax-deduction-calculator': ['/car-loan-interest-deduction-calculator'],
        '/bonus-tax-calculator': ['/gambling-winnings-tax-calculator'],
        '/2026-tax-brackets': ['/gambling-winnings-tax-calculator', '/salt-deduction-calculator',
                               '/kiddie-tax-calculator'],
        '/roth-conversion-tax-calculator': ['/salt-deduction-calculator'],
        '/1099-tax-calculator': ['/1099-threshold-2026'],
        '/uber-tax-calculator': ['/1099-threshold-2026'],
        '/self-employment-tax-calculator': ['/1099-threshold-2026'],
        '/scholarship-tax-credit-calculator': ['/kiddie-tax-calculator', '/trump-account-calculator'],
        '/child-tax-credit-calculator': ['/scholarship-tax-credit-calculator'],
        '/kiddie-tax-calculator': ['/scholarship-tax-credit-calculator'],
        }.items():
    TOPIC_LINKS.setdefault(_src, [])
    TOPIC_LINKS[_src] += [u for u in _extra if u not in TOPIC_LINKS[_src] and u != _src]

# R106b (2026-12-25): the substantial presence test page and its neighbors
# (people who work in the U.S. and need withholding, a refund or the brackets).
TOPIC_LINKS['/substantial-presence-test-calculator'] = ['/w4-calculator', '/tax-refund-calculator',
                                                         '/paycheck-calculator', '/2026-tax-brackets']
for _src in ('/w4-calculator', '/tax-refund-calculator', '/2026-tax-brackets'):
    TOPIC_LINKS.setdefault(_src, [])
    if '/substantial-presence-test-calculator' not in TOPIC_LINKS[_src]:
        TOPIC_LINKS[_src].append('/substantial-presence-test-calculator')

# R54b (2026-12-25): education credits page and its neighbors (families
# with students: child tax credit, kiddie tax, refund, 2026 brackets).
TOPIC_LINKS['/education-tax-credit-calculator'] = ['/child-tax-credit-calculator', '/tax-refund-calculator',
                                                    '/kiddie-tax-calculator', '/2026-tax-brackets']
for _src in ('/child-tax-credit-calculator', '/tax-refund-calculator', '/kiddie-tax-calculator'):
    TOPIC_LINKS.setdefault(_src, [])
    if '/education-tax-credit-calculator' not in TOPIC_LINKS[_src]:
        TOPIC_LINKS[_src].append('/education-tax-credit-calculator')

CALC_GROUPS = [
    ('New deductions 2025–2028', [
        '/no-tax-on-overtime-calculator', '/no-tax-on-tips-calculator', '/senior-tax-deduction-calculator',
        '/car-loan-interest-deduction-calculator', '/schedule-1-a', '/overtime-calculator',
        '/states-that-tax-overtime-and-tips']),
    ('Self-employed and gig', [
        '/1099-tax-calculator', '/1099-threshold-2026', '/self-employment-tax-calculator',
        '/quarterly-estimated-tax-calculator', '/underpayment-penalty-calculator', '/doordash-tax-calculator',
        '/uber-tax-calculator', '/s-corp-tax-calculator', '/w2-vs-1099-calculator',
        '/home-office-deduction-calculator', '/mileage-deduction-calculator']),
    ('Paycheck and state', [
        '/paycheck-calculator', '/paycheck-calculator/texas', '/paycheck-calculator/florida',
        '/paycheck-calculator/california']),
    ('Retirement, investing and other', []),
]


def grouped_calculators():
    """CALCULATORS split under CALC_GROUPS headings; every entry appears exactly once."""
    placed = {u for _, urls in CALC_GROUPS for u in urls}
    by_url = {c['url']: c for c in CALCULATORS}
    out = []
    for i, (title, urls) in enumerate(CALC_GROUPS):
        items = [by_url[u] for u in urls if u in by_url]
        if i == len(CALC_GROUPS) - 1:
            items += [c for c in CALCULATORS if c['url'] not in placed]
        out.append({'title': title, 'items': items})
    return out


@app.context_processor
def inject_calculators():
    by_url = {c['url']: c for c in CALCULATORS}
    topic = [by_url[u] for u in TOPIC_LINKS.get(request.path, []) if u in by_url]
    return {'calculators': CALCULATORS, 'site_url': SITE_URL, 'topic_links': topic,
            'paid_offer': affiliate_offer(request.path), 'se_offer': self_employed_offer(request.path),
            'paid_layout': paid_layout(), 'paid_links_live': paid_links_live()}


def new_law_cards():
    """Home page cards for the new 2025-2028 deductions; caps read from rules_2026.json."""
    r = taxcalc.RULES
    money = lambda n: f"${n:,.0f}"
    return [
        {'url': '/no-tax-on-overtime-calculator', 'name': 'No tax on overtime',
         'cap': money(r['no_tax_on_overtime']['cap']['single']),
         'sub': f"deduction cap ({money(r['no_tax_on_overtime']['cap']['married'])} married)"},
        {'url': '/no-tax-on-tips-calculator', 'name': 'No tax on tips',
         'cap': money(r['no_tax_on_tips']['cap']), 'sub': 'deduction cap'},
        {'url': '/senior-tax-deduction-calculator', 'name': 'Senior deduction (65+)',
         'cap': money(r['senior_deduction']['amount_per_person']), 'sub': 'per person 65 or older'},
    ]


def _ns(title, text, url, link, url2=None, link2=None):
    st = {'title': title, 'text': text, 'url': url, 'link': link}
    if url2:
        st.update(url2=url2, link2=link2)
    return st


_NS_REFUND = _ns('See your whole refund', 'Put this together with your pay and withholding to see your refund or balance due.',
                 '/tax-refund-calculator', 'Tax refund calculator')
_NS_W4 = _ns('Change what comes out of each check', 'A new W-4 changes your withholding from the next paycheck on.',
             '/w4-calculator', 'W-4 calculator')
_NS_QUARTERLY = _ns('No tax taken out?', 'Tax that is not withheld is usually paid in quarterly estimated payments.',
                    '/quarterly-estimated-tax-calculator', 'Quarterly payment calculator')
_NS_BRACKETS = _ns('See your brackets', 'Each slice of taxable income is taxed at its own rate, 10% to 37%.',
                   '/2026-tax-brackets', '2026 tax brackets')
_NS_STATE = _ns('Add your state', 'This estimate is federal only.', '/all-calculators', 'Find your state calculator')
_NS_CTC = _ns('Have children?', 'See the child tax credit for your income and number of kids.',
              '/child-tax-credit-calculator', 'Child tax credit calculator')
_NS_1099 = _ns('See your total 1099 tax', 'Income tax plus self-employment tax on your profit.',
               '/1099-tax-calculator', '1099 tax calculator')

# "What to do with this number" per calculator (design 2026-12-14). Links and
# plain guidance only: no tax numbers, rules or sources live here.
PAGE_NEXT_STEPS = {
    'amt': [_NS_W4, _NS_QUARTERLY, _NS_BRACKETS],
    'education_credit': [_NS_REFUND, _NS_CTC,
        _ns('Paid tuition for a child with a job?', 'A student with investment income may owe tax at the parents\' rate.',
            '/kiddie-tax-calculator', 'Kiddie tax calculator')],
    'substantial_presence': [
        _ns('Resident? Set your withholding', 'A resident alien generally files Form 1040 and fills out a W-4 like a U.S. citizen.',
            '/w4-calculator', 'W-4 calculator'),
        _NS_REFUND,
        _ns('See your bracket', 'Residents are taxed on the 2026 brackets for their filing status.',
            '/2026-tax-brackets', '2026 tax brackets')],
    'bonus': [_NS_REFUND,
              _ns('See a regular paycheck', 'Your normal take-home pay, with federal, FICA and state lines.',
                  '/paycheck-calculator', 'Paycheck calculator'),
              _NS_W4],
    'charitable': [_ns('Itemizing?', 'State and local taxes add to your itemized total too.',
                       '/salt-deduction-calculator', 'SALT deduction calculator'),
                   _NS_REFUND, _NS_BRACKETS],
    'child_tax_credit': [_NS_REFUND,
                         _ns('Get it in your paychecks', 'List the credit on your W-4 (Step 3) so less is withheld.',
                             '/w4-calculator', 'W-4 calculator'),
                         _ns('Paying for child care?', 'A dependent care FSA or the child care credit can cut your tax too.',
                             '/dependent-care-fsa-calculator', 'Dependent care calculator')],
    'dependent_care': [_NS_CTC, _NS_REFUND],
    'eitc': [_NS_REFUND, _NS_CTC,
             _ns('Saving for retirement?', 'Low and moderate earners may get a federal match on retirement savings.',
                 '/savers-match-calculator', "Saver's Match calculator")],
    'gambling': [_ns('No tax taken out of a win?', 'A quarterly estimated payment can cover tax that was not withheld.',
                     '/quarterly-estimated-tax-calculator', 'Quarterly payment calculator'),
                 _NS_REFUND, _NS_STATE],
    'gift': [_ns('Gave investments to a child?', "A child's investment income over a set amount can be taxed at the parent's rate.",
                 '/kiddie-tax-calculator', 'Kiddie tax calculator'),
             _ns('Selling the gift later?', 'The person who gets a gift usually keeps the giver’s cost, so a later sale can owe capital gains tax.',
                 '/capital-gains-tax-calculator', 'Capital gains calculator')],
    'home_office': [_NS_1099,
                    _ns('Drive for work too?', 'Business miles are another deduction for the self-employed.',
                        '/mileage-deduction-calculator', 'Mileage deduction calculator'),
                    _NS_QUARTERLY],
    'mileage': [_NS_1099,
                _ns('Work from home too?', 'A home office can be another deduction for the self-employed.',
                    '/home-office-deduction-calculator', 'Home office calculator'),
                _NS_QUARTERLY],
    'roth': [_ns('Taking money out instead?', 'See the tax and any early-withdrawal penalty on a 401(k) withdrawal.',
                 '/401k-withdrawal-tax-calculator', '401(k) withdrawal calculator'),
             _ns('No tax withheld from the conversion?', 'Tax that is not withheld is usually paid in quarterly estimated payments.',
                 '/quarterly-estimated-tax-calculator', 'Quarterly payment calculator'),
             _NS_BRACKETS],
    'salt': [_ns('Other itemized deductions', 'Gifts to charity add to your itemized total.',
                 '/charitable-deduction-calculator', 'Charitable deduction calculator'),
             _ns('Get it in your paychecks', 'If you itemize, list the extra deductions on your W-4 (Step 4(b)) so less is withheld.',
                 '/w4-calculator', 'W-4 calculator'),
             _NS_REFUND],
    'social_security': [_ns('Age 65 or older?', 'See the new senior deduction for 2025–2028.',
                            '/senior-tax-deduction-calculator', 'Senior deduction calculator'),
                        _ns('Taking required withdrawals?', 'Retirement plan withdrawals count toward the income that makes benefits taxable.',
                            '/rmd-calculator', 'RMD calculator'),
                        _ns('Cover the tax during the year', 'Ask SSA to withhold tax (Form W-4V) or pay quarterly.',
                            '/quarterly-estimated-tax-calculator', 'Quarterly payment calculator')],
    'refund': [_ns('Change what comes out of each check', 'A big refund or a bill means your withholding is off. See what to put on a new W-4.',
                   '/w4-calculator', 'W-4 calculator'),
               _NS_CTC,
               _ns('Working with a lower income?', 'See if you qualify for the earned income credit.',
                   '/earned-income-credit-calculator', 'Earned income credit calculator')],
    'trump_account': [_NS_CTC,
                      _ns('Paying for child care?', 'A dependent care FSA or the child care credit can cut your tax.',
                          '/dependent-care-fsa-calculator', 'Dependent care calculator')],
    'underpayment': [_ns('Avoid it next year', 'See how much to pay each quarter.',
                         '/quarterly-estimated-tax-calculator', 'Quarterly payment calculator'),
                     _ns('Or raise your withholding', 'Extra withholding on your W-4 (Step 4(c)) also counts as paid.',
                         '/w4-calculator', 'W-4 calculator')],
    'w2_vs_1099': [_NS_1099,
                   _ns('Self-employment tax alone', 'Social Security and Medicare on your own profit, both halves.',
                       '/self-employment-tax-calculator', 'Self-employment tax calculator'),
                   _ns('Earning more as a 1099?', 'Compare paying yourself as an S corporation.',
                       '/s-corp-tax-calculator', 'S corp calculator')],
    'w4': [_ns('See your take-home per check', 'Your paycheck with federal, FICA and state lines.',
               '/paycheck-calculator', 'Paycheck calculator'),
           _NS_REFUND,
           _ns('Paid overtime or tips?', 'The new deductions can go on your W-4 (Step 4(b)) if you qualify.',
               '/no-tax-on-overtime-calculator', 'Overtime', '/no-tax-on-tips-calculator', 'Tips')],
    'brackets_2026': [_NS_REFUND,
                      _ns('See it per paycheck', 'Your yearly tax, split into what comes out of each check.',
                          '/paycheck-calculator', 'Paycheck calculator'),
                      _ns('Planning ahead?', 'Next year’s brackets and standard deduction.',
                          '/2027-tax-brackets', '2027 tax brackets')],
    'brackets_2027': [_ns('Filing for 2026 now?', 'The return you file in 2027 uses the 2026 brackets.',
                          '/2026-tax-brackets', '2026 tax brackets'),
                      _ns('Set your 2027 withholding', 'A new W-4 changes your withholding from the next paycheck on.',
                          '/w4-calculator', 'W-4 calculator'),
                      _NS_REFUND],
    'scholarship': [_ns('Giving to charity too?', 'See what other gifts save if you itemize.',
                        '/charitable-deduction-calculator', 'Charitable deduction calculator'),
                    _NS_REFUND],
    'rmd': [_ns('Taking out more than the minimum?', 'See the tax on a larger withdrawal.',
                '/401k-withdrawal-tax-calculator', '401(k) withdrawal calculator'),
            _ns('Get Social Security too?', 'Withdrawals can make more of your benefits taxable.',
                '/social-security-tax-calculator', 'Social Security tax calculator'),
            _ns('No tax withheld?', 'Tax that is not withheld is usually paid in quarterly estimated payments.',
                '/quarterly-estimated-tax-calculator', 'Quarterly payment calculator')],
    'kiddie': [_NS_CTC,
               _ns('Saving for a child?', 'See how a Trump account could grow.',
                   '/trump-account-calculator', 'Trump account calculator')],
    'savers_match': [_ns('How much can you put in?', 'This year’s 401(k) and IRA contribution limits.',
                         '/401k-contribution-limits', 'Contribution limits'),
                     _NS_REFUND],
    's_corp': [_NS_QUARTERLY,
               _ns('Self-employment tax alone', 'Social Security and Medicare on your own profit, both halves.',
                   '/self-employment-tax-calculator', 'Self-employment tax calculator'),
               _NS_1099],
    'withdrawal': [_ns('Must take money out each year?', 'See your required minimum distribution.',
                       '/rmd-calculator', 'RMD calculator'),
                   _ns('Converting instead?', 'See the tax on moving money to a Roth IRA.',
                       '/roth-conversion-tax-calculator', 'Roth conversion calculator'),
                   _NS_QUARTERLY],
}


def next_steps(page, state=None):
    """'What to do with this number' links shown right after a result
    (design 2026-12-10 c). Links only; caps read from rules_2026.json, no new
    tax numbers. page: 'deduction' (overtime/tips/senior/car loan), 'state',
    'gig' (1099/SE/DoorDash/Uber), 'estimated' or 'paycheck' (state paycheck pages)."""
    r = taxcalc.RULES
    money = lambda n: f"${n:,.0f}"
    if page == 'deduction':
        return [
            {'title': 'Claim it on your 2026 return',
             'text': 'This deduction goes on Schedule 1-A, filed with your Form 1040.',
             'url': '/schedule-1-a', 'link': 'Schedule 1-A, line by line'},
            {'title': 'Or get it in your paychecks',
             'text': 'Withholding leaves it out unless you list deductions on your W-4 (Step 4(b)).',
             'url': '/paycheck-calculator', 'link': 'See your take-home per check'},
        ]
    penalty = {'title': 'Missed a quarterly payment?',
               'text': 'The IRS can charge a penalty on payments that are late or too small.',
               'url': '/underpayment-penalty-calculator', 'link': 'Underpayment penalty calculator'}
    w4_extra = {'title': 'Also have a W-2 job?',
                'text': 'You can cover this tax with extra withholding from each paycheck instead (W-4 Step 4(c)).',
                'url': '/paycheck-calculator', 'link': 'See your take-home per check'}
    if page == 'gig':  # 1099, self-employment, DoorDash, Uber (design 2026-12-10 g)
        return [
            {'title': 'Pay it during the year',
             'text': 'Usually no tax is taken out of 1099 pay, so it is paid in four quarterly estimated payments.',
             'url': '/quarterly-estimated-tax-calculator', 'link': 'Your quarterly payment amounts'},
            penalty, w4_extra,
        ]
    if page == 'estimated':
        return [
            {'title': 'Make a payment',
             'text': 'Pay from your bank account with IRS Direct Pay (no fee, no sign-in); choose "Estimated tax" as the reason.',
             'url': 'https://www.irs.gov/payments/pay-personal-taxes-from-your-bank-account', 'link': 'IRS Direct Pay'},
            penalty, w4_extra,
        ]
    if page == 'capital_gains':  # design 2026-12-13 b; links only
        return [
            {'title': 'No tax was taken out of the sale',
             'text': 'A large gain can mean you owe a quarterly estimated tax payment.',
             'url': '/quarterly-estimated-tax-calculator', 'link': 'Quarterly payment calculator'},
            {'title': 'Add your state',
             'text': 'Most states tax capital gains as regular income. This estimate is federal only.',
             'url': '/all-calculators', 'link': 'Find your state calculator'},
            {'title': 'See all your brackets',
             'text': 'Short-term gains and your other income use the regular 10% to 37% brackets.',
             'url': '/2026-tax-brackets', 'link': '2026 tax brackets'},
        ]
    if page in PAGE_NEXT_STEPS:  # design 2026-12-14; links only
        return [dict(st) for st in PAGE_NEXT_STEPS[page]]
    if page == 'paycheck':
        return [
            {'title': 'Check your whole-year tax',
             'text': 'Withholding is a guess at your tax. See what you may owe or get back for 2026.',
             'url': f"/tax-calculator/{state['slug']}",
             'link': f"{state['name']} income tax calculator" + ('' if state_is_verified(state) else ': not verified yet')},
            {'title': 'Paid overtime or tips?',
             'text': 'If you qualify for the new deductions, list them on your W-4 (Step 4(b)) so less is withheld.',
             'url': '/no-tax-on-overtime-calculator', 'link': 'Overtime',
             'url2': '/no-tax-on-tips-calculator', 'link2': 'Tips'},
            {'title': 'Side gig (1099)?',
             'text': 'No tax is taken out of most 1099 pay. Pay it quarterly or add extra withholding here.',
             'url': '/quarterly-estimated-tax-calculator', 'link': 'Quarterly payment calculator'},
        ]
    pay_url = f"/paycheck-calculator/{state['slug']}" if paycheck_page_ok(state) else '/paycheck-calculator'
    pay_link = f"{state['name']} paycheck calculator" if paycheck_page_ok(state) else 'Paycheck calculator'
    return [
        {'title': 'See it per paycheck',
         'text': 'Your yearly tax, split into what comes out of each check.',
         'url': pay_url, 'link': pay_link},
        {'title': 'Paid overtime or tips?',
         'text': f"New deductions: up to {money(r['no_tax_on_overtime']['cap']['single'])} of overtime "
                 f"({money(r['no_tax_on_overtime']['cap']['married'])} joint) and {money(r['no_tax_on_tips']['cap'])} "
                 f"of tips. Not in this estimate.",
         'url': '/no-tax-on-overtime-calculator', 'link': 'Overtime',
         'url2': '/no-tax-on-tips-calculator', 'link2': 'Tips'},
        {'title': 'Self-employed (1099)?',
         'text': 'Usually no tax is taken out of 1099 pay, so it is paid in quarterly estimated payments.',
         'url': '/quarterly-estimated-tax-calculator', 'link': 'Quarterly payment calculator'},
    ]


app.jinja_env.globals['next_steps'] = next_steps


@app.route('/')
def home():
    return render_template('index.html', states=STATES, new_law_cards=new_law_cards())


@app.route('/tax-calculator/')
def state_picker():
    """Home page state picker without JavaScript: /tax-calculator/?state=ohio -> state page."""
    slug = request.args.get('state', '')
    if any(s['slug'] == slug for s in STATES):
        return redirect(f'/tax-calculator/{slug}', code=302)
    return redirect('/', code=302)

STATE_EXAMPLE = {'income': 150000.0, 'filing': 'married'}


def state_is_verified(state):
    return bool(state.get('source') and state.get('verified'))


app.jinja_env.globals['state_is_verified'] = state_is_verified


def state_top_bracket(r, state, verified):
    """C7: the state bracket row that the engine's own state taxable income
    (r['state_detail']['taxable']) falls in, read from the same
    state['brackets'][filing] rows taxcalc.state_bracket_tax uses (a row
    [low, high, rate] covers low < taxable <= high). Display only; no new
    numbers. None for unverified states, no-tax states, table-based states,
    flat (one-row) states and $0 state taxable income."""
    if not (verified and state and state.get('has_income_tax')) or state.get('tax_table'):
        return None
    rows = (state.get('brackets') or {}).get(r.get('filing_status')) or []
    if len(rows) < 2:
        return None
    taxable = (r.get('state_detail') or {}).get('taxable') or 0.0
    if taxable <= 0:
        return None
    for low, high, rate in rows:
        if low < taxable <= high:
            return {'rate': rate, 'low': low, 'high': high,
                    'pct': ('%.3f' % (rate * 100)).rstrip('0').rstrip('.') + '%'}
    return None

TITLE_MAX = 65  # Google shows ~60 characters; R43 keeps every <title> at or under 65.


def fit_title(t):
    """Drop the ' | StatesTaxCalc' brand suffix when it pushes a title past
    TITLE_MAX; the page's own words stay as written."""
    t = ' '.join(str(t).split())
    if len(t) > TITLE_MAX and t.endswith(' | StatesTaxCalc'):
        t = t[:-len(' | StatesTaxCalc')]
    return Markup(t)


app.jinja_env.filters['fit_title'] = fit_title

# R45: JSON-LD on every page (base.html). BreadcrumbList everywhere,
# WebApplication on calculator pages, Organization on /about. No ratings.
# Final host: apex 301s to www (Brock checked 2026-12-13, Inbox #29 item 2).
SITE_URL = 'https://www.statestaxcalc.com'



# R82: Open Graph / Twitter card tags on every HTML page, built from the page's
# own <title>, meta description and canonical (no new copy).
_OG_TITLE = re.compile(r'<title>(.*?)</title>', re.S)
_OG_DESC = re.compile(r'<meta name="description" content="([^"]*)"')
_OG_CAN = re.compile(r'<link rel="canonical" href="([^"]+)"')


@app.after_request
def add_open_graph(resp):
    if resp.status_code != 200 or resp.direct_passthrough or not resp.mimetype == 'text/html':
        return resp
    html = resp.get_data(as_text=True)
    if 'property="og:title"' in html or '</head>' not in html:
        return resp
    t, d, c = _OG_TITLE.search(html), _OG_DESC.search(html), _OG_CAN.search(html)
    if not t:
        return resp
    tags = [f'<meta property="og:type" content="website">',
            f'<meta property="og:site_name" content="StatesTaxCalc">',
            f'<meta property="og:title" content="{t.group(1).strip()}">']
    if d:
        tags.append(f'<meta property="og:description" content="{d.group(1)}">')
    if c:
        tags.append(f'<meta property="og:url" content="{c.group(1)}">')
    tags += [f'<meta property="og:image" content="{SITE_URL}/static/og-image.png">',
             '<meta property="og:image:width" content="1200">',
             '<meta property="og:image:height" content="630">',
             '<meta name="twitter:card" content="summary_large_image">']
    resp.set_data(html.replace('</head>', '    ' + '\n    '.join(tags) + '\n</head>', 1))
    return resp

JSONLD_PARENTS = {
    'tax-calculator': ('State tax calculators', '/all-calculators'),
    'paycheck-calculator': ('Paycheck calculators', '/paycheck-calculator'),
    'blog': ('Tax guides', '/blog'),
    'no-tax-on-overtime-calculator': ('No tax on overtime calculator', '/no-tax-on-overtime-calculator'),
    'no-tax-on-tips-calculator': ('No tax on tips calculator', '/no-tax-on-tips-calculator'),
    '1099-tax-calculator': ('1099 tax calculator', '/1099-tax-calculator'),
}


def jsonld(title):
    """<script type="application/ld+json"> for the current request path."""
    path = request.path.rstrip('/') or '/'
    name = html_lib.unescape(' '.join(str(title).split())).replace(' | StatesTaxCalc', '')
    crumbs = [('Home', '/')]
    parts = [p for p in path.split('/') if p]
    if len(parts) > 1 and parts[0] in JSONLD_PARENTS:
        crumbs.append(JSONLD_PARENTS[parts[0]])
    if path != '/':
        crumbs.append((name, path))
    graph = [{'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE_URL + (u if u != '/' else '/')}
        for i, (n, u) in enumerate(crumbs)]}]
    if 'calculator' in path:
        graph.append({'@type': 'WebApplication', 'name': name, 'url': SITE_URL + path,
                      'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Any',
                      'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}})
    if path == '/about':
        graph.append({'@type': 'Organization', 'name': 'StatesTaxCalc', 'url': SITE_URL + '/'})
    data = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
    data = data.replace('</', '<\\/')
    return Markup('<script type="application/ld+json">' + data + '</script>')


app.jinja_env.globals['jsonld'] = jsonld


def pct_str(rate):
    """0.0202 -> '2.02%', 0.025234 -> '2.5234%' (no rounding of the state's rate)."""
    return f"{rate * 100:.4f}".rstrip('0').rstrip('.') + '%'


app.jinja_env.globals['pct_str'] = pct_str

# USPS postal abbreviations, for short-form searches ("pa tax calculator").
STATE_ABBR = {
    'alabama': 'AL',
    'alaska': 'AK',
    'arizona': 'AZ',
    'arkansas': 'AR',
    'california': 'CA',
    'colorado': 'CO',
    'connecticut': 'CT',
    'delaware': 'DE',
    'district-of-columbia': 'DC',
    'florida': 'FL',
    'georgia': 'GA',
    'hawaii': 'HI',
    'idaho': 'ID',
    'illinois': 'IL',
    'indiana': 'IN',
    'iowa': 'IA',
    'kansas': 'KS',
    'kentucky': 'KY',
    'louisiana': 'LA',
    'maine': 'ME',
    'maryland': 'MD',
    'massachusetts': 'MA',
    'michigan': 'MI',
    'minnesota': 'MN',
    'mississippi': 'MS',
    'missouri': 'MO',
    'montana': 'MT',
    'nebraska': 'NE',
    'nevada': 'NV',
    'new-hampshire': 'NH',
    'new-jersey': 'NJ',
    'new-mexico': 'NM',
    'new-york': 'NY',
    'north-carolina': 'NC',
    'north-dakota': 'ND',
    'ohio': 'OH',
    'oklahoma': 'OK',
    'oregon': 'OR',
    'pennsylvania': 'PA',
    'rhode-island': 'RI',
    'south-carolina': 'SC',
    'south-dakota': 'SD',
    'tennessee': 'TN',
    'texas': 'TX',
    'utah': 'UT',
    'vermont': 'VT',
    'virginia': 'VA',
    'washington': 'WA',
    'west-virginia': 'WV',
    'wisconsin': 'WI',
    'wyoming': 'WY',
}
app.jinja_env.globals['STATE_ABBR'] = STATE_ABBR


@app.route('/robots.txt')
def robots():
    body = 'User-agent: *\nAllow: /\nDisallow: /calculate\n\nSitemap: ' + SITE_URL + '/sitemap.xml\n'
    return body, 200, {'Content-Type': 'text/plain; charset=utf-8'}


# States whose page shows a take-home table at five salaries (single filer),
# computed by the engine (backlog R30).
SALARY_TABLE_STATES = {'illinois'}
SALARY_TABLE_INCOMES = [40000.0, 60000.0, 80000.0, 120000.0, 200000.0]


def salary_table(state):
    rows = []
    for inc in SALARY_TABLE_INCOMES:
        r = taxcalc.calculate(inc, 'single', state=state)
        rows.append({'income': inc, 'federal': r['federal_income_tax'], 'fica': r['payroll']['total'],
                     'state': r['state_tax'], 'take_home': r['take_home']})
    return rows


def ny_recapture_example(state, income, filing):
    """R31: the New York tax computation worksheet (Tax Law 601(d-5), 2026
    IT-2105-I) for the page example, step by step, from the same engine."""
    rule = state['ny_recapture']
    d = taxcalc.state_income_tax(income, filing, state)
    taxable = d['taxable']
    table = (taxcalc.state_table_tax(taxable, state['tax_table'][filing]) if state.get('tax_table')
             else taxcalc.state_bracket_tax(taxable, state['brackets'][filing]))
    total = taxcalc.ny_recapture_tax(income, taxable, filing, table, rule)
    out = {'agi': income, 'filing': filing, 'taxable': taxable, 'table': round(table, 2),
           'total': round(total, 2), 'recapture': round(total - table, 2),
           'start': rule['agi_start'], 'window': rule['window'],
           'bands': {f: rule['bands'][f] for f in ('single', 'married', 'hoh') if f in rule['bands']},
           'first_rate': rule['first_rate'][filing], 'flat_over': rule['flat_over_agi'],
           'flat_rate': rule['flat_rate'], 'branch': None}
    band = next(((st, b, inc) for st, b, inc in reversed(rule['bands'][filing]) if taxable > st), None)
    if income <= rule['agi_start']:
        out['branch'] = 'none'
    elif band:
        st, b, inc = band
        out.update(branch='band', band_start=st, base=b, incremental=inc,
                   frac=round(min(income - st, rule['window']) / rule['window'], 4))
    else:
        flat = taxable * rule['first_rate'][filing]
        out.update(branch='first', excess=income - rule['agi_start'], flat=round(flat, 2),
                   diff=round(flat - table, 2),
                   frac=min(1.0, round((income - rule['agi_start']) / rule['window'], 4)))
    out['source'] = next((x for x in state['sources'] if x['what'].startswith('Worksheets')), state['sources'][0])
    return out


@app.route('/tax-calculator/<slug>')
def state_page(slug):
    state = next((s for s in STATES if s['slug'] == slug), None)
    if not state:
        abort(404)
    
    # Filter for blogs that mention this state's name
    related_blogs = [
        post for post in blogs 
        if state['name'].lower() in post['title'].lower() 
        or state['name'].lower() in post['content'].lower()
    ]
    
    # Fallback to general guides if no state-specific match
    if not related_blogs:
        related_blogs = blogs[:3]

    # Server-rendered default example so the numbers are in the raw HTML.
    # State tax is only shown for states whose data carries a source and a
    # verified date (data/states.json is still being re-sourced, backlog T8).
    verified = state_is_verified(state)
    example = taxcalc.calculate(STATE_EXAMPLE['income'], STATE_EXAMPLE['filing'],
                                state=state if verified else None, state_payroll=verified)
    ex_nyc = None
    if verified and state.get('nyc_tax'):  # same example, living in New York City
        ex_nyc = taxcalc.calculate(STATE_EXAMPLE['income'], STATE_EXAMPLE['filing'],
                                   state=dict(state, nyc=True))['state_detail']['nyc']
    return render_template(
        'state_calculator.html',
        ex_nyc=ex_nyc,
        state=state,
        states=STATES,
        related_blogs=related_blogs[:3],
        ex=example,
        ex_inp=STATE_EXAMPLE,
        state_verified=verified,
        rules=taxcalc.RULES,
        bd=breakdown(example, state['name'], verified),
        paycheck_ok=paycheck_page_ok(state),
        salary_table=salary_table(state) if verified and slug in SALARY_TABLE_STATES else None,
        state_payroll=taxcalc.RULES['state_payroll'].get(slug, []) if isinstance(taxcalc.RULES['state_payroll'].get(slug), list) else [],
        tt=tax_table(example, state, verified),
        conf_row=next((r for r in tracker_rows() if r['slug'] == slug), None),
        nyr=ny_recapture_example(state, STATE_EXAMPLE['income'], STATE_EXAMPLE['filing']) if verified and state.get('ny_recapture') else None,
        ot_tips_pages=OT_TIPS_STATE_PAGES,
        rate_answer=state_rate_answer(state) if verified and state.get('has_income_tax') else None,
        top_bracket=state_top_bracket(example, state, verified),
    )

@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json(silent=True) or {}
    try:
        income = float(data.get('income', 0) or 0)
    except (TypeError, ValueError):
        return jsonify({'error': 'invalid income'}), 400
    state = next((s for s in STATES if s['slug'] == data.get('state_slug')), None)
    # Only apply state tax for states whose data has a source + verified date
    # (data/states.json is being re-sourced, backlog T8). Others: federal + FICA.
    verified = bool(state) and state_is_verified(state)
    if verified and state.get('county_tax'):  # Indiana: county picked on the page
        state = dict(state, county=data.get('county'))
    if verified and state.get('nyc_tax'):  # New York: NYC resident box on the page
        state = dict(state, nyc=bool(data.get('nyc')))
    if verified and state.get('dependent_credit'):  # California: dependent exemption credit
        try:
            deps = max(0, min(20, int(float(data.get('dependents') or 0))))
        except (TypeError, ValueError):
            deps = 0
        state = dict(state, dependents=deps)
    r = taxcalc.calculate(
        income,
        filing=data.get('filing_status', 'single'),
        is_1099=bool(data.get('is_1099', False)),
        state=state if verified else None,
        overtime_premium=data.get('overtime_premium', 0),
        tips=data.get('tips', 0),
        seniors=data.get('seniors', 0),
        state_payroll=verified,
    )
    # Legacy keys kept for calculator.js
    r['federal_tax'] = r['federal_income_tax']
    r['fica_tax'] = r['payroll']['total']
    r['se_tax_only'] = r['payroll']['total'] if r['is_1099'] else 0.0
    r['state_verified'] = verified
    r['state_name'] = state['name'] if state else None
    r['table'] = tax_table(r, state, verified)
    r['top_bracket'] = state_top_bracket(r, state, verified)  # C7
    # R61: optional state tax withheld (W-2 box 17) -> state refund (+) or amount owed (-).
    r['state_withheld'] = None
    r['state_refund'] = None
    sw = data.get('state_withheld')
    if verified and state.get('has_income_tax') and sw not in (None, ''):
        try:
            sw = max(0.0, float(sw))
        except (TypeError, ValueError):
            sw = None
        if sw is not None:
            # Box 17 is state tax only; NYC and Indiana county tax are local (box 19).
            sd = r.get('state_detail') or {}
            local = sum((sd.get(k) or {}).get('tax', 0.0) for k in ('nyc', 'county') if isinstance(sd.get(k), dict))
            r['state_only_tax'] = round(r['state_tax'] - local, 2)
            r['state_withheld'] = round(sw, 2)
            r['state_refund'] = round(sw - r['state_only_tax'], 2)
    if not verified:
        r['state_tax'] = None
    return jsonify(r)

def _num(args, key, default, lo=0.0, hi=10_000_000.0):
    """Read a non-negative number from query args; fall back to default."""
    try:
        v = float(str(args.get(key, '')).replace(',', '').replace('$', ''))
    except (TypeError, ValueError):
        return default
    return min(max(v, lo), hi)


# Worked example shown when the page loads (server-rendered for Google and
# for anyone without JS). Fictional worker: $28/hr, 6 OT hours a week.
OT_EXAMPLE = {'filing': 'single', 'wages': 70840.0, 'rate': 28.0,
              'hours': 6.0, 'weeks': 50.0, 'qualified': 0.0}


def stat_row(r, name, used, cap):
    """Display-only stats under the hero numbers: bracket, federal income tax
    as a share of pay, and how much of the deduction limit is used. Every value
    comes from the engine result; no new tax numbers."""
    gross = r['gross_income']
    return {
        'bracket_pct': round(taxcalc.marginal_rate(r['taxable_income'], r['filing_status']) * 100),
        'fed_pct': f"{(r['federal_income_tax'] / gross * 100) if gross else 0.0:.1f}",
        'name': name, 'used': used, 'cap': cap,
        'used_pct': round(min(100.0, used / cap * 100)) if cap else 0,
    }


TABLE_STEP = 100.0  # marginal rate = extra tax on the next $100 of pay


def state_rate_answer(state):
    """R70: one-sentence answer to "What is the <State> income tax rate in
    2026?" built only from states.json single-filer brackets (no new numbers)."""
    rows = (state.get('brackets') or {}).get('single') or []
    if not rows:
        return None
    pct = lambda r: ('%.3f' % (r * 100)).rstrip('0').rstrip('.') + '%'
    money = lambda n: f"${n:,.0f}"
    name = state['name']
    rates = [r for _, _, r in rows]
    if len(rows) == 1:
        return f"{name} has a flat income tax: {pct(rates[0])} of taxable income in 2026."
    zero = rows[0][2] == 0
    body = rows[1:] if zero else rows
    extra = ''
    if len(body) > 2 and body[-1][0] >= 1_000_000:
        extra = f", plus {pct(body[-1][2])} on taxable income over {money(body[-1][0])}"
        body = body[:-1]
    lo, hi = body[0][2], body[-1][2]
    out = f"{name} taxes 2026 taxable income at rates from {pct(lo)} to {pct(hi)}{extra}."
    if zero:
        out += f" The first {money(rows[0][1])} (single) is taxed at 0%."
    out += f" For a single filer the {pct(hi)} rate starts at {money(body[-1][0])}."
    return out


def tax_table(r, state=None, state_verified=False):
    """Display-only breakdown table for state pages (design 2026-12-09 f,
    SmartAsset-style): each tax with its amount, marginal rate (extra tax on the
    next $100 of pay, figured by running the same engine again) and effective
    rate (amount / gross pay). No new tax numbers or rules."""
    gross = r['gross_income']
    st = state if state_verified else None
    with_sp = bool(st) and bool((r.get('state_payroll') or {}).get('items'))
    nxt = taxcalc.calculate(r['income'] + TABLE_STEP, r['filing_status'],
                            is_1099=r['is_1099'], state=st, state_payroll=with_sp)

    def row(key, label, amt, amt_next):
        marg = max(0.0, (amt_next - amt) / TABLE_STEP * 100)
        eff = (amt / gross * 100) if gross else 0.0
        return {'key': key, 'label': label, 'amount': amt,
                'marginal': f'{marg + 1e-9:.2f}'.rstrip('0').rstrip('.'), 'effective': f'{eff + 1e-9:.1f}'}

    rows = [row('federal', 'Federal income tax', r['federal_income_tax'], nxt['federal_income_tax']),
            row('fica', 'Self-employment tax' if r['is_1099'] else 'FICA (Social Security + Medicare)',
                r['payroll']['total'], nxt['payroll']['total'])]
    state_name = state['name'] if state else 'State'
    if state_verified:
        rows.append(row('state', f'{state_name} state + county tax' if state.get('county_tax') else
                        (f'{state_name} State + New York City tax' if state.get('nyc') else f'{state_name} state tax'),
                        r['state_tax'], nxt['state_tax']))
    sp_now = r['state_payroll']['total'] if with_sp else 0.0
    sp_next = nxt['state_payroll']['total'] if with_sp else 0.0
    if with_sp:  # R60: employee-paid state payroll premiums (SDI, PFML, TDI ...)
        names = ', '.join(i['short'] for i in r['state_payroll']['items'])
        rows.append(row('payroll', f'{state_name} payroll premiums ({names})', sp_now, sp_next))
    total_now = r['federal_income_tax'] + r['payroll']['total'] + (r['state_tax'] if state_verified else 0.0) + sp_now
    total_next = nxt['federal_income_tax'] + nxt['payroll']['total'] + (nxt['state_tax'] if state_verified else 0.0) + sp_next
    total = row('total', 'Total tax', total_now, total_next)
    return {'rows': rows, 'total': total, 'take_home': r['take_home'],
            'take_home_pct': f"{(r['take_home'] / gross * 100) if gross else 0.0:.1f}",
            'state_missing': None if state_verified else f'{state_name} state tax: not included yet'}


def breakdown(r, state_name=None, state_verified=False):
    """Display-only split of gross pay for the breakdown bar (design 2026-12-09 e):
    take-home, federal income tax, state tax (verified states only) and FICA or
    self-employment tax, each as a share of gross. No new tax numbers."""
    gross = r['gross_income']
    parts = [('takehome', 'Take-home pay', r['take_home']),
             ('federal', 'Federal income tax', r['federal_income_tax'])]
    if state_verified:
        parts.append(('state', f"{state_name} state tax" if state_name else 'State tax', r['state_tax']))
    parts.append(('fica', 'Self-employment tax' if r['is_1099'] else 'FICA', r['payroll']['total']))
    sp = r.get('state_payroll') or {}
    if state_verified and sp.get('items'):
        parts.append(('payroll', f"{state_name} payroll premiums" if state_name else 'State payroll premiums', sp['total']))
    out = []
    for key, label, amt in parts:
        share = max(0.0, amt) / gross * 100 if gross else 0.0
        out.append({'key': key, 'label': label, 'amount': amt,
                    'pct': f'{share + 1e-9:.1f}', 'width': f'{share:.2f}'})
    note = None
    if state_name and not state_verified:
        note = f'{state_name} tax: not included yet'
    return {'parts': out, 'state_note': note}


def gig_breakdown(payout, parts, keep_label):
    """Display-only split of gig pay for the bar under the hero numbers (design
    2026-12-12): what is left plus each tax already shown on the page, each as a
    share of `payout` (pay minus app fees). parts = [(key, label, amount)]."""
    taxes = sum(max(0.0, a) for _, _, a in parts)
    rows = [('takehome', keep_label, max(0.0, payout - taxes))] + list(parts)
    out = []
    for key, label, amt in rows:
        share = max(0.0, amt) / payout * 100 if payout > 0 else 0.0
        out.append({'key': key, 'label': label, 'amount': amt,
                    'pct': f'{share + 1e-9:.1f}', 'width': f'{share:.2f}'})
    return {'parts': out, 'state_note': None}


def paycheck_breakdown(p, state_name):
    """Display-only split of one paycheck for the breakdown bar (design
    2026-12-11 c): every amount is already in the per-check table. Parts:
    take-home, federal withholding, state income tax (when withheld), FICA,
    state payroll premiums, and pre-tax 401(k)/health (money still yours or
    spent on coverage). Shares are of gross pay."""
    gross = p['gross']
    parts = [('takehome', 'Take-home pay', p['net']),
             ('federal', 'Federal income tax', p['federal_withholding'])]
    if p.get('state_income_tax'):
        parts.append(('state', f'{state_name} income tax', p['state_income_tax']))
    parts.append(('fica', 'Social Security + Medicare', p['social_security'] + p['medicare']))
    payroll = sum(l['amount'] for l in p.get('state_lines') or [])
    if payroll:
        parts.append(('payroll', f'{state_name} payroll premiums', payroll))
    pretax = (p.get('pretax_401k') or 0) + (p.get('pretax_health') or 0)
    if pretax:
        parts.append(('pretax', '401(k) + pre-tax health', pretax))
    out = []
    for key, label, amt in parts:
        share = max(0.0, amt) / gross * 100 if gross else 0.0
        out.append({'key': key, 'label': label, 'amount': amt,
                    'pct': f'{share + 1e-9:.1f}', 'width': f'{share:.2f}'})
    return {'parts': out, 'state_note': None}


app.jinja_env.globals['paycheck_breakdown'] = paycheck_breakdown
app.jinja_env.globals['gig_breakdown'] = gig_breakdown


# Schedule 1-A guide. Fictional filer: single, born 1960, MAGI $108,400,
# $3,200 tips (W-2 code TP), $6,000 overtime premium (W-2 code TT),
# $2,400 interest on a new U.S.-assembled car loan.
S1A_EXAMPLE = {'filing': 'single', 'magi': 108400.0, 'tips': 3200.0,
               'overtime': 6000.0, 'car_interest': 2400.0, 'seniors': 1}


@app.route('/schedule-1-a')
def schedule_1a_guide():
    e = S1A_EXAMPLE
    L = taxcalc.schedule_1a(e['filing'], e['magi'], e['tips'], e['overtime'],
                            e['car_interest'], e['seniors'])
    rules = taxcalc.RULES
    return render_template('schedule_1a.html', L=L, ex=e, rules=rules,
                           f=rules['schedule_1a'],
                           parts={p['part']: p for p in rules['schedule_1a']['parts']})


# Contribution limits page (R65). Fictional single worker, age 40, $70,000
# of wages, putting $6,000 a year into a traditional 401(k), 2026 rules.
CL_EXAMPLE = {'filing': 'single', 'wages': 70000.0, 'contribution': 6000.0, 'age': 40, 'year': 2026}


@app.route('/401k-contribution-limits')
def contribution_limits_page():
    a = request.args
    is_example = 'wages' not in a
    inp = dict(CL_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        try:
            yr = int(a.get('year', 2026))
        except ValueError:
            yr = 2026
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'wages': _num(a, 'wages', 0.0), 'contribution': _num(a, 'contribution', 0.0),
               'age': int(_num(a, 'age', 40.0, lo=18.0, hi=100.0)),
               'year': yr if yr in (2026, 2027) else 2026}
    r = taxcalc.contribution_tax_saved(inp['wages'], inp['contribution'], inp['filing'],
                                       inp['age'], inp['year'])
    return render_template('contribution_limits.html', r=r, inp=inp, is_example=is_example,
                           l26=taxcalc.RULES['contribution_limits'],
                           l27=taxcalc.RULES_2027['contribution_limits'], rules=taxcalc.RULES,
                           hsa27_quotes=[q for q in taxcalc.RULES_2027['contribution_limits']['quotes']
                                         if 'HSA' in q['where']])


# Federal scholarship tax credit (R64). Fictional married couple, $90,000 AGI,
# each gives $1,700 to a scholarship granting organization in 2027.
FSTC_EXAMPLE = {'filing': 'married', 'agi': 90000.0, 'you': 1700.0, 'spouse': 1700.0, 'state': 0.0}


@app.route('/scholarship-tax-credit-calculator')
def scholarship_credit_calculator():
    a = request.args
    is_example = 'agi' not in a
    inp = dict(FSTC_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'agi': _num(a, 'agi', 0.0), 'you': _num(a, 'you', 0.0, hi=1_000_000.0),
               'spouse': _num(a, 'spouse', 0.0, hi=1_000_000.0), 'state': _num(a, 'state', 0.0)}
    r = taxcalc.scholarship_credit(inp['filing'], inp['agi'], inp['you'], inp['spouse'], inp['state'])
    sc = taxcalc.RULES_2027['scholarship_credit']
    return render_template('scholarship_credit_calculator.html', r=r, inp=inp, is_example=is_example,
                           sc=sc, q={x['key']: x for x in sc['quotes']}, rules=taxcalc.RULES)


# RMD calculator, R81. Fictional single retiree born 1951 (75 in 2026),
# $500,000 IRA balance on Dec. 31, 2025, $30,000 Social Security, $10,000 pension.
RMD_EXAMPLE = {'balance': 500000.0, 'birth': 1951, 'filing': 'single', 'ss': 30000.0,
               'other': 10000.0, 'spouse65': True}


@app.route('/rmd-calculator')
def rmd_calculator():
    a = request.args
    is_example = 'balance' not in a
    inp = dict(RMD_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'balance': _num(a, 'balance', 0.0), 'birth': int(_num(a, 'birth', 1951, lo=1926, hi=1975)),
               'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'ss': _num(a, 'ss', 0.0), 'other': _num(a, 'other', 0.0),
               'spouse65': a.get('spouse65', 'yes') != 'no'}
    r = taxcalc.rmd(inp['balance'], inp['birth'], inp['filing'], inp['other'], inp['ss'], inp['spouse65'])
    return render_template('rmd_calculator.html', r=r, inp=inp, is_example=is_example,
                           R=taxcalc.RULES['rmd'], rules=taxcalc.RULES)


# Kiddie tax (Form 8615), R80. Fictional 15-year-old with $10,000 of interest
# from a custodial account, no job; married parents with $150,000 taxable income.
KT_EXAMPLE = {'unearned': 10000.0, 'earned': 0.0, 'parent': 150000.0, 'pfiling': 'married'}


@app.route('/kiddie-tax-calculator')
def kiddie_tax_calculator():
    a = request.args
    is_example = 'unearned' not in a
    inp = dict(KT_EXAMPLE)
    if not is_example:
        f = a.get('pfiling', 'married')
        inp = {'unearned': _num(a, 'unearned', 0.0), 'earned': _num(a, 'earned', 0.0),
               'parent': _num(a, 'parent', 0.0),
               'pfiling': f if f in taxcalc.FILING_STATUSES else 'married'}
    k = taxcalc.kiddie_tax(inp['unearned'], inp['earned'], inp['parent'], inp['pfiling'])
    return render_template('kiddie_tax_calculator.html', k=k, inp=inp, is_example=is_example,
                           kt=taxcalc.RULES['kiddie_tax'], rules=taxcalc.RULES)


# Saver's Match (2027) + Saver's Credit (2026), R62. Fictional married couple,
# $45,000 AGI, each puts $2,000 a year into an IRA or 401(k).
SM_EXAMPLE = {'filing': 'married', 'agi': 45000.0, 'you': 2000.0, 'spouse': 2000.0}


@app.route('/savers-match-calculator')
def savers_match_calculator():
    a = request.args
    is_example = 'agi' not in a
    inp = dict(SM_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'agi': _num(a, 'agi', 0.0), 'you': _num(a, 'you', 0.0, hi=100000.0),
               'spouse': _num(a, 'spouse', 0.0, hi=100000.0)}
    m = taxcalc.savers_match(inp['filing'], inp['agi'], inp['you'], inp['spouse'])
    c = taxcalc.savers_credit(inp['filing'], inp['agi'], inp['you'], inp['spouse'])
    return render_template('savers_match_calculator.html', m=m, c=c, inp=inp, is_example=is_example,
                           sm=taxcalc.RULES_2027['savers_match'], sc=taxcalc.RULES['savers_credit'],
                           rules=taxcalc.RULES)


# Trump account calculator. Example: a child born in 2026, family puts in
# $1,000 a year, no employer money, a 5% example return (the visitor picks the
# rate; the page also shows the 0% total).
TA_EXAMPLE = {'birth_year': 2026, 'family': 1000.0, 'employer': 0.0, 'rate': 5.0}


@app.route('/trump-account-calculator')
def trump_account_calculator():
    a = request.args
    is_example = 'birth_year' not in a
    inp = dict(TA_EXAMPLE)
    if not is_example:
        try:
            by = int(a.get('birth_year', 2026))
        except (TypeError, ValueError):
            by = 2026
        inp = {'birth_year': min(max(by, 2009), 2028),
               'family': _num(a, 'family', 0.0, hi=5000.0),
               'employer': _num(a, 'employer', 0.0, hi=2500.0),
               'rate': _num(a, 'rate', 0.0, lo=-20.0, hi=20.0)}
    r = taxcalc.trump_account(inp['birth_year'], inp['family'], inp['employer'], inp['rate'])
    zero = taxcalc.trump_account(inp['birth_year'], inp['family'], inp['employer'], 0.0)
    t = taxcalc.RULES['trump_account']
    return render_template('trump_account_calculator.html', r=r, zero=zero, inp=inp,
                           t=t, q={x['key']: x for x in t['quotes']},
                           is_example=is_example, rules=taxcalc.RULES)


# Dependent care FSA vs. credit. Fictional married couple, both working,
# $90,000 of W-2 wages, 2 children, $10,000 of daycare, $7,500 FSA offered.
DC_EXAMPLE = {'filing': 'married', 'wages': 90000.0, 'children': 2,
              'expenses': 10000.0, 'fsa': 7500.0}


@app.route('/dependent-care-fsa-calculator')
def dependent_care_calculator():
    a = request.args
    is_example = 'wages' not in a
    inp = dict(DC_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'married')
        inp = {'filing': f if f in ('single', 'hoh', 'married') else 'married',
               'wages': _num(a, 'wages', 0.0),
               'children': 2 if a.get('children') == '2' else 1,
               'expenses': _num(a, 'expenses', 0.0, hi=1_000_000.0),
               'fsa': _num(a, 'fsa', 0.0, hi=7500.0)}
    r = taxcalc.dependent_care(inp['filing'], inp['wages'], inp['children'],
                               inp['expenses'], inp['fsa'])
    d = taxcalc.RULES['dependent_care']
    return render_template('dependent_care_calculator.html', r=r, inp=inp, d=d,
                           q={x['key']: x for x in d['quotes']},
                           f27=taxcalc.RULES_2027['dependent_care_fsa'],
                           is_example=is_example, rules=taxcalc.RULES)


# SALT deduction. Fictional married couple: $250,000 MAGI, $12,000 state
# income tax + $9,000 property tax, $15,000 mortgage interest and gifts.
SALT_EXAMPLE = {'filing': 'married', 'magi': 250000.0, 'salt': 21000.0, 'other': 15000.0}


@app.route('/salt-deduction-calculator')
def salt_calculator():
    a = request.args
    is_example = 'magi' not in a
    inp = dict(SALT_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'married')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'married',
               'magi': _num(a, 'magi', 0.0),
               'salt': _num(a, 'salt', 0.0),
               'other': _num(a, 'other', 0.0)}
    r = taxcalc.salt_deduction(inp['filing'], inp['magi'], inp['salt'], inp['other'])
    s = taxcalc.RULES['salt']
    ladder = [taxcalc.salt_deduction('married', m, 10**7) for m in
              (505000, 550000, 600000, 606334, 1000000)]
    return render_template('salt_calculator.html', r=r, inp=inp, s=s, ladder=ladder,
                           is_example=is_example, rules=taxcalc.RULES)


# Charitable deduction. Fictional single filer: $60,000 AGI, gives $1,500 in
# cash to charities, $5,000 of other itemized deductions.
CHARITY_EXAMPLE = {'filing': 'single', 'agi': 60000.0, 'gifts': 1500.0, 'other': 5000.0}


@app.route('/charitable-deduction-calculator')
def charitable_calculator():
    a = request.args
    is_example = 'agi' not in a
    inp = dict(CHARITY_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'agi': _num(a, 'agi', 0.0), 'gifts': _num(a, 'gifts', 0.0),
               'other': _num(a, 'other', 0.0)}
    r = taxcalc.charitable_deduction(inp['filing'], inp['agi'], inp['gifts'], inp['other'])
    c = taxcalc.RULES['charitable']
    big = taxcalc.charitable_deduction('married', 400000, 20000, 40000)
    return render_template('charitable_calculator.html', r=r, inp=inp, c=c,
                           q={x['key']: x for x in c['quotes']}, big=big,
                           is_example=is_example, rules=taxcalc.RULES)


# AMT (R53). Fictional single filer: $250,000 of income (AGI), standard
# deduction, $150,000 incentive stock option spread on shares kept.
AMT_EXAMPLE = {'filing': 'single', 'income': 250000.0, 'itemized': 0.0, 'salt': 0.0,
               'iso': 150000.0, 'other': 0.0}


@app.route('/amt-calculator')
def amt_calculator():
    a = request.args
    is_example = 'income' not in a
    inp = dict(AMT_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'income': _num(a, 'income', 0.0), 'itemized': _num(a, 'itemized', 0.0),
               'salt': _num(a, 'salt', 0.0), 'iso': _num(a, 'iso', 0.0), 'other': _num(a, 'other', 0.0)}
    m = taxcalc.amt(inp['filing'], inp['income'], inp['itemized'], inp['salt'], inp['iso'], inp['other'])
    return render_template('amt_calculator.html', m=m, inp=inp, is_example=is_example, rules=taxcalc.RULES)


# Bonus (R49). Fictional single worker: $60,000 salary, $5,000 bonus paid as
# its own check.
BONUS_EXAMPLE = {'bonus': 5000.0, 'salary': 60000.0, 'filing': 'single', 'prior': 0.0}


@app.route('/bonus-tax-calculator')
def bonus_tax_calculator():
    a = request.args
    is_example = 'bonus' not in a
    inp = dict(BONUS_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'bonus': _num(a, 'bonus', 0.0), 'salary': _num(a, 'salary', 0.0),
               'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'prior': _num(a, 'prior', 0.0)}
    yr = bonus_year(a)
    b = taxcalc.bonus_tax(inp['bonus'], inp['salary'], inp['filing'], inp['prior'], year=yr)
    lo = taxcalc.bonus_tax(5000, 60000, 'single', year=yr)
    hi = taxcalc.bonus_tax(5000, 250000, 'single', year=yr)
    s = taxcalc.RULES_2027['supplemental_wages'] if yr == 2027 else taxcalc.RULES['supplemental_wages']
    return render_template('bonus_tax_calculator.html', b=b, inp=inp, lo=lo, hi=hi, yr=yr,
                           default_year=bonus_default_year(), s=s, tr=taxcalc.tax_rules(yr),
                           is_example=is_example, rules=taxcalc.RULES)


def bonus_default_year(today=None):
    """R78: bonuses paid from Jan. 1, 2027 use 2027 rules (Pub. 15-T (2027) is
    final; 2027 wage base and brackets in rules_2027.json)."""
    today = today or _today()
    return 2027 if today >= _date(2027, 1, 1) else 2026


def bonus_year(args):
    try:
        y = int(args.get('year', ''))
    except ValueError:
        y = None
    return y if y in (2026, 2027) else bonus_default_year()


# Tax refund (R42). Fictional single parent (head of household), two children
# under 17, $35,000 of W-2 wages, $1,500 of federal tax withheld (box 2).
REFUND_EXAMPLE = {'filing': 'hoh', 'wages': 35000.0, 'withheld': 1500.0, 'children': 2,
                  'others': 0, 'overtime': 0.0, 'tips': 0.0, 'seniors': 0, 'other': 0.0}


@app.route('/tax-refund-calculator')
def tax_refund_calculator():
    a = request.args
    is_example = 'wages' not in a
    inp = dict(REFUND_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'wages': _num(a, 'wages', 0.0), 'withheld': _num(a, 'withheld', 0.0),
               'children': int(_num(a, 'children', 0.0, hi=20.0)),
               'others': int(_num(a, 'others', 0.0, hi=20.0)),
               'overtime': _num(a, 'overtime', 0.0), 'tips': _num(a, 'tips', 0.0),
               'seniors': int(_num(a, 'seniors', 0.0, hi=2.0)), 'other': _num(a, 'other', 0.0)}
    p = taxcalc.refund_estimate(inp['filing'], inp['wages'], inp['withheld'], inp['children'],
                                inp['others'], inp['overtime'], inp['tips'], inp['seniors'],
                                inp['other'])
    # C4: the meta description quotes the worked example, always from the engine.
    ex = p if is_example else taxcalc.refund_estimate(*[REFUND_EXAMPLE[k] for k in (
        'filing', 'wages', 'withheld', 'children', 'others', 'overtime', 'tips', 'seniors', 'other')])
    return render_template('tax_refund_calculator.html', p=p, inp=inp, is_example=is_example,
                           rules=taxcalc.RULES, ex=ex, ex_inp=REFUND_EXAMPLE)


# W-4 check-up (R41). Fictional single worker paid $2,000 every two weeks,
# $10,000 of side income with no withholding, W-4 with no other entries.
W4_EXAMPLE = {'frequency': 'biweekly', 'filing': 'single', 'pay': 2000.0, 'pretax': 0.0,
              'step2': False, 'step3': 0.0, 'step4a': 0.0, 'step4b': 0.0, 'step4c': 0.0,
              'overtime': 0.0, 'tips': 0.0, 'seniors': 0, 'other': 10000.0,
              'children': 0, 'others': 0, 'target': 0.0}


@app.route('/w4-calculator')
def w4_calculator():
    a = request.args
    yr = paycheck_year(a)
    is_example = 'pay' not in a
    inp = dict(W4_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        fr = a.get('frequency', 'biweekly')
        inp = {'frequency': fr if fr in taxcalc.PAY_FREQUENCIES else 'biweekly',
               'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'pay': _num(a, 'pay', 0.0), 'pretax': _num(a, 'pretax', 0.0),
               'step2': a.get('step2') == '1', 'step3': _num(a, 'step3', 0.0),
               'step4a': _num(a, 'step4a', 0.0), 'step4b': _num(a, 'step4b', 0.0),
               'step4c': _num(a, 'step4c', 0.0), 'overtime': _num(a, 'overtime', 0.0),
               'tips': _num(a, 'tips', 0.0), 'seniors': int(_num(a, 'seniors', 0.0, hi=2.0)),
               'other': _num(a, 'other', 0.0), 'children': int(_num(a, 'children', 0.0, hi=20.0)),
               'others': int(_num(a, 'others', 0.0, hi=20.0)), 'target': _num(a, 'target', 0.0)}
    p = taxcalc.w4_plan(inp['frequency'], inp['filing'], inp['pay'], inp['pretax'], inp['step2'],
                        inp['step3'], inp['step4a'], inp['step4b'], inp['step4c'],
                        overtime_premium=inp['overtime'], tips=inp['tips'], seniors=inp['seniors'],
                        other_income=inp['other'], children=inp['children'],
                        other_dependents=inp['others'], target_refund=inp['target'], year=yr)
    e = W4_EXAMPLE
    ex = taxcalc.w4_plan(e['frequency'], e['filing'], e['pay'], other_income=e['other'], year=yr)
    # R59: ?year=2026|2027; default 2027 from 2027-01-01 (same switch as paycheck pages).
    return render_template('w4_calculator.html', p=p, inp=inp, is_example=is_example, ex=ex,
                           yr=yr, default_year=paycheck_default_year(),
                           rules=taxcalc.tax_rules(yr),
                           w=taxcalc._year_rules(yr)['withholding_pub15t'])


# Roth conversion. Fictional married couple, both 66: $40,000 Social Security,
# $50,000 pension and IRA withdrawals, converting $80,000 in 2026.
ROTH_EXAMPLE = {'filing': 'married', 'conversion': 80000.0, 'wages': 0.0,
                'other': 50000.0, 'ss': 40000.0, 'seniors': 2}


@app.route('/roth-conversion-tax-calculator')
def roth_conversion_calculator():
    a = request.args
    is_example = 'conversion' not in a
    inp = dict(ROTH_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'married')
        f = f if f in taxcalc.FILING_STATUSES else 'married'
        inp = {'filing': f, 'conversion': _num(a, 'conversion', 0.0),
               'wages': _num(a, 'wages', 0.0), 'other': _num(a, 'other', 0.0),
               'ss': _num(a, 'ss', 0.0),
               'seniors': max(0, min(int(_num(a, 'seniors', 0.0)), 2 if f == 'married' else 1))}
    r = taxcalc.roth_conversion(inp['conversion'], inp['filing'], inp['wages'], inp['other'],
                                inp['ss'], inp['seniors'])
    ladder = [taxcalc.roth_conversion(x, inp['filing'], inp['wages'], inp['other'], inp['ss'], inp['seniors'])
              for x in (10000, 25000, 50000, 100000, 200000)]
    return render_template('roth_conversion_calculator.html', r=r, inp=inp, ladder=ladder,
                           rc=taxcalc.RULES['roth_conversion'], sd=taxcalc.RULES['senior_deduction'],
                           is_example=is_example, rules=taxcalc.RULES)


# Gift tax. Fictional parent: $50,000 to one adult child in 2026, no gift
# splitting, no earlier taxable gifts.
GIFT_EXAMPLE = {'amount': 50000.0, 'recipients': 1, 'split': False, 'prior': 0.0}


@app.route('/gift-tax-calculator')
def gift_tax_calculator():
    a = request.args
    is_example = 'amount' not in a
    inp = dict(GIFT_EXAMPLE)
    if not is_example:
        inp = {'amount': _num(a, 'amount', 0.0, hi=100_000_000.0),
               'recipients': max(1, min(100, int(_num(a, 'recipients', 1.0) or 1))),
               'split': a.get('split') == '1',
               'prior': _num(a, 'prior', 0.0, hi=100_000_000.0)}
    r = taxcalc.gift_tax(inp['amount'], inp['recipients'], inp['split'], inp['prior'])
    g = taxcalc.RULES['gift_tax']
    ladder = [taxcalc.gift_tax(x) for x in (19000, 25000, 50000, 100000, 1000000)]
    return render_template('gift_tax_calculator.html', r=r, inp=inp, g=g, ladder=ladder,
                           is_example=is_example, rules=taxcalc.RULES,
                           g27=taxcalc.RULES_2027['gift_annual_exclusion'],
                           be27=taxcalc.RULES_2027['gift_estate_basic_exclusion'])


# Underpayment penalty. Fictional freelancer: 2026 tax $12,000, 2025 tax
# $8,000 (AGI under $150,000), no withholding, $1,000 paid each quarter.
UP_EXAMPLE = {'current_tax': 12000.0, 'prior_tax': 8000.0, 'high_agi': False,
              'withholding': 0.0, 'q1': 1000.0, 'q2': 1000.0, 'q3': 1000.0, 'q4': 1000.0,
              'no_prior': False}


@app.route('/underpayment-penalty-calculator')
def underpayment_penalty_calculator():
    a = request.args
    is_example = 'current_tax' not in a
    inp = dict(UP_EXAMPLE)
    if not is_example:
        inp = {'current_tax': _num(a, 'current_tax', 0.0),
               'prior_tax': _num(a, 'prior_tax', 0.0),
               'high_agi': a.get('high_agi') == '1',
               'no_prior': a.get('no_prior') == '1',
               'withholding': _num(a, 'withholding', 0.0),
               'q1': _num(a, 'q1', 0.0), 'q2': _num(a, 'q2', 0.0),
               'q3': _num(a, 'q3', 0.0), 'q4': _num(a, 'q4', 0.0)}
    r = taxcalc.underpayment_penalty(
        inp['current_tax'], None if inp['no_prior'] else inp['prior_tax'],
        200000.0 if inp['high_agi'] else 0.0, inp['withholding'],
        (inp['q1'], inp['q2'], inp['q3'], inp['q4']))
    u = taxcalc.RULES['underpayment_penalty']
    return render_template('underpayment_penalty_calculator.html', r=r, inp=inp, u=u,
                           e=taxcalc.RULES['estimated_tax'],
                           is_example=is_example, rules=taxcalc.RULES)


@app.route('/no-tax-on-overtime-calculator')
@app.route('/no-tax-on-overtime-calculator/<slug>')
def overtime_calculator(slug=None):
    if slug is not None and slug not in OT_TIPS_STATE_PAGES:
        abort(404)
    a = request.args
    is_example = 'wages' not in a
    inp = dict(OT_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {
            'filing': f if f in taxcalc.FILING_STATUSES else 'single',
            'wages': _num(a, 'wages', 0.0),
            'rate': _num(a, 'rate', 0.0, hi=10_000.0),
            'hours': _num(a, 'hours', 0.0, hi=100.0),
            'weeks': _num(a, 'weeks', 0.0, hi=53.0),
            'qualified': _num(a, 'qualified', 0.0),
        }
    from_hours = round(taxcalc.qualified_overtime_premium(inp['rate'], inp['hours'])
                       * inp['weeks'], 2)
    premium = inp['qualified'] if inp['qualified'] > 0 else from_hours
    r = taxcalc.calculate(inp['wages'], inp['filing'], overtime_premium=premium)
    rules = taxcalc.RULES
    o = rules['no_tax_on_overtime']
    f = inp['filing']
    magi = r['agi']
    excess = max(0.0, magi - o['phaseout_start'][f])
    capped = min(premium, inp['wages'], o['cap'][f])
    steps = {
        'premium': premium,
        'from_hours': from_hours,
        'used_override': inp['qualified'] > 0,
        'cap': o['cap'][f],
        'capped': capped,
        'phaseout_start': o['phaseout_start'][f],
        'excess': excess,
        'reduction': capped - r['overtime_deduction'],
        'taxable_without': max(0.0, r['agi'] - r['standard_deduction']),
        'tax_without': round(r['federal_income_tax'] + r['new_law_savings'], 2),
    }
    # FAQ example: fixed fictional case from rules_2026.json, computed by the engine.
    fx = o['faq']['example']
    fr = taxcalc.calculate(fx['wages'], fx['filing'], overtime_premium=fx['premium'])
    fq = {
        'wages': fx['wages'], 'premium': fx['premium'], 'filing': fx['filing'],
        'start': o['phaseout_start'][fx['filing']],
        'excess': max(0.0, fr['agi'] - o['phaseout_start'][fx['filing']]),
        'steps': int(max(0.0, fr['agi'] - o['phaseout_start'][fx['filing']]) // 1000),
        'deduction': fr['overtime_deduction'], 'savings': fr['new_law_savings'],
        'taxable_without': max(0.0, fr['agi'] - fr['standard_deduction']),
        'std': fr['standard_deduction'],
    }
    fq['reduction'] = fq['steps'] * o['phaseout_per_1000']
    st = stat_row(r, 'Overtime deduction', r['overtime_deduction'], o['cap'][f])
    stp = state_ot_tips('overtime', slug, r, premium, f) if slug else None
    if slug and not stp:
        abort(404)
    return render_template('overtime_calculator.html', r=r, inp=inp, s=steps,
                           rules=rules, is_example=is_example, fq=fq, st=st,
                           conf=state_conformity('overtime'), stp=stp)


TIPS_EXAMPLE = {'filing': 'single', 'wages': 38000.0, 'tips': 16000.0}


@app.route('/no-tax-on-tips-calculator')
@app.route('/no-tax-on-tips-calculator/<slug>')
def tips_calculator(slug=None):
    if slug is not None and slug not in OT_TIPS_STATE_PAGES:
        abort(404)
    a = request.args
    is_example = 'wages' not in a
    inp = dict(TIPS_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'wages': _num(a, 'wages', 0.0), 'tips': _num(a, 'tips', 0.0),
               'tp': _num(a, 'tp', 0.0)}
    # R40: W-2 box 12 code TP, when entered, replaces the tips estimate.
    inp.setdefault('tp', 0.0)
    if inp['tp'] > 0:
        inp['tips_estimate'], inp['tips'] = inp['tips'], inp['tp']
    r = taxcalc.calculate(inp['wages'], inp['filing'], tips=inp['tips'])
    rules = taxcalc.RULES
    t = rules['no_tax_on_tips']
    f = inp['filing']
    capped = min(inp['tips'], inp['wages'], t['cap'])
    steps = {
        'tips': min(inp['tips'], inp['wages']),
        'cap': t['cap'],
        'capped': capped,
        'phaseout_start': t['phaseout_start'][f],
        'excess': max(0.0, r['agi'] - t['phaseout_start'][f]),
        'reduction': capped - r['tips_deduction'],
        'taxable_without': max(0.0, r['agi'] - r['standard_deduction']),
        'tax_without': round(r['federal_income_tax'] + r['new_law_savings'], 2),
    }
    st = stat_row(r, 'Tips deduction', r['tips_deduction'], t['cap'])
    stp = state_ot_tips('tips', slug, r, min(inp['tips'], inp['wages']), f) if slug else None
    if slug and not stp:
        abort(404)
    return render_template('tips_calculator.html', r=r, inp=inp, s=steps,
                           rules=rules, is_example=is_example, st=st,
                           conf=state_conformity('tips'), stp=stp)


# Fictional buyer: single, $108,500 of W-2 pay, $4,000 of interest in 2026 on
# a loan for a new U.S.-assembled SUV bought in 2025.
CAR_LOAN_EXAMPLE = {'filing': 'single', 'wages': 108500.0, 'interest': 4000.0}


@app.route('/car-loan-interest-deduction-calculator')
def car_loan_calculator():
    a = request.args
    is_example = 'wages' not in a and 'interest' not in a
    inp = dict(CAR_LOAN_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'wages': _num(a, 'wages', 0.0), 'interest': _num(a, 'interest', 0.0)}
    r = taxcalc.calculate(inp['wages'], inp['filing'], car_loan_interest=inp['interest'])
    rules = taxcalc.RULES
    c = rules['car_loan_interest']
    f = inp['filing']
    capped = min(inp['interest'], c['cap'])
    excess = max(0.0, r['agi'] - c['phaseout_start'][f])
    steps = {
        'capped': capped,
        'phaseout_start': c['phaseout_start'][f],
        'excess': excess,
        'units': math.ceil(excess / 1000) if excess > 0 else 0,
        'reduction': capped - r['car_loan_deduction'],
        'taxable_without': max(0.0, r['agi'] - r['standard_deduction']),
        'tax_without': round(r['federal_income_tax'] + r['new_law_savings'], 2),
    }
    return render_template('car_loan_calculator.html', r=r, inp=inp, s=steps,
                           rules=rules, c=c, is_example=is_example)


# Fictional family: married filing jointly, $55,000 of W-2 pay, two children under 17.
CTC_EXAMPLE = {'filing': 'married', 'wages': 55000.0, 'children': 2, 'others': 0}


@app.route('/child-tax-credit-calculator')
def child_tax_credit_calculator():
    a = request.args
    is_example = 'wages' not in a
    inp = dict(CTC_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'wages': _num(a, 'wages', 0.0),
               'children': int(_num(a, 'children', 0.0, hi=20.0)),
               'others': int(_num(a, 'others', 0.0, hi=20.0))}
    r = taxcalc.calculate(inp['wages'], inp['filing'])
    # 3+ children: Schedule 8812 Part II-B alternative = Social Security +
    # Medicare withheld (W-2 wages: the employee FICA figured by the engine)
    # minus the earned income credit (taxcalc.eitc on the same wages).
    eic = taxcalc.eitc(inp['wages'], inp['filing'], inp['children'])['credit'] if inp['children'] >= 3 else 0.0
    ctc = taxcalc.child_tax_credit(inp['filing'], r['agi'], inp['children'], inp['others'],
                                   earned_income=inp['wages'],
                                   tax_before_credits=r['federal_income_tax'],
                                   social_security_taxes=r['payroll']['total'] if inp['children'] >= 3 else None,
                                   eic=eic)
    return render_template('child_tax_credit_calculator.html', r=r, ctc=ctc, inp=inp,
                           rules=taxcalc.RULES, c=taxcalc.RULES['child_tax_credit'],
                           is_example=is_example)


# Fictional worker: $25/hour, 40 regular + 10 overtime hours, 52 weeks.
OT_PAY_EXAMPLE = {'filing': 'single', 'rate': 25.0, 'regular': 40.0,
                  'overtime': 10.0, 'double': 0.0, 'weeks': 52.0}


@app.route('/overtime-calculator')
def overtime_pay_calculator():
    a = request.args
    is_example = 'rate' not in a
    inp = dict(OT_PAY_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'rate': _num(a, 'rate', 0.0, hi=10_000.0),
               'regular': _num(a, 'regular', 40.0, hi=40.0),
               'overtime': _num(a, 'overtime', 0.0, hi=128.0),
               'double': _num(a, 'double', 0.0, hi=128.0),
               'weeks': _num(a, 'weeks', 52.0, hi=53.0)}
    w = taxcalc.overtime_pay(inp['rate'], inp['regular'], inp['overtime'], inp['double'])
    weeks = inp['weeks']
    year = {k: round(w[k] * weeks, 2) for k in ('regular', 'overtime', 'double', 'total',
                                               'qualified_premium')}
    r = taxcalc.calculate(year['total'], inp['filing'],
                          overtime_premium=year['qualified_premium'])
    rules = taxcalc.RULES
    tax_rate = taxcalc.marginal_rate(r['taxable_income'], inp['filing'])
    m = two_rates_result(a)
    return render_template('overtime_pay_calculator.html', w=w, y=year, r=r, inp=inp,
                           rules=rules, tax_rate=tax_rate, is_example=is_example, m=m)


# Fictional worker with two pay rates in one week: 30 h at $15 + 15 h at $20.
TWO_RATES_EXAMPLE = {'rows': [(15.0, 30.0), (20.0, 15.0), (0.0, 0.0)],
                     'weeks': 52.0, 'filing': 'single'}


def two_rates_result(a):
    """Weighted-average overtime (29 CFR 778.115) for the second form on
    /overtime-calculator; example unless ?mode=multi."""
    is_example = a.get('mode') != 'multi'
    inp = {'rows': list(TWO_RATES_EXAMPLE['rows']), 'weeks': TWO_RATES_EXAMPLE['weeks'],
           'filing': TWO_RATES_EXAMPLE['filing']}
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'rows': [(_num(a, 'r%d' % i, 0.0, hi=10_000.0), _num(a, 'h%d' % i, 0.0, hi=168.0))
                        for i in (1, 2, 3)],
               'weeks': _num(a, 'weeks', 52.0, hi=53.0),
               'filing': f if f in taxcalc.FILING_STATUSES else 'single'}
    wk = taxcalc.weighted_overtime(inp['rows'])
    year_total = round(wk['total'] * inp['weeks'], 2)
    year_q = round(wk['qualified_premium'] * inp['weeks'], 2)
    tax = taxcalc.calculate(year_total, inp['filing'], overtime_premium=year_q)
    return {'inp': inp, 'w': wk, 'year_total': year_total, 'year_q': year_q,
            'r': tax, 'is_example': is_example,
            'src': taxcalc.RULES['flsa_overtime']['two_rates']}


# Fictional saver: age 50, single, $60,000 of W-2 pay, takes $20,000 out of a
# 401(k) while still working (no exception).
WITHDRAWAL_EXAMPLE = {'filing': 'single', 'account': 'plan', 'age': 50.0,
                      'separated': False, 'wages': 60000.0, 'amount': 20000.0}


@app.route('/401k-withdrawal-tax-calculator')
def withdrawal_calculator():
    a = request.args
    is_example = 'amount' not in a
    inp = dict(WITHDRAWAL_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        acct = a.get('account', 'plan')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'account': acct if acct in ('plan', 'ira') else 'plan',
               'age': _num(a, 'age', 50.0, hi=120.0),
               'separated': a.get('separated') == '1',
               'wages': _num(a, 'wages', 0.0),
               'amount': _num(a, 'amount', 0.0)}
    seniors = 1 if inp['age'] >= 65 else 0
    base = taxcalc.calculate(inp['wages'], inp['filing'], seniors=seniors)
    r = taxcalc.calculate(inp['wages'], inp['filing'], seniors=seniors,
                          other_income=inp['amount'])
    ew = taxcalc.early_withdrawal(inp['amount'], inp['age'], inp['account'],
                                  inp['separated'])
    extra = round(r['federal_income_tax'] - base['federal_income_tax'], 2)
    total = round(extra + ew['penalty'], 2)
    steps = {'extra_tax': extra, 'total': total,
             'balance_due': round(total - ew['withholding'], 2),
             'keep': round(inp['amount'] - total, 2),
             'pct': math.floor(total / inp['amount'] * 1000 + 0.5) / 10 if inp['amount'] else 0.0,
             'senior_lost': round(base['senior_deduction'] - r['senior_deduction'], 2)}
    return render_template('withdrawal_calculator.html', r=r, base=base, ew=ew, s=steps,
                           inp=inp, rules=taxcalc.RULES, is_example=is_example)


# Fictional retiree, age 67: $24,000 Social Security, $30,000 pension + IRA.
SENIOR_EXAMPLE = {'filing': 'single', 'seniors': 1, 'ss': 24000.0,
                  'other': 30000.0, 'wages': 0.0}


@app.route('/senior-tax-deduction-calculator')
def senior_calculator():
    a = request.args
    is_example = 'ss' not in a and 'other' not in a and 'wages' not in a
    inp = dict(SENIOR_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        f = f if f in taxcalc.FILING_STATUSES else 'single'
        inp = {'filing': f,
               'seniors': int(_num(a, 'seniors', 1.0, hi=2.0 if f == 'married' else 1.0)),
               'ss': _num(a, 'ss', 0.0), 'other': _num(a, 'other', 0.0),
               'wages': _num(a, 'wages', 0.0)}
    f = inp['filing']
    r = taxcalc.calculate(inp['wages'], f, seniors=inp['seniors'],
                          other_income=inp['other'], ss_benefits=inp['ss'])
    rules = taxcalc.RULES
    sd = rules['senior_deduction']
    ssr = rules['social_security_benefits']
    full = sd['amount_per_person'] * inp['seniors']
    std_total = r['standard_deduction'] + r['additional_standard_deduction']
    taxable_without = max(0.0, r['agi'] - std_total)
    steps = {
        'agi_before_ss': round(r['agi'] - r['taxable_ss'], 2),
        'half_ss': round(r['ss_benefits'] / 2, 2),
        'base': ssr['base_amount'][f],
        'adj': ssr['adjusted_base_amount'][f],
        'max_taxable_ss': round(r['ss_benefits'] * ssr['tier2_rate'], 2),
        'full': full,
        'phaseout_start': sd['phaseout_start'][f],
        'excess': max(0.0, r['agi'] - sd['phaseout_start'][f]),
        'reduction': round(full - r['senior_deduction'], 2),
        'std_total': std_total,
        'taxable_without': taxable_without,
        'tax_without': round(r['federal_income_tax'] + r['new_law_savings'], 2),
    }
    # Phase-out table: every amount computed by the engine from rules_2026.json.
    zero = {k: sd['phaseout_start'][k] + sd['amount_per_person'] / sd['phaseout_rate']
            for k in ('single', 'married')}
    table = []
    for over in (0, 10000, 25000, 50000, 75000, None):
        row = {}
        for k in ('single', 'married'):
            magi = zero[k] if over is None else sd['phaseout_start'][k] + over
            per = taxcalc.senior_deduction_per_person(magi, k)
            row[k] = {'magi': magi, 'per': per}
        row['married']['both'] = row['married']['per'] * 2
        table.append(row)
    fx = sd['faq']['example']
    fr = taxcalc.calculate(fx['wages'], fx['filing'], seniors=fx['seniors'],
                           other_income=fx['other'], ss_benefits=fx['ss'])
    fq = {**fx, 'agi': fr['agi'], 'start': sd['phaseout_start'][fx['filing']],
          'excess': max(0.0, fr['agi'] - sd['phaseout_start'][fx['filing']]),
          'per': taxcalc.senior_deduction_per_person(fr['agi'], fx['filing']),
          'total': fr['senior_deduction'], 'savings': fr['new_law_savings'],
          'taxable_ss': fr['taxable_ss']}
    fq['cut'] = round(fq['excess'] * sd['phaseout_rate'], 2)
    return render_template('senior_calculator.html', r=r, inp=inp, s=steps,
                           rules=rules, is_example=is_example, table=table,
                           zero=zero, fq=fq, senior_std=senior_std_table())


def senior_std_table():
    """R88: total deductions for a 65+ filer who takes the standard deduction, per year:
    standard deduction (63(c)) + additional 65+ amount (63(f)) + $6,000 senior deduction
    (151(d)(5)(C), 2025-2028, not indexed) per person 65+. All parts from the rules files."""
    sd = taxcalc.RULES['senior_deduction']
    rows = [('Single, 65 or older', 'single', 1), ('Head of household, 65 or older', 'hoh', 1),
            ('Married filing jointly, one spouse 65+', 'married', 1),
            ('Married filing jointly, both 65+', 'married', 2)]
    years = []
    for yr, rr in ((2026, taxcalc.RULES), (2027, taxcalc.RULES_2027)):
        if not (sd['years'][0] <= yr <= sd['years'][1]):
            continue
        add = rr['additional_standard_deduction_65']
        if 'per_person' in add:
            per = add['per_person']
        else:
            per = {'single': add['unmarried'], 'hoh': add['unmarried'], 'married': add['married']}
        out = []
        for label, f, n in rows:
            std, extra, senior = rr['standard_deduction'][f], per[f] * n, sd['amount_per_person'] * n
            out.append({'label': label, 'std': std, 'extra': extra, 'senior': senior,
                        'total': std + extra + senior})
        years.append({'year': yr, 'rows': out, 'std_src': rr['standard_deduction']['source'],
                      'std_name': rr['standard_deduction']['source_name'],
                      'add_src': add['source'], 'add_name': add['source_name']})
    return {'years': years, 'sd': sd}


# Fictional retiree, age 67, single: $28,000 Social Security, $40,000 from a
# pension and IRA, $1,000 of municipal bond interest.
SS_TAX_EXAMPLE = {'filing': 'single', 'seniors': 1, 'ss': 28000.0, 'other': 40000.0,
                  'exempt': 1000.0, 'wages': 0.0}


def ss_worksheet(benefits, other, exempt, filing):
    """IRS Pub. 915 (2026) Worksheet 1, lines 1-19 (no Schedule 1 adjustments,
    no exclusions, not married filing separately). Every amount from rules."""
    ssr = taxcalc.RULES['social_security_benefits']
    L = {1: benefits, 2: benefits * ssr['tier1_rate'], 3: other, 4: exempt, 5: 0.0}
    L[6] = L[2] + L[3] + L[4] + L[5]
    L[7] = 0.0
    L[8] = max(0.0, L[6] - L[7])
    L[9] = ssr['base_amount'][filing]
    stop = None
    if L[8] <= L[9]:
        stop = 10
    L[10] = max(0.0, L[8] - L[9])
    L[11] = ssr['adjusted_base_amount'][filing] - ssr['base_amount'][filing]
    L[12] = max(0.0, L[10] - L[11])
    L[13] = min(L[10], L[11])
    L[14] = L[13] * ssr['tier1_rate']
    L[15] = min(L[2], L[14])
    L[16] = L[12] * ssr['tier2_rate']
    L[17] = L[15] + L[16]
    L[18] = L[1] * ssr['tier2_rate']
    L[19] = 0.0 if stop else min(L[17], L[18])
    return {k: round(v, 2) for k, v in L.items()}, stop


def ss_split(benefits, taxable):
    """Display-only benefits bar (design 2026-12-18): benefits split into the
    taxable part (taxcalc taxable_ss, Pub. 915 Worksheet 1) and the tax-free
    rest, for _breakdown_bar.html. No new tax numbers."""
    if benefits <= 0:
        return {'parts': [], 'state_note': None}
    taxable = min(max(0.0, taxable), benefits)
    free = benefits - taxable
    out = []
    for key, label, amt in (('ss-taxable', 'Taxable', taxable), ('ss-free', 'Tax-free', free)):
        share = amt / benefits * 100
        out.append({'key': key, 'label': label, 'amount': amt,
                    'pct': f'{share + 1e-9:.1f}', 'width': f'{share:.2f}'})
    return {'parts': out, 'state_note': None}


@app.route('/social-security-tax-calculator')
def social_security_tax_calculator():
    a = request.args
    is_example = not any(k in a for k in ('ss', 'other', 'exempt', 'wages'))
    inp = dict(SS_TAX_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        f = f if f in taxcalc.FILING_STATUSES else 'single'
        inp = {'filing': f,
               'seniors': int(_num(a, 'seniors', 0.0, hi=2.0 if f == 'married' else 1.0)),
               'ss': _num(a, 'ss', 0.0), 'other': _num(a, 'other', 0.0),
               'exempt': _num(a, 'exempt', 0.0), 'wages': _num(a, 'wages', 0.0)}
    f = inp['filing']
    r = taxcalc.calculate(inp['wages'], f, seniors=inp['seniors'], other_income=inp['other'],
                          ss_benefits=inp['ss'], tax_exempt_interest=inp['exempt'])
    without = taxcalc.calculate(inp['wages'], f, seniors=inp['seniors'], other_income=inp['other'])
    ws, stop = ss_worksheet(inp['ss'], inp['other'] + inp['wages'], inp['exempt'], f)
    tax_from_ss = round(r['federal_income_tax'] - without['federal_income_tax'], 2)
    pct = round(r['taxable_ss'] / inp['ss'] * 100, 1) if inp['ss'] else 0.0
    return render_template('social_security_tax_calculator.html', r=r, w=without, inp=inp,
                           ws=ws, stop=stop, tax_from_ss=tax_from_ss, pct=pct,
                           bd=ss_split(inp['ss'], r['taxable_ss']),
                           rules=taxcalc.RULES, is_example=is_example)


def _gig_estimate(inp):
    """Shared 1099 gig math: pay - platform fees - mileage - other costs = profit,
    then self-employment tax + federal income tax (taxcalc, QBI included)."""
    rules = taxcalc.RULES
    m = rules['standard_mileage_rate']
    # 2026 has two business rates: Jan. 1-June 30 and July 1-Dec. 31.
    rate1, rate2 = m['business_jan_jun'], m['business_jul_dec']
    mileage1 = round(inp['miles_h1'] * rate1, 2)
    mileage2 = round(inp['miles_h2'] * rate2, 2)
    mileage = round(mileage1 + mileage2, 2)
    fees = inp.get('fees', 0.0)
    profit = max(0.0, inp['earnings'] - fees - mileage - inp['expenses'])
    r = taxcalc.calculate(profit, inp['filing'], is_1099=True)
    total = round(r['payroll']['total'] + r['federal_income_tax'], 2)
    payout = inp['earnings'] - fees
    steps = {
        'rate1': rate1,
        'rate2': rate2,
        'mileage1': mileage1,
        'mileage2': mileage2,
        'fees': fees,
        'mileage': mileage,
        'profit': profit,
        'net_earnings': round(profit * rules['self_employment']['net_earnings_factor'], 2),
        'before_qbi': round(r['taxable_income'] + r['qbi_deduction'], 2),
        'total': total,
        # Share of what actually reaches the bank (gross pay minus app fees).
        'set_aside_pct': round(total / payout * 100, 1) if payout > 0 else 0.0,
        'quarterly': round(total / 4, 2),
    }
    return r, steps


def _split_miles(inp):
    """Fill miles (yearly total) from the two half-year fields."""
    inp['miles'] = inp['miles_h1'] + inp['miles_h2']
    return inp


def _gig_inputs(a, example, with_fees=False):
    if 'earnings' not in a:
        return _split_miles(dict(example)), True
    f = a.get('filing', 'single')
    inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
           'earnings': _num(a, 'earnings', 0.0),
           'expenses': _num(a, 'expenses', 0.0),
           'miles_split': False}
    if 'miles_h1' in a or 'miles_h2' in a:
        inp['miles_h1'] = _num(a, 'miles_h1', 0.0, hi=500_000.0)
        inp['miles_h2'] = _num(a, 'miles_h2', 0.0, hi=500_000.0)
    else:
        # One yearly total (older links): half before July 1, half after.
        total = _num(a, 'miles', 0.0, hi=500_000.0)
        inp['miles_h1'] = inp['miles_h2'] = total / 2
        inp['miles_split'] = total > 0
    _split_miles(inp)
    if with_fees:
        inp['fees'] = _num(a, 'fees', 0.0)
    return inp, False


# Fictional DoorDash driver: $30,000 of pay, 15,000 business miles (7,500
# before July 1, 7,500 after),
# $600 for phone and supplies.
DOORDASH_EXAMPLE = {'filing': 'single', 'earnings': 30000.0, 'miles_h1': 7500.0,
                    'miles_h2': 7500.0, 'expenses': 600.0, 'miles_split': False}


@app.route('/doordash-tax-calculator')
def doordash_calculator():
    inp, is_example = _gig_inputs(request.args, DOORDASH_EXAMPLE)
    r, steps = _gig_estimate(inp)
    return render_template('doordash_calculator.html', r=r, inp=inp, s=steps,
                           rules=taxcalc.RULES, is_example=is_example)


# Fictional Uber/Lyft driver: $45,000 gross fares + tips (1099-K), $11,000 of
# service, booking and airport fees kept by the app, 20,000 business miles
# (10,000 before July 1 and 10,000 after),
# $900 for phone, water and car washes.
UBER_EXAMPLE = {'filing': 'single', 'earnings': 45000.0, 'fees': 11000.0,
                'miles_h1': 10000.0, 'miles_h2': 10000.0, 'expenses': 900.0,
                'miles_split': False}


@app.route('/uber-tax-calculator')
def uber_calculator():
    inp, is_example = _gig_inputs(request.args, UBER_EXAMPLE, with_fees=True)
    r, steps = _gig_estimate(inp)
    return render_template('uber_calculator.html', r=r, inp=inp, s=steps,
                           rules=taxcalc.RULES, is_example=is_example)


# Fictional freelancer: $60,000 of 1099-NEC pay, $8,000 of business costs,
# no business driving.
TEN99_EXAMPLE = {'filing': 'single', 'earnings': 60000.0, 'miles_h1': 0.0,
                 'miles_h2': 0.0, 'expenses': 8000.0, 'miles_split': False}


@app.route('/1099-tax-calculator')
def ten99_calculator():
    inp, is_example = _gig_inputs(request.args, TEN99_EXAMPLE)
    r, steps = _gig_estimate(inp)
    # Fixed fictional comparison for the "with deductions" section: the example
    # freelancer with and without business expenses (same engine, same rules).
    ex = _split_miles(dict(TEN99_EXAMPLE))
    ded_with, ded_with_s = _gig_estimate(ex)
    ded_without, ded_without_s = _gig_estimate(dict(ex, expenses=0.0, miles_h1=0.0, miles_h2=0.0))
    ded = {'inp': ex, 'with': ded_with_s, 'without': ded_without_s,
           'with_r': ded_with, 'without_r': ded_without,
           'saved': round(ded_without_s['total'] - ded_with_s['total'], 2)}
    return render_template('1099_calculator.html', r=r, inp=inp, s=steps, ded=ded,
                           rules=taxcalc.RULES, is_example=is_example, state=None, stx=None)


# 1099 pages with state income tax added: only verified states with their own
# income tax numbers (no-tax states would duplicate the main page).
TEN99_STATES = ('california',)


@app.route('/1099-tax-calculator/<slug>')
def ten99_state_calculator(slug):
    state = next((s for s in STATES if s['slug'] == slug), None)
    if slug not in TEN99_STATES or not state or not state_is_verified(state):
        abort(404)
    inp, is_example = _gig_inputs(request.args, TEN99_EXAMPLE)
    r, steps = _gig_estimate(inp)
    stx = taxcalc.state_income_tax(r['agi'], inp['filing'], state)
    st_tax = round(stx['tax'], 2)
    payout = inp['earnings']
    both = round(steps['total'] + st_tax, 2)
    stx = dict(stx, tax=st_tax, total=both,
               set_aside_pct=round(both / payout * 100, 1) if payout > 0 else 0.0)
    ex = _split_miles(dict(TEN99_EXAMPLE))
    ded_with, ded_with_s = _gig_estimate(ex)
    ded_without, ded_without_s = _gig_estimate(dict(ex, expenses=0.0, miles_h1=0.0, miles_h2=0.0))
    ded = {'inp': ex, 'with': ded_with_s, 'without': ded_without_s,
           'with_r': ded_with, 'without_r': ded_without,
           'saved': round(ded_without_s['total'] - ded_with_s['total'], 2)}
    return render_template('1099_calculator.html', r=r, inp=inp, s=steps, ded=ded,
                           rules=taxcalc.RULES, is_example=is_example, state=state, stx=stx)


# Fictional contractor: single, $80,000 Schedule C profit, no W-2 job.
SE_EXAMPLE = {'filing': 'single', 'profit': 80000.0, 'w2': 0.0}


@app.route('/self-employment-tax-calculator')
def se_tax_calculator():
    a = request.args
    is_example = 'profit' not in a
    inp = dict(SE_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'profit': _num(a, 'profit', 0.0), 'w2': _num(a, 'w2', 0.0)}
    c = taxcalc.schedule_se(inp['profit'], inp['w2'], inp['filing'])
    return render_template('se_tax_calculator.html', c=c, inp=inp,
                           rules=taxcalc.RULES, is_example=is_example)


# Fictional worker: head of household, two children, $40,000 of wages.
EITC_EXAMPLE = {'filing': 'hoh', 'children': 2, 'earned': 40000.0, 'other': 0.0,
                'investment': 0.0}


@app.route('/earned-income-credit-calculator')
def eitc_calculator():
    a = request.args
    is_example = 'earned' not in a
    inp = dict(EITC_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'children': int(_num(a, 'children', 0.0, hi=3.0)),
               'earned': _num(a, 'earned', 0.0), 'other': _num(a, 'other', 0.0),
               'investment': _num(a, 'investment', 0.0)}
    c = taxcalc.eitc(inp['earned'], inp['filing'], inp['children'], inp['other'], inp['investment'])
    e = taxcalc.RULES['eitc']
    return render_template('eitc_calculator.html', c=c, inp=inp, is_example=is_example,
                           rules=taxcalc.RULES, e=e, q={x['key']: x for x in e['quotes']})


# Fictional freelancer: $60,000 Schedule C profit, a 200 sq ft office in a
# 1,500 sq ft apartment, $27,000 a year of rent, utilities and renters insurance.
HOME_OFFICE_EXAMPLE = {'filing': 'single', 'profit': 60000.0, 'office': 200.0,
                       'home': 1500.0, 'expenses': 27000.0}


@app.route('/home-office-deduction-calculator')
def home_office_calculator():
    a = request.args
    is_example = 'profit' not in a
    inp = dict(HOME_OFFICE_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'profit': _num(a, 'profit', 0.0), 'office': _num(a, 'office', 0.0, hi=100_000.0),
               'home': _num(a, 'home', 0.0, hi=1_000_000.0), 'expenses': _num(a, 'expenses', 0.0)}
    h = taxcalc.home_office(inp['profit'], inp['office'], inp['home'], inp['expenses'], inp['filing'])
    return render_template('home_office_calculator.html', h=h, inp=inp, is_example=is_example,
                           rules=taxcalc.RULES, ho=taxcalc.RULES['home_office'],
                           q={x['key']: x for x in taxcalc.RULES['home_office']['quotes']})


# Fictional delivery driver: $50,000 of 1099 profit before car costs,
# 6,000 business miles Jan.-June and 6,000 July-Dec. 2026.
MILEAGE_EXAMPLE = {'filing': 'single', 'profit': 50000.0, 'miles_h1': 6000.0, 'miles_h2': 6000.0}


@app.route('/mileage-deduction-calculator')
def mileage_calculator():
    a = request.args
    is_example = 'miles_h1' not in a and 'miles_h2' not in a
    inp = dict(MILEAGE_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'profit': _num(a, 'profit', 0.0),
               'miles_h1': _num(a, 'miles_h1', 0.0, hi=500_000.0),
               'miles_h2': _num(a, 'miles_h2', 0.0, hi=500_000.0)}
    m = taxcalc.mileage_deduction(inp['miles_h1'], inp['miles_h2'], inp['profit'], inp['filing'])
    return render_template('mileage_calculator.html', m=m, inp=inp, is_example=is_example,
                           rules=taxcalc.RULES, mr=taxcalc.RULES['standard_mileage_rate'])


# Fictional freelancer: $60,000 of 1099 profit in 2026; 2025 return showed
# $8,000 of total tax and $52,000 AGI; no withholding.
EST_EXAMPLE = {'filing': 'single', 'profit': 60000.0, 'tax_override': 0.0,
               'withholding': 0.0, 'prior_tax': 8000.0, 'prior_agi': 52000.0,
               'no_prior': False}


def _fmt_date(iso):
    d = datetime.strptime(iso, '%Y-%m-%d')
    return d.strftime('%A, %B ') + str(d.day) + d.strftime(', %Y')


@app.route('/quarterly-estimated-tax-calculator')
def estimated_tax_calculator():
    a = request.args
    is_example = 'profit' not in a and 'tax_override' not in a
    inp = dict(EST_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'profit': _num(a, 'profit', 0.0),
               'tax_override': _num(a, 'tax_override', 0.0),
               'withholding': _num(a, 'withholding', 0.0),
               'prior_tax': _num(a, 'prior_tax', 0.0),
               'prior_agi': _num(a, 'prior_agi', 0.0),
               'no_prior': a.get('no_prior') == '1'}
    r = taxcalc.calculate(inp['profit'], inp['filing'], is_1099=True)
    engine_tax = round(r['payroll']['total'] + r['federal_income_tax'], 2)
    use_override = inp['tax_override'] > 0
    current_tax = inp['tax_override'] if use_override else engine_tax
    plan = taxcalc.estimated_tax_plan(
        current_tax, None if inp['no_prior'] else inp['prior_tax'],
        inp['prior_agi'], inp['withholding'])
    e = taxcalc.RULES['estimated_tax']
    # 2027: paying 100% (110% if 2026 AGI > $150,000) of the 2026 tax in four
    # equal parts meets the prior-year test whatever 2027 income turns out to be.
    agi_known = not use_override
    rate_2027 = (e['prior_year_rate_high_agi'] if agi_known and r['agi'] > e['high_agi_threshold']
                 else e['prior_year_rate'])
    next_year = {
        'agi_known': agi_known,
        'rate': rate_2027,
        'annual': round(current_tax * rate_2027, 2),
        'installment': round(current_tax * rate_2027 * e['installment_share'], 2),
        'annual_110': round(current_tax * e['prior_year_rate_high_agi'], 2),
        'installment_110': round(current_tax * e['prior_year_rate_high_agi'] * e['installment_share'], 2),
    }
    dates = {
        '2026': [_fmt_date(d) for d in e['due_dates_2026']],
        '2027': [_fmt_date(d) for d in e['due_dates_2027']],
        'skip': _fmt_date(e['skip_january_if_filed_by']),
    }
    return render_template('estimated_tax_calculator.html', r=r, inp=inp, p=plan,
                           engine_tax=engine_tax, use_override=use_override,
                           ny=next_year, dates=dates, rules=taxcalc.RULES,
                           is_example=is_example)


# Fictional one-owner business: $100,000 profit, owner salary $50,000,
# $1,500 a year assumed for payroll service and the extra S corp return.
SCORP_EXAMPLE = {'filing': 'single', 'profit': 100000.0, 'salary': 50000.0,
                 'costs': 1500.0}


@app.route('/s-corp-tax-calculator')
def s_corp_calculator():
    a = request.args
    is_example = 'profit' not in a
    inp = dict(SCORP_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'profit': _num(a, 'profit', 0.0),
               'salary': _num(a, 'salary', 0.0),
               'costs': _num(a, 'costs', 0.0)}
    c = taxcalc.s_corp_compare(inp['profit'], inp['salary'], inp['filing'], inp['costs'])
    return render_template('s_corp_calculator.html', c=c, sp=c['sole_prop'], inp=inp,
                           rules=taxcalc.RULES, is_example=is_example)


# Fictional seller: single, $60,000 salary, sells shares held 3 years for a
# $30,000 long-term gain.
CG_EXAMPLE = {'filing': 'single', 'income': 60000.0, 'long_term': 30000.0,
              'short_term': 0.0}


@app.route('/capital-gains-tax-calculator')
def capital_gains_calculator():
    a = request.args
    is_example = 'long_term' not in a and 'short_term' not in a
    inp = dict(CG_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'income': _num(a, 'income', 0.0),
               'long_term': _num(a, 'long_term', 0.0),
               'short_term': _num(a, 'short_term', 0.0)}
    c = taxcalc.capital_gains_tax(inp['income'], inp['long_term'], inp['short_term'],
                                  inp['filing'])
    return render_template('capital_gains_calculator.html', c=c, inp=inp,
                           rules=taxcalc.RULES, is_example=is_example)


# Fictional freelancer: one client paid $1,800 for design work in 2026.
THRESHOLD_1099_EXAMPLE = {'kind': 'services', 'amount': 1800.0, 'transactions': 0}
KIND_NAMES_1099 = {
    'services': 'Pay for work or services from a business (contractor, freelance)',
    'rent_other': 'Rent, prizes or other income from a business',
    'royalties': 'Royalties',
    'app': 'Sales or payments through a payment app or online marketplace',
    'card': 'Credit or debit card payments to your business (card processor)',
}


EMBEDS = {
    'no-tax-on-overtime-calculator': {'name': 'No Tax on Overtime Calculator', 'full': '/no-tax-on-overtime-calculator'},
    'no-tax-on-tips-calculator': {'name': 'No Tax on Tips Calculator', 'full': '/no-tax-on-tips-calculator'},
}


def _embed_headers(resp):
    # Embeds are framed on other sites: keep them out of search results and
    # set no cookies (no session is used on these routes).
    resp.headers['X-Robots-Tag'] = 'noindex'
    resp.headers['Cache-Control'] = 'public, max-age=3600'
    return resp


@app.route('/embed/')
def embed_help():
    return _embed_headers(app.make_response(render_template('embed_help.html', embeds=EMBEDS)))


@app.route('/embed/<calc>')
def embed_calc(calc):
    e = EMBEDS.get(calc)
    if not e:
        abort(404)
    a = request.args
    f = a.get('filing', 'single')
    f = f if f in taxcalc.FILING_STATUSES else 'single'
    if calc == 'no-tax-on-overtime-calculator':
        is_example = 'wages' not in a
        inp = dict(OT_EXAMPLE) if is_example else {
            'filing': f, 'wages': _num(a, 'wages', 0.0),
            'rate': _num(a, 'rate', 0.0, hi=10_000.0), 'hours': _num(a, 'hours', 0.0, hi=100.0),
            'weeks': _num(a, 'weeks', 0.0, hi=53.0), 'qualified': 0.0}
        premium = round(taxcalc.qualified_overtime_premium(inp['rate'], inp['hours']) * inp['weeks'], 2)
        r = taxcalc.calculate(inp['wages'], inp['filing'], overtime_premium=premium)
        out = {'amount_label': 'Overtime premium (the "half" in time-and-a-half)', 'amount': premium,
               'deduction': r['overtime_deduction'], 'saved': r['new_law_savings']}
    else:
        is_example = 'wages' not in a
        inp = dict(TIPS_EXAMPLE) if is_example else {
            'filing': f, 'wages': _num(a, 'wages', 0.0), 'tips': _num(a, 'tips', 0.0)}
        r = taxcalc.calculate(inp['wages'], inp['filing'], tips=inp['tips'])
        out = {'amount_label': 'Tips', 'amount': inp['tips'],
               'deduction': r['tips_deduction'], 'saved': r['new_law_savings']}
    return _embed_headers(app.make_response(render_template(
        'embed_calc.html', calc=calc, e=e, inp=inp, out=out, is_example=is_example)))


@app.route(TRACKER_URL)
def states_tax_overtime_tips():
    rows = tracker_rows()
    counts = {}
    for kind in ('tips', 'overtime'):
        c = {'yes': 0, 'partial': 0, 'no': 0, 'no income tax': 0, 'unverified': 0}
        for r in rows:
            c[r[kind]['answer'] if r[kind] else 'unverified'] += 1
        counts[kind] = c
    return render_template('states_overtime_tips.html', rows=rows, counts=counts,
                           verified=CONFORMITY['verified'], state_pages=OT_TIPS_STATE_PAGES,
                           flow_quote=CONFORMITY['flow_through']['quote'],
                           flow_source=CONFORMITY['flow_through']['source'],
                           rules=taxcalc.RULES)


@app.route(TRACKER_URL + '.csv')
def states_tax_overtime_tips_csv():
    import csv, io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=TRACKER_FIELDS)
    w.writeheader()
    w.writerows(tracker_flat(tracker_rows()))
    return app.response_class(buf.getvalue(), mimetype='text/csv',
                              headers={'Content-Disposition': 'inline; filename=states-that-tax-overtime-and-tips.csv'})


@app.route(TRACKER_URL + '.json')
def states_tax_overtime_tips_json():
    return jsonify({'title': 'State income tax treatment of the federal tips and overtime deductions, tax year 2026',
                    'source_page': SITE_URL + TRACKER_URL,
                    'checked': CONFORMITY['verified'], 'states': tracker_flat(tracker_rows())})


@app.route('/1099-threshold-2026')
def threshold_1099():
    a = request.args
    is_example = 'amount' not in a
    inp = dict(THRESHOLD_1099_EXAMPLE)
    if not is_example:
        k = a.get('kind', 'services')
        inp = {'kind': k if k in taxcalc.FORM_1099_KINDS else 'services',
               'amount': _num(a, 'amount', 0.0),
               'transactions': int(_num(a, 'transactions', 0.0, hi=10_000_000.0))}
    c = taxcalc.form_1099_check(inp['kind'], inp['amount'], inp['transactions'])
    t = taxcalc.RULES['form_1099_thresholds']
    return render_template('threshold_1099.html', c=c, inp=inp, is_example=is_example,
                           t=t, kinds=KIND_NAMES_1099, rules=taxcalc.RULES)


# R106b. Fictional consultant: 150 days in the U.S. in 2026, 120 in 2025, 90 in 2024,
# no exempt days. 150 + 40 + 15 = 205 weighted days.
SPT_EXAMPLE = {'d2026': 150, 'd2025': 120, 'd2024': 90, 'x2026': 0, 'x2025': 0, 'x2024': 0}


@app.route('/substantial-presence-test-calculator')
def substantial_presence_test():
    a = request.args
    is_example = 'd2026' not in a
    inp = dict(SPT_EXAMPLE)
    if not is_example:
        inp = {k: int(_num(a, k, 0.0, hi=float(taxcalc.SPT_DAYS_IN_YEAR[int(k[1:])])))
               for k in SPT_EXAMPLE}
    r = taxcalc.substantial_presence(inp['d2026'], inp['d2025'], inp['d2024'],
                                     inp['x2026'], inp['x2025'], inp['x2024'])
    irs = taxcalc.substantial_presence(120, 120, 120)
    return render_template('substantial_presence.html', r=r, inp=inp, is_example=is_example,
                           irs=irs, R=taxcalc.RULES['substantial_presence'])


# R54b. Fictional married couple: $120,000 of W-2 pay, one child in her
# second year of college with $4,000 of tuition and required fees, no
# lifetime learning expenses. Below $160,000, so the full $2,500 AOTC.
EDU_EXAMPLE = {'filing': 'married', 'wages': 120000.0, 'students': 1, 'exp': 4000.0,
               'llc': 0.0, 'nr': False}
EDU_FILINGS = {'single': 'Single', 'married': 'Married filing jointly', 'hoh': 'Head of household',
               'mfs': 'Married filing separately'}


@app.route('/education-tax-credit-calculator')
def education_credit_calculator():
    a = request.args
    is_example = 'wages' not in a
    inp = dict(EDU_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in EDU_FILINGS else 'single',
               'wages': _num(a, 'wages', 0.0),
               'students': int(_num(a, 'students', 0.0, hi=6.0)),
               'exp': _num(a, 'exp', 0.0, hi=1_000_000.0),
               'llc': _num(a, 'llc', 0.0, hi=1_000_000.0),
               'nr': a.get('nr') == '1'}
    # MAGI = AGI here (W-2 pay only; foreign income add-backs not modeled).
    # Married filing separately gets no credit (25A(g)(6)); tax is not shown.
    mfs = inp['filing'] == 'mfs'
    r = None if mfs else taxcalc.calculate(inp['wages'], inp['filing'])
    magi = inp['wages'] if mfs else r['agi']
    tax = 0.0 if mfs else r['federal_income_tax']
    e = taxcalc.education_credit(inp['filing'], magi, [inp['exp']] * inp['students'], inp['llc'],
                                 tax_before_credits=tax, refundable_ok=not inp['nr'])
    # Phase-out example: the same family at $170,000 of MAGI keeps half.
    po = taxcalc.education_credit('married', 170000, [4000], 0, tax_before_credits=1e9)
    cmp_rows = [taxcalc.education_credit_compare(x) for x in (2000, 4000, 10000)]
    return render_template('education_credit_calculator.html', e=e, r=r, inp=inp,
                           is_example=is_example, filings=EDU_FILINGS, po=po, cmp_rows=cmp_rows,
                           R=taxcalc.RULES['education_credits'])


# Fictional bettor: single, $60,000 pay, $10,000 won and $10,000 lost on
# sports bets in 2026, $20,000 of other itemized deductions.
GAMBLING_EXAMPLE = {'filing': 'single', 'wages': 60000.0, 'winnings': 10000.0,
                    'losses': 10000.0, 'other_itemized': 20000.0, 'withheld': 0.0}


# Fictional lottery winner (N4): single, $60,000 pay, a $600,000 prize taken
# as one lump sum in 2026 or as 30 yearly payments of $20,000. Same total on
# purpose, to keep the math plain (a real lump sum is usually smaller than the
# annuity total). Federal tax by the existing gambling engine; no state tax.
LOTTERY_EXAMPLE = {'filing': 'single', 'wages': 60000.0, 'prize': 600000.0, 'years': 30}


def lottery_example():
    """Lump sum vs annuity, federal only, via taxcalc.gambling_tax (no losses,
    standard deduction). Each annuity year uses the 2026 brackets."""
    e = LOTTERY_EXAMPLE
    rate = taxcalc.RULES['gambling']['w2g_withholding_rate']
    brackets = taxcalc.RULES['federal_brackets'][e['filing']]
    payment = e['prize'] / e['years']
    lump = taxcalc.gambling_tax(e['wages'], e['prize'], 0.0, e['filing'])
    ann = taxcalc.gambling_tax(e['wages'], payment, 0.0, e['filing'])
    lump_wh = round(e['prize'] * rate, 2)
    ann_wh = round(payment * rate, 2)
    return {**e, 'payment': payment, 'lump': lump, 'ann': ann,
            'lump_withheld': lump_wh, 'ann_withheld': ann_wh,
            'lump_short': round(lump['extra_tax'] - lump_wh, 2),
            'ann_short': round(ann['extra_tax'] - ann_wh, 2),
            'lump_rate': taxcalc.marginal_rate(lump['taxable_with'], e['filing']),
            'ann_rate': taxcalc.marginal_rate(ann['taxable_with'], e['filing']),
            'ann_total': round(ann['extra_tax'] * e['years'], 2),
            'top_rate': brackets[-1][1], 'top_start': brackets[-2][0],
            'wh_rate': rate}


# Fictional worker for the 2027 brackets page: single, $75,000 of wages.
# 2026 brackets page example: single, $75,000 of wages (fictional).
BRACKETS_2026_EXAMPLE = {'filing': 'single', 'income': 75000.0}


def brackets_2026_result(income, filing):
    """Which 2026 bracket: income - standard deduction = taxable income,
    tax by bracket (Rev. Proc. 2025-32), top rate, effective rate. Ordinary
    income only; no other deductions or credits."""
    r = taxcalc.RULES
    std = float(r['standard_deduction'][filing])
    taxable = max(0.0, income - std)
    parts, lower = [], 0.0
    for upper, rate in r['federal_brackets'][filing]:
        top = taxable if upper is None else min(taxable, upper)
        if top > lower:
            parts.append({'rate': rate, 'lo': lower, 'hi': top, 'amount': top - lower,
                          'tax': (top - lower) * rate})
        if upper is None or taxable <= upper:
            break
        lower = upper
    tax = taxcalc.bracket_tax(taxable, r['federal_brackets'][filing])
    return {'income': income, 'filing': filing, 'std': std, 'taxable': taxable,
            'tax': tax, 'parts': parts,
            'marginal': taxcalc.marginal_rate(taxable, filing),
            'effective_taxable': tax / taxable if taxable else 0.0,
            'effective_income': tax / income if income else 0.0}


def bracket_ladder(taxable, brackets):
    """Display-only bracket ladder (design 2026-12-15 b): taxable income split
    into the bracket slices it fills, for _breakdown_bar.html. Each slice's
    amount and tax come from the same brackets as taxcalc.bracket_tax; widths
    are shares of taxable income. No new tax numbers."""
    out, lower = [], 0.0
    for upper, rate in brackets:
        top = taxable if upper is None else min(taxable, upper)
        if top > lower:
            amt = top - lower
            share = amt / taxable * 100 if taxable else 0.0
            t = amt * rate
            t_txt = f'{t:,.0f}' if abs(t - round(t)) < 0.005 else f'{t:,.2f}'
            out.append({'key': f"r{'%g' % (rate * 100)}",
                        'label': f"{'%g' % (rate * 100)}% bracket · ${t_txt} tax",
                        'amount': amt, 'tax': amt * rate,
                        'pct': f'{share + 1e-9:.1f}', 'width': f'{share:.2f}'})
        if upper is None or taxable <= upper:
            break
        lower = upper
    return {'parts': out, 'state_note': None}


app.jinja_env.globals['bracket_ladder'] = bracket_ladder


@app.route('/2026-tax-brackets')
def brackets_2026():
    a = request.args
    is_example = 'income' not in a
    inp = dict(BRACKETS_2026_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'income': _num(a, 'income', 0.0)}
    c = brackets_2026_result(inp['income'], inp['filing'])
    r26 = taxcalc.RULES
    rows = {}
    for f in taxcalc.FILING_STATUSES:
        out, lo = [], 0
        for u, rate in r26['federal_brackets'][f]:
            out.append({'rate': rate, 'lo': lo, 'hi': u,
                        'base': taxcalc.bracket_tax(lo, r26['federal_brackets'][f])})
            lo = u
        rows[f] = out
    mfj65 = None
    for y in senior_std_table()['years']:
        if y['year'] == r26['tax_year']:
            mj = [x for x in y['rows'] if x['label'].startswith('Married filing jointly')]
            mfj65 = {'one': next(x for x in mj if 'one spouse' in x['label']),
                     'both': next(x for x in mj if 'both' in x['label'])}
    return render_template('brackets_2026.html', c=c, inp=inp, is_example=is_example,
                           rows=rows, r26=r26, fs=r26['filing_status_keys'], mfj65=mfj65)


BRACKETS_2027_EXAMPLE = {'filing': 'single', 'income': 75000.0}


@app.route('/2027-tax-brackets')
def brackets_2027():
    a = request.args
    is_example = 'income' not in a
    inp = dict(BRACKETS_2027_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'income': _num(a, 'income', 0.0)}
    c = taxcalc.brackets_2027_compare(inp['income'], inp['filing'])
    r26, r27 = taxcalc.RULES, taxcalc.RULES_2027
    rows = {}
    for f in taxcalc.FILING_STATUSES:
        b26, b27 = r26['federal_brackets'][f], r27['federal_brackets'][f]
        out, lo26, lo27 = [], 0, 0
        for (u26, rate), (u27, _) in zip(b26, b27):
            out.append({'rate': rate, 'lo26': lo26, 'hi26': u26, 'lo27': lo27, 'hi27': u27})
            lo26, lo27 = u26, u27
        rows[f] = out
    return render_template('brackets_2027.html', c=c, inp=inp, is_example=is_example,
                           rows=rows, r26=r26, r27=r27, fs=r26["filing_status_keys"])


@app.route('/gambling-winnings-tax-calculator')
def gambling_calculator():
    a = request.args
    is_example = 'winnings' not in a
    inp = dict(GAMBLING_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'wages': _num(a, 'wages', 0.0), 'winnings': _num(a, 'winnings', 0.0),
               'losses': _num(a, 'losses', 0.0),
               'other_itemized': _num(a, 'other_itemized', 0.0),
               'withheld': _num(a, 'withheld', 0.0)}
    g = taxcalc.gambling_tax(inp['wages'], inp['winnings'], inp['losses'], inp['filing'],
                             inp['other_itemized'], inp['withheld'])
    # Same bettor, standard deduction: shows the itemizing trap.
    g_std = taxcalc.gambling_tax(inp['wages'], inp['winnings'], inp['losses'], inp['filing'],
                                 0.0, inp['withheld'])
    return render_template('gambling_calculator.html', g=g, g_std=g_std, inp=inp,
                           is_example=is_example, rules=taxcalc.RULES,
                           gr=taxcalc.RULES['gambling'], lot=lottery_example())


# Fictional worker: offered $70,000 as an employee or $70,000 as a contractor.
W2_1099_EXAMPLE = {'filing': 'single', 'w2_pay': 70000.0, 'contract_pay': 70000.0,
                   'expenses': 0.0}


@app.route('/w2-vs-1099-calculator')
def w2_vs_1099_calculator():
    a = request.args
    is_example = 'w2_pay' not in a
    inp = dict(W2_1099_EXAMPLE)
    if not is_example:
        f = a.get('filing', 'single')
        inp = {'filing': f if f in taxcalc.FILING_STATUSES else 'single',
               'w2_pay': _num(a, 'w2_pay', 0.0),
               'contract_pay': _num(a, 'contract_pay', 0.0),
               'expenses': _num(a, 'expenses', 0.0)}
    x = taxcalc.w2_vs_1099(inp['w2_pay'], inp['contract_pay'], inp['filing'], inp['expenses'])
    return render_template('w2_vs_1099_calculator.html', x=x, inp=inp,
                           is_example=is_example, rules=taxcalc.RULES)


@app.route('/blog')
def blog_index():
    return render_template('blog_index.html', blogs=blogs)


@app.route('/about')
def about():
    verified = sum(1 for s in STATES if state_is_verified(s))
    return render_template('about.html', verified=verified, total=len(STATES),
                           rules=taxcalc.RULES)


@app.route('/privacy')
def privacy():
    return render_template('privacy.html', ads_on=bool(site_config('adsense_client')),
                           email_on=bool(site_config('buttondown_username')),
                           updated='2026-12-28', paid_on=paid_links_live())


@app.route('/all-calculators')
def all_calculators():
    # Sort states alphabetically for the directory page
    sorted_states = sorted(STATES, key=lambda x: x['name'])
    return render_template('all_calculators.html', states=sorted_states, groups=grouped_calculators())

BLOG_FS = {'single': 'single', 'married': 'married filing jointly', 'hoh': 'head of household'}


def blog_helpers():
    """Numbers for blog posts marked live=True (blog audit 2026-12-10 c). Every
    number comes from the engine or rules_2026.json at request time, so posts
    can't drift from the calculators. Unverified states raise: no unsourced
    state numbers in posts."""
    by_slug = {s['slug']: s for s in STATES}
    money = lambda n: f"${n:,.0f}"

    def st(slug):
        s = by_slug[slug]
        if not state_is_verified(s):
            raise ValueError(f'{slug} is not verified; no blog numbers for it')
        return s

    def calc(slug, income, filing, is_1099=False, **kw):
        return taxcalc.calculate(income, filing, is_1099=is_1099, state=st(slug), **kw)

    def verified(income_tax=None):
        return [s['slug'] for s in STATES if state_is_verified(s)
                and (income_tax is None or s['has_income_tax'] == income_tax)]

    def state_table(slugs, income, filing='married', is_1099=False, sort=None, limit=None):
        rows = [(slug, calc(slug, income, filing, is_1099)) for slug in slugs]
        if sort == 'take_home':
            rows.sort(key=lambda x: (-x[1]['take_home'], by_slug[x[0]]['name']))
        elif sort == 'state_tax':
            rows.sort(key=lambda x: (-x[1]['state_tax'], by_slug[x[0]]['name']))
        rows = rows[:limit] if limit else rows
        lines = ['| State | State income tax | Total tax | Take-home |', '|---|---|---|---|']
        for slug, r in rows:
            lines.append(f"| [{by_slug[slug]['name']}](/tax-calculator/{slug}) | {money(r['state_tax'])} "
                         f"| {money(r['total_tax'])} | {money(r['take_home'])} |")
        return '\n'.join(lines)

    def pair_table(a, b, incomes, filing='married', is_1099=False):
        na, nb = by_slug[a]['name'], by_slug[b]['name']
        lines = [f'| Income | {na} state tax | {nb} state tax | {na} take-home | {nb} take-home | Difference |',
                 '|---|---|---|---|---|---|']
        for inc in incomes:
            ra, rb = calc(a, inc, filing, is_1099), calc(b, inc, filing, is_1099)
            lines.append(f"| {money(inc)} | {money(ra['state_tax'])} | {money(rb['state_tax'])} "
                         f"| {money(ra['take_home'])} | {money(rb['take_home'])} "
                         f"| {money(abs(ra['take_home'] - rb['take_home']))} |")
        return '\n'.join(lines)

    def rule(slug):
        s = st(slug)
        if not s['has_income_tax']:
            return f"{s['name']} has no state income tax on wages in 2026 ([source]({s['source']}))."
        return f"{s['description']} ([source]({s['source']}))"

    return dict(state_table=state_table, pair_table=pair_table, rule=rule, calc=calc, verified=verified,
                usd=money, R=taxcalc.RULES, FS=BLOG_FS,
                name=lambda slug: by_slug[slug]['name'])


@app.route('/blog/<slug>')
def blog_post(slug):
    post = next((p for p in blogs if p['slug'] == slug), None)
    if not post:
        abort(404)
    
    content = post['content']
    if post.get('live'):
        content = app.jinja_env.from_string(content).render(**blog_helpers())
    html_content = markdown.markdown(content, extensions=['tables', 'fenced_code'])
    
    try:
        nice_date = datetime.strptime(post['date'], '%Y-%m-%d').strftime('%B %d, %Y')
    except:
        nice_date = post['date']
    
    return render_template('blog_post.html', 
                           post=post, 
                           content=html_content,
                           nice_date=nice_date,
                           blogs=blogs)

COMPARE_EXAMPLE = {'income': 150000.0, 'filing': 'single'}


def compare_rows(selected):
    """Server-rendered default comparison (same inputs the page's form starts
    with). State tax only for verified states, as /calculate does."""
    rows = []
    for s in selected:
        verified = state_is_verified(s)
        r = taxcalc.calculate(COMPARE_EXAMPLE['income'], COMPARE_EXAMPLE['filing'],
                              state=s if verified else None)
        rows.append({'state': s, 'r': r, 'verified': verified,
                     'bd': breakdown(r, s['name'], verified)})
    return rows


@app.route('/compare')
def compare():
    # /compare?states=texas,california,new-york
    slugs = request.args.get('states', '').split(',')
    selected_states = [s for s in STATES if s['slug'] in slugs]
    return render_template('compare.html', selected_states=selected_states,
                           rows=compare_rows(selected_states), ex_inp=COMPARE_EXAMPLE)

@app.route('/compare/<state1>-vs-<state2>')
def compare_specific(state1, state2):
    selected_states = [s for s in STATES if s['slug'] in [state1, state2]]
    by_slug = {s['slug']: s for s in selected_states}
    pair = [by_slug[x]['name'] for x in (state1, state2) if x in by_slug]
    return render_template('compare.html', selected_states=selected_states,
                           rows=compare_rows(selected_states), ex_inp=COMPARE_EXAMPLE,
                           pair=pair if len(pair) == 2 else None)

# Paycheck pages: only states whose (no) wage tax is verified with a source and
# whose employee payroll deductions are fully modeled. Fictional examples.
PAYCHECK_EXAMPLES = {
    'texas': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
              'salary': 60000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
              'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    'florida': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'hourly',
                'salary': 0.0, 'rate': 22.0, 'hours': 40.0, 'overtime': 4.0,
                'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    'nevada': {'frequency': 'weekly', 'filing': 'single', 'pay_type': 'hourly',
               'salary': 0.0, 'rate': 18.0, 'hours': 40.0, 'overtime': 6.0,
               'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    'tennessee': {'frequency': 'semimonthly', 'filing': 'married', 'pay_type': 'salary',
                  'salary': 48000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                  'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    'new-hampshire': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                      'salary': 75000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                      'k401': 150.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    'wyoming': {'frequency': 'monthly', 'filing': 'hoh', 'pay_type': 'salary',
                'salary': 66000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    'washington': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                   'salary': 78000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                   'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    'alaska': {'frequency': 'biweekly', 'filing': 'married', 'pay_type': 'hourly',
               'salary': 0.0, 'rate': 25.0, 'hours': 40.0, 'overtime': 0.0,
               'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0},
    # Income-tax states (state withholding from rules_2026.json state_withholding).
    # allowances = CA DE 4 regular allowances / IL-W-4 Line 1;
    # extra_allowances = CA DE 4 estimated-deduction allowances / IL-W-4 Line 2.
    'california': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                   'salary': 65000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                   'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                   'allowances': 1, 'extra_allowances': 0},
    'illinois': {'frequency': 'weekly', 'filing': 'single', 'pay_type': 'hourly',
                 'salary': 0.0, 'rate': 22.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 1, 'extra_allowances': 0},
    # NC-4 allowances (NC has no second allowance line).
    'north-carolina': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                       'salary': 52000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                       'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                       'allowances': 1, 'extra_allowances': 0},
    # allowances = dependents claimed on Form G-4; both_working = married
    # couple who both have income (GA Table E column 3).
    'georgia': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                'salary': 48000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                'k401': 100.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # allowances = VA-4 personal and dependent exemptions (E1);
    # extra_allowances = age 65 and over / blind exemptions (E2).
    'virginia': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                 'salary': 55000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 50.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Missouri: no MO W-4 allowances; both_working = married, spouse works.
    'missouri': {'frequency': 'weekly', 'filing': 'married', 'pay_type': 'hourly',
                 'salary': 0.0, 'rate': 24.0, 'hours': 40.0, 'overtime': 4.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # Wisconsin: allowances = Form WT-4 exemptions (no second line).
    'wisconsin': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                  'salary': 58000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                  'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                  'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Pennsylvania: flat 3.07%, no allowances; 401(k) deferrals stay taxed.
    'pennsylvania': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                     'salary': 55000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                     'k401': 100.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                     'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # Michigan: allowances = MI-W4 personal and dependency exemptions.
    'michigan': {'frequency': 'weekly', 'filing': 'married', 'pay_type': 'hourly',
                 'salary': 0.0, 'rate': 25.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 3, 'extra_allowances': 0, 'both_working': False},
    # New Jersey: allowances = NJ-W4 allowances; single = Rate A, else Rate B.
    'new-jersey': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                   'salary': 60000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                   'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                   'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # New York: allowances = IT-2104 line 1 (NYS); NYC/Yonkers not modeled.
    'new-york': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                 'salary': 65000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Indiana: allowances = WH-4 line 5 personal exemptions; extra_allowances =
    # lines 6-7 dependent exemptions; county = county of residence on Jan. 1.
    'indiana': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                'salary': 52000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                'allowances': 1, 'extra_allowances': 0, 'both_working': False,
                'county': 'marion'},
    # Alabama: allowances = dependents on Form A-4; federal withholding is subtracted.
    'alabama': {'frequency': 'weekly', 'filing': 'married', 'pay_type': 'salary',
                'salary': 44200.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                'allowances': 2, 'extra_allowances': 0, 'both_working': False},
    # Iowa: allowance_amount = IA W-4 total allowance amount ($); both_working =
    # married with a spouse who has earned income.
    'iowa': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
             'salary': 54600.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
             'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
             'allowances': 0, 'extra_allowances': 0, 'both_working': False,
             'allowance_amount': 40.0},
    # Arizona: elected_rate = Form A-4 percentage (2.0% = no A-4 filed).
    'arizona': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                'salary': 55000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                'allowances': 0, 'extra_allowances': 0, 'both_working': False,
                'elected_rate': 0.02},
    # Maryland: allowances = MW507 line 1 exemptions; county = local rate (rules counties).
    'maryland': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                 'salary': 60000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 1, 'extra_allowances': 0, 'both_working': False,
                 'county': 'montgomery'},
    # Ohio: allowances = IT-4 exemptions ($650 each); filing status unused.
    'ohio': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
             'salary': 52000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
             'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
             'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # South Carolina (2027 only): WH-1603F 2027 example, $1,000 a week with
    # 3 SC W-4 allowances -> $29.81; filing status unused.
    'south-carolina': {'frequency': 'weekly', 'filing': 'single', 'pay_type': 'hourly',
                       'salary': 0.0, 'rate': 25.0, 'hours': 40.0, 'overtime': 0.0,
                       'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                       'allowances': 3, 'extra_allowances': 0, 'both_working': False},
    # Kentucky: no allowances (2026 Withholding Formula); filing status unused.
    'kentucky': {'frequency': 'weekly', 'filing': 'single', 'pay_type': 'hourly',
                 'salary': 0.0, 'rate': 21.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # Oklahoma: allowances = OK-W-4 allowances; head of household uses single.
    'oklahoma': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                 'salary': 48000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Minnesota: allowances = W-4MN allowances; head of household uses single.
    'minnesota': {'frequency': 'biweekly', 'filing': 'married', 'pay_type': 'salary',
                  'salary': 70000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                  'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                  'allowances': 2, 'extra_allowances': 0, 'both_working': False},
    # Connecticut: no allowances; CT-W4 code from filing status (both_working
    # = married with a working spouse, Code A).
    'connecticut': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                    'salary': 65000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                    'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                    'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # Mississippi: allowances = 89-350 dependents; extra = age 65/blind boxes.
    'mississippi': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'hourly',
                    'salary': 0.0, 'rate': 20.0, 'hours': 40.0, 'overtime': 0.0,
                    'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                    'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # Hawaii: allowances = HW-4 allowances; head of household uses single.
    'hawaii': {'frequency': 'semimonthly', 'filing': 'single', 'pay_type': 'salary',
               'salary': 55000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
               'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
               'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Montana: no allowances (2026); MW-4 status picks the table; both_working
    # = married, both spouses working (single table).
    'montana': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                'salary': 52000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # New Mexico: federal W-4 status, no allowances (FYI-104).
    'new-mexico': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                   'salary': 48000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                   'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                   'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # North Dakota: federal W-4 status, no allowances (2026 booklet Section 2).
    'north-dakota': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                     'salary': 75000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                     'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                     'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # Rhode Island: allowances = RI W-4 exemptions; one table for all statuses.
    'rhode-island': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                     'salary': 52000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                     'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                     'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # West Virginia: allowances = IT-104 line 4 exemptions; both_working here
    # means IT-104 line 5 checked (optional one earner/one job table).
    'west-virginia': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                      'salary': 52000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                      'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                      'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Delaware: allowances = Delaware W-4 total allowances ($110 credit each).
    'delaware': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                 'salary': 55000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                 'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                 'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Oregon: allowances = Form OR-W-4 allowances ($263 credit each, 150-206-436).
    'oregon': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
               'salary': 60000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
               'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
               'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Massachusetts: allowances = Form M-4 total exemptions; extra_allowances =
    # blind persons (you and/or spouse), Circular M steps 6-7.
    'massachusetts': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
                      'salary': 65000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
                      'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
                      'allowances': 1, 'extra_allowances': 0, 'both_working': False},
    # Kansas: allowances = K-4 dependents; married = spouse has no income.
    'kansas': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'salary',
               'salary': 50000.0, 'rate': 0.0, 'hours': 40.0, 'overtime': 0.0,
               'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
               'allowances': 0, 'extra_allowances': 0, 'both_working': False},
    # Utah: no state form; the federal W-4 filing status picks the schedule.
    'utah': {'frequency': 'biweekly', 'filing': 'married', 'pay_type': 'hourly',
             'salary': 0.0, 'rate': 26.0, 'hours': 40.0, 'overtime': 0.0,
             'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0, 'step4c': 0.0,
             'allowances': 0, 'extra_allowances': 0, 'both_working': False},
}


def state_payroll_year(slug, year=2026):
    """Year whose state payroll premiums apply: 2027 only when rules_2027.json
    stores this state's 2027 rates, else 2026 (R6)."""
    return 2027 if int(year) == 2027 and slug in taxcalc.RULES_2027.get('state_payroll', {}) else 2026


def state_payroll_items(slug, wa_cares_exempt=False, year=2026):
    """Employee-paid state payroll premiums for a paycheck page (rules_2026.json,
    or rules_2027.json for year=2027 when that state's 2027 rates are stored)."""
    src = taxcalc.RULES_2027 if state_payroll_year(slug, year) == 2027 else taxcalc.RULES
    items = src.get('state_payroll', {}).get(slug, [])
    return [i for i in items if not (wa_cares_exempt and i['key'] == 'wa_cares')]


PAYCHECK_YEARS = (2026, 2027)


def _today():
    """Today's date (a function so tests can freeze it)."""
    return _date.today()


def paycheck_default_year(today=None):
    """R6: paycheck pages default to 2027 from Jan. 1, 2027, once the 2027
    Pub. 15-T tables in rules_2027.json are marked final; else 2026."""
    today = today or _today()
    final = taxcalc.RULES_2027['withholding_pub15t'].get('status') == 'final'
    return 2027 if today >= _date(2027, 1, 1) and final else 2026


def paycheck_year(args):
    """?year=2026|2027 picks a year; anything else gets the default."""
    try:
        y = int(args.get('year', ''))
    except ValueError:
        y = None
    return y if y in PAYCHECK_YEARS else paycheck_default_year()


def paycheck_2027_only(slug):
    """True for a state whose only sourced withholding method is its 2027 one
    (South Carolina: the 2026 tables used the old 3%/6% rates, DECISIONS
    2026-12-10 j; R99). Its page always shows 2027."""
    return (slug not in taxcalc.RULES.get('state_withholding', {})
            and slug in taxcalc.RULES_2027.get('state_withholding', {}))


app.jinja_env.globals['paycheck_2027_only'] = paycheck_2027_only


def paycheck_for(slug, inp, year=2026):
    """One paycheck for a state page or the hub, from page inputs."""
    if paycheck_2027_only(slug):
        year = 2027
    state_wh = None
    if slug in taxcalc.RULES.get('state_withholding', {}) or paycheck_2027_only(slug):
        state_wh = {'slug': slug, 'allowances': inp.get('allowances', 0),
                    'extra_allowances': inp.get('extra_allowances', 0),
                    'both_working': inp.get('both_working', False),
                    'county': inp.get('county'), 'elected_rate': inp.get('elected_rate'),
                    'allowance_amount': inp.get('allowance_amount')}
    return taxcalc.paycheck(inp['frequency'], inp['filing'],
                            salary=inp['salary'] if inp['pay_type'] == 'salary' else None,
                            hourly_rate=inp['rate'], hours=inp['hours'],
                            overtime_hours=inp['overtime'], pretax_401k=inp['k401'],
                            pretax_health=inp['health'], step2=inp['step2'],
                            step3=inp['step3'], step4c=inp['step4c'],
                            state_items=state_payroll_items(slug, inp.get('wacares_exempt', False), year),
                            state_wh=state_wh, year=year)


def withholding_sourced(slug):
    """True when rules_2026.json has this state's employer withholding method
    with a source URL and at least one quote (backlog R14)."""
    rule = (taxcalc.RULES.get('state_withholding', {}).get(slug)
            or taxcalc.RULES_2027.get('state_withholding', {}).get(slug) or {})
    return bool(rule.get('source') and rule.get('quotes'))


def _az_rate(v):
    """Arizona A-4 percentage from the form ('2.0' -> 0.02); None if not allowed."""
    try:
        r = round(float(v) / 100, 4)
    except (TypeError, ValueError):
        return None
    rates = taxcalc.RULES['state_withholding'].get('arizona', {}).get('rates', [])
    return r if r in rates else None


def paycheck_page_ok(state):
    """Paycheck page for verified states with no wage tax, and for income-tax
    states whose 2026 withholding method is sourced (rules_2026.json
    state_withholding with source + quote). Annual state-tax verification is
    not required (R14, DECISIONS 2026-12-11 e): withholding tables are a
    separate employer publication."""
    if not state or state['slug'] not in PAYCHECK_EXAMPLES:
        return False
    if not state['has_income_tax']:
        return state_is_verified(state)
    return withholding_sourced(state['slug'])


@app.route('/paycheck-calculator')
def paycheck_hub():
    pages = [s for s in STATES if paycheck_page_ok(s)]
    year = paycheck_year(request.args)  # R57: same year rule as the state pages
    examples = {s['slug']: paycheck_for(s['slug'], PAYCHECK_EXAMPLES[s['slug']], year) for s in pages}
    nyc_example = paycheck_for('new-york', dict(PAYCHECK_EXAMPLES['new-york'], county='nyc'), year)
    # R56 hourly form: same inputs and engine as the state pages, so the
    # result matches /paycheck-calculator/<state>?<same query>.
    a = request.args
    slugs = [s['slug'] for s in pages]
    h_example = 'state' not in a
    h_slug = a.get('state') if a.get('state') in slugs else HOURLY_EXAMPLE['state']
    h_inp = dict(HOURLY_EXAMPLE['inp']) if h_example else dict(paycheck_inputs(a), pay_type='hourly')
    h_state = next(s for s in pages if s['slug'] == h_slug)
    hourly = paycheck_for(h_slug, h_inp, year)
    from urllib.parse import urlencode
    q = {'pay_type': 'hourly', 'rate': h_inp['rate'], 'hours': h_inp['hours'],
         'overtime': h_inp['overtime'], 'frequency': h_inp['frequency'], 'filing': h_inp['filing']}
    if year != paycheck_default_year():
        q['year'] = year
    h_link = f"/paycheck-calculator/{h_slug}?{urlencode(q)}"
    return render_template('paycheck_hub.html', pages=pages, examples=examples, nyc_example=nyc_example,
                           ex_inp=PAYCHECK_EXAMPLES, rules=taxcalc.RULES, hourly=hourly,
                           h_inp=h_inp, h_state=h_state, h_example=h_example, h_link=h_link,
                           yr=year, default_year=paycheck_default_year(),
                           rules27=taxcalc.RULES_2027,
                           yr_rules=taxcalc.RULES_2027 if year == 2027 else taxcalc.RULES)


# Fictional hourly worker for the hub form: Texas, $20/hour, 40 regular +
# 5 overtime hours a week, paid every two weeks, single.
HOURLY_EXAMPLE = {'state': 'texas',
                  'inp': {'frequency': 'biweekly', 'filing': 'single', 'pay_type': 'hourly',
                          'salary': 0.0, 'rate': 20.0, 'hours': 40.0, 'overtime': 5.0,
                          'k401': 0.0, 'health': 0.0, 'step2': False, 'step3': 0.0,
                          'step4c': 0.0}}


# R36: "Is overtime taxed in Texas?" on /paycheck-calculator/texas.
# Fictional hourly worker: single, $25/hour, 40 regular + 5 overtime hours a
# week, paid every two weeks, all year (52 weeks).
TX_OT_EXAMPLE = {'rate': 25.0, 'hours': 40.0, 'ot_hours': 5.0, 'frequency': 'biweekly',
                 'filing': 'single', 'weeks': 52}


def texas_overtime_example():
    e = TX_OT_EXAMPLE
    with_ot = taxcalc.paycheck(e['frequency'], e['filing'], None, e['rate'], e['hours'], e['ot_hours'])
    no_ot = taxcalc.paycheck(e['frequency'], e['filing'], None, e['rate'], e['hours'], 0.0)
    week = taxcalc.overtime_pay(e['rate'], e['hours'], e['ot_hours'])
    premium = round(week['qualified_premium'] * e['weeks'], 2)
    wages = round(week['total'] * e['weeks'], 2)
    yr = taxcalc.calculate(wages, e['filing'], overtime_premium=premium)
    d = lambda k: round(with_ot[k] - no_ot[k], 2)
    return {'e': e, 'week': week, 'with': with_ot, 'without': no_ot,
            'ot_gross': d('gross'), 'ot_fed': d('federal_withholding'),
            'ot_ss': d('social_security'), 'ot_medicare': d('medicare'), 'ot_net': d('net'),
            'premium': premium, 'wages': wages, 'deduction': yr['overtime_deduction'],
            'savings': yr['new_law_savings']}


def paycheck_inputs(a):
    """Paycheck inputs from a query string (state pages and the hub's hourly form)."""
    f = a.get('filing', 'single')
    fq = a.get('frequency', 'biweekly')
    return {'frequency': fq if fq in taxcalc.PAY_FREQUENCIES else 'biweekly',
           'filing': f if f in taxcalc.FILING_STATUSES else 'single',
           'pay_type': 'hourly' if a.get('pay_type') == 'hourly' else 'salary',
           'salary': _num(a, 'salary', 0.0),
           'rate': _num(a, 'rate', 0.0, hi=10_000.0),
           'hours': _num(a, 'hours', 40.0, hi=40.0),
           'overtime': _num(a, 'overtime', 0.0, hi=128.0),
           'k401': _num(a, 'k401', 0.0, hi=1_000_000.0),
           'health': _num(a, 'health', 0.0, hi=1_000_000.0),
           'step2': a.get('step2') == '1',
           'step3': _num(a, 'step3', 0.0),
           'step4c': _num(a, 'step4c', 0.0, hi=1_000_000.0),
           'wacares_exempt': a.get('wacares_exempt') == '1',
           'allowances': int(_num(a, 'allowances', 0.0, hi=99.0)),
           'extra_allowances': int(_num(a, 'extra_allowances', 0.0, hi=99.0)),
           'both_working': a.get('both_working') == '1',
           'county': a.get('county'),
           'elected_rate': _az_rate(a.get('az_rate')),
           'allowance_amount': _num(a, 'ia_allow', 0.0, hi=100_000.0) if a.get('ia_allow') not in (None, '') else None}


@app.route('/paycheck-calculator/<slug>')
def paycheck_calculator(slug):
    # /paycheck-calculator/new-york-city = the New York page plus New York City
    # withholding (NYS-50-T-NYC), shown for NYC residents.
    city = slug == 'new-york-city'
    if city:
        slug = 'new-york'
    state = next((s for s in STATES if s['slug'] == slug), None)
    if not paycheck_page_ok(state):
        abort(404)
    a = request.args
    is_example = 'pay_type' not in a
    inp = dict(PAYCHECK_EXAMPLES[slug])
    if not is_example:
        inp = paycheck_inputs(a)
    if city:
        inp['county'] = 'nyc'
    year = 2027 if paycheck_2027_only(slug) else paycheck_year(a)
    p = paycheck_for(slug, inp, year)
    others = [s for s in STATES if paycheck_page_ok(s) and s['slug'] != slug]
    if p['state_withholding'] and p['state_withholding'].get('county'):
        inp['county'] = p['state_withholding']['county']
    sw_rules = taxcalc.RULES_2027 if p['state_wh_year'] == 2027 else taxcalc.RULES
    py = state_payroll_year(slug, year)
    return render_template('paycheck_calculator.html', state=state, p=p, inp=inp, city=city,
                           yr=year, yr_rules=taxcalc.RULES_2027 if year == 2027 else taxcalc.RULES,
                           default_year=paycheck_default_year(), payroll_year=py,
                           yr_rules_2027_final=taxcalc.RULES_2027['withholding_pub15t'].get('status') == 'final',
                           state_payroll=(taxcalc.RULES_2027 if py == 2027 else taxcalc.RULES)['state_payroll'].get(slug, []),
                           swr=sw_rules.get('state_withholding', {}).get(slug) or taxcalc.RULES.get('state_withholding', {}).get(slug),
                           is_example=is_example, rules=taxcalc.RULES, others=others,
                           tx_ot=texas_overtime_example() if slug == 'texas' else None)



# R83: honest <lastmod> values. State pages use the date their data was verified;
# calculator pages use the last git commit date of the template the view renders.
# Anything we cannot date is left without <lastmod>.
_LASTMOD_CACHE = {}


def _git_date(path):
    if path in _LASTMOD_CACHE:
        return _LASTMOD_CACHE[path]
    import subprocess
    d = None
    try:
        out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path],
                             cwd=os.path.dirname(os.path.abspath(__file__)),
                             capture_output=True, text=True, timeout=5).stdout.strip()
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', out):
            d = out
    except Exception:
        d = None
    _LASTMOD_CACHE[path] = d
    return d


def _cap_today(d):
    import datetime as _dt
    if not d:
        return None
    today = _dt.date.today().isoformat()
    return min(d, today)


def page_lastmod(url):
    """lastmod for a standalone page: git date of the template its view renders, else None."""
    import inspect
    try:
        endpoint, _ = app.url_map.bind('localhost').match(url)
        src = inspect.getsource(app.view_functions[endpoint])
    except Exception:
        return None
    m = re.search(r"render_template\(\s*['\"]([\w/.-]+\.html)['\"]", src)
    if not m:
        return None
    return _cap_today(_git_date(os.path.join('templates', m.group(1))))


def _lm(d):
    return f'<lastmod>{d}</lastmod>' if d else ''


@app.route('/sitemap.xml')
def sitemap():
    domain = SITE_URL
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    # 1. Add Homepage
    xml += f'  <url><loc>{domain}/</loc><priority>1.0</priority></url>\n'
    
    # 2. Add All-Calculators Directory
    xml += f'  <url><loc>{domain}/all-calculators</loc><priority>0.9</priority></url>\n'
    xml += f'  <url><loc>{domain}/about</loc><priority>0.5</priority></url>\n'
    xml += f'  <url><loc>{domain}/privacy</loc><priority>0.3</priority></url>\n'
    
    # 3. Add Blog Index
    xml += f'  <url><loc>{domain}/blog</loc><priority>0.9</priority></url>\n'

    # Add this inside the sitemap() route in app.py
    xml += f'  <url><loc>{domain}/compare</loc><priority>0.9</priority></url>\n'

    # Standalone calculators (one list: CALCULATORS)
    for c in CALCULATORS:
        xml += f'  <url><loc>{domain}{c["url"]}</loc>{_lm(page_lastmod(c["url"]))}<priority>0.9</priority></url>\n'

    # Paycheck pages beyond TX/FL (TX/FL are in CALCULATORS)
    for slug in PAYCHECK_EXAMPLES:
        if f'/paycheck-calculator/{slug}' not in {c['url'] for c in CALCULATORS}:
            xml += f'  <url><loc>{domain}/paycheck-calculator/{slug}</loc><priority>0.8</priority></url>\n'
        if slug == 'new-york':  # NYC residents: same engine + NYS-50-T-NYC
            xml += f'  <url><loc>{domain}/paycheck-calculator/new-york-city</loc><priority>0.8</priority></url>\n'
    for slug in OT_TIPS_STATE_PAGES:
        xml += f'  <url><loc>{domain}/no-tax-on-overtime-calculator/{slug}</loc><priority>0.7</priority></url>\n'
        xml += f'  <url><loc>{domain}/no-tax-on-tips-calculator/{slug}</loc><priority>0.7</priority></url>\n'
    for slug in TEN99_STATES:
        st = next((s for s in STATES if s['slug'] == slug), None)
        if st and state_is_verified(st):
            xml += f'  <url><loc>{domain}/1099-tax-calculator/{slug}</loc><priority>0.7</priority></url>\n'

    # 4. Add State Calculator Pages
    for s in STATES:
        lm = _cap_today(s.get('verified')) if state_is_verified(s) else None
        xml += f'  <url><loc>{domain}/tax-calculator/{s["slug"]}</loc>{_lm(lm)}<priority>0.8</priority></url>\n'
    
    # 5. Add All Blog Posts
    for post in blogs:
        xml += f'  <url><loc>{domain}/blog/{post["slug"]}</loc><priority>0.7</priority></url>\n'
        
    xml += '</urlset>'
    return xml, 200, {'Content-Type': 'application/xml'}

if __name__ == '__main__':
    app.run(debug=True)