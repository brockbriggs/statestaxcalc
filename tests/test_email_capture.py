"""Email capture (BACKLOG M3): ships hidden. With an empty buttondown_username
no page has the form; with a fixture username it shows only on verified state
pages, paycheck pages, the overtime, tips and senior calculators and (C3)
/2026-tax-brackets, /w4-calculator and /tax-refund-calculator, and (C5)
/child-tax-credit-calculator, /1099-tax-calculator (+ its state pages),
/401k-withdrawal-tax-calculator, /social-security-tax-calculator and the home
page, after the next-step box (home: end of page), never inside #results and
never on /embed."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import app as app_module  # noqa: E402

client = app_module.app.test_client()
ACTION_RE = r'action="https://buttondown\.com/api/emails/embed-subscribe/'
FIXTURE = 'fixture-user'
# BACKLOG C3 (2026-12-25): non-state pages with GSC clicks.
C3_PAGES = {'/2026-tax-brackets', '/w4-calculator', '/tax-refund-calculator'}
# BACKLOG C5 (2026-12-28): pages with GSC impressions (11-30..12-27) that lacked it.
C5_PAGES = {'/child-tax-credit-calculator', '/', '/1099-tax-calculator',
            '/401k-withdrawal-tax-calculator', '/social-security-tax-calculator'}
VERIFIED = {s['slug'] for s in app_module.STATES if app_module.state_is_verified(s)}


def sitemap_paths():
    xml = client.get('/sitemap.xml').get_data(as_text=True)
    return [u.replace(app_module.SITE_URL, '') or '/' for u in re.findall(r'<loc>([^<]+)</loc>', xml)]


def all_paths():
    paths = sitemap_paths() + ['/embed/'] + [f'/embed/{k}' for k in app_module.EMBEDS]
    paths += ['/tax-calculator/' + s['slug'] for s in app_module.STATES]
    return sorted(set(paths))


def expected(path):
    m = re.fullmatch(r'/tax-calculator/([\w-]+)', path)
    if m:
        return m.group(1) in VERIFIED
    if re.fullmatch(r'/paycheck-calculator/[\w-]+', path) or re.fullmatch(r'/1099-tax-calculator/[\w-]+', path):
        return True
    return bool(re.fullmatch(r'/(no-tax-on-overtime-calculator|no-tax-on-tips-calculator)(/[\w-]+)?', path)
                or path in C3_PAGES or path in C5_PAGES or path == '/senior-tax-deduction-calculator')


class _InResults(HTMLParser):
    """Records whether the subscribe form opens inside the element id="results"."""
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__()
        self.stack, self.form_in_results = [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'form' and 'embed-subscribe' in (a.get('action') or ''):
            self.form_in_results = any(i == 'results' for _, i in self.stack)
        if tag not in self.VOID:
            self.stack.append((tag, a.get('id')))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def test_no_form_with_empty_config(monkeypatch):
    monkeypatch.setattr(app_module, 'SITE_CONFIG', dict(app_module.SITE_CONFIG, buttondown_username=''))
    assert app_module.site_config('buttondown_username') == ''
    for path in all_paths():
        r = client.get(path)
        if r.status_code != 200:
            continue
        html = r.get_data(as_text=True)
        assert 'embed-subscribe' not in html, path
        assert 'email-capture' not in html, path


def test_form_only_on_target_pages_with_fixture(monkeypatch):
    monkeypatch.setattr(app_module, 'SITE_CONFIG',
                        dict(app_module.SITE_CONFIG, buttondown_username=FIXTURE))
    shown, wrong, inside = set(), [], []
    for path in all_paths():
        r = client.get(path)
        if r.status_code != 200:
            continue
        html = r.get_data(as_text=True)
        has = 'embed-subscribe' in html
        if has != expected(path):
            wrong.append(path)
        if not has:
            continue
        shown.add(path)
        assert len(re.findall(ACTION_RE + re.escape(FIXTURE) + '"', html)) == 1, path
        form = html[html.index('embed-subscribe'):]
        form = form[:form.index('</form>')]
        assert 'method="post"' in html[html.rindex('<form', 0, html.index('embed-subscribe')):html.index('embed-subscribe')]
        assert 'type="email"' in form and 'name="email"' in form and ' required' in form, path
        assert 'checked' not in form and 'type="checkbox"' not in form, path
        assert 'Get one email when the 2027 tax numbers or filing dates change.' in form, path
        assert 'href="/privacy"' in form, path
        if path == '/':
            # Home has no result or next-step box: the form sits after all page content.
            assert 'id="next-steps-h"' not in html
            assert html.index('id="statePick"') < html.index('embed-subscribe'), path
        else:
            assert html.index('id="next-steps-h"') < html.index('embed-subscribe'), path
        p = _InResults()
        p.feed(html)
        if p.form_in_results:
            inside.append(path)
    assert not wrong, wrong
    assert not inside, inside
    # Each target kind is covered.
    assert '/no-tax-on-overtime-calculator' in shown
    assert '/no-tax-on-tips-calculator' in shown
    assert '/senior-tax-deduction-calculator' in shown
    assert C3_PAGES <= shown, C3_PAGES - shown
    assert C5_PAGES <= shown, C5_PAGES - shown
    assert any(p.startswith('/paycheck-calculator/') for p in shown)
    assert any(p.startswith('/tax-calculator/') for p in shown)


def test_unverified_state_page_has_no_form(monkeypatch):
    monkeypatch.setattr(app_module, 'SITE_CONFIG',
                        dict(app_module.SITE_CONFIG, buttondown_username=FIXTURE))
    unverified = [s['slug'] for s in app_module.STATES if not app_module.state_is_verified(s)]
    assert unverified
    for slug in unverified:
        assert 'embed-subscribe' not in client.get(f'/tax-calculator/{slug}').get_data(as_text=True), slug
    verified = sorted(VERIFIED)[0]
    assert 'embed-subscribe' in client.get(f'/tax-calculator/{verified}').get_data(as_text=True)


def test_live_config_points_at_statestaxcalc():
    # Brock, Inbox #29 item 13 (2026-12-23): Buttondown username "statestaxcalc".
    html = client.get('/no-tax-on-overtime-calculator').get_data(as_text=True)
    assert 'action="https://buttondown.com/api/emails/embed-subscribe/statestaxcalc"' in html


def test_c5_pages_render_form_once_and_embed_has_none(monkeypatch):
    monkeypatch.setattr(app_module, 'SITE_CONFIG',
                        dict(app_module.SITE_CONFIG, buttondown_username=FIXTURE))
    for path in sorted(C5_PAGES):
        html = client.get(path).get_data(as_text=True)
        assert html.count('embed-subscribe') == 1, path
    for path in ['/embed/'] + [f'/embed/{k}' for k in app_module.EMBEDS]:
        r = client.get(path)
        if r.status_code == 200:
            assert 'embed-subscribe' not in r.get_data(as_text=True), path
