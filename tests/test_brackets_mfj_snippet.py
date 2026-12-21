"""C2: /2026-tax-brackets title + meta name married filing jointly; every number equals data/rules_2026.json."""
import html
import json
import re
from pathlib import Path

import app as appmod

RULES = json.loads((Path(__file__).resolve().parent.parent / 'data' / 'rules_2026.json').read_text())


def usd(x):
    return '${:,.0f}'.format(x)


def _page():
    return appmod.app.test_client().get('/2026-tax-brackets').get_data(as_text=True)


def test_title_names_both_statuses_from_rules():
    h = _page()
    t = html.unescape(re.search(r'<title>(.*?)</title>', h, re.S).group(1))
    assert t == f"{RULES['tax_year']} Tax Brackets: Single & Married Filing Jointly + Deduction"
    assert len(t) <= 65


def test_meta_values_equal_rules():
    h = _page()
    m = html.unescape(re.search(r'<meta name="description" content="(.*?)"', h).group(1))
    mfj = RULES['federal_brackets']['married']
    sd = RULES['standard_deduction']
    assert mfj[0][1] == 0.10 and mfj[1][1] == 0.12
    assert m == (f"{RULES['tax_year']} married filing jointly brackets: 10% up to {usd(mfj[0][0])}, "
                 f"12% up to {usd(mfj[1][0])}. Standard deduction {usd(sd['married'])} joint, "
                 f"{usd(sd['single'])} single (Rev. Proc. 2025-32).")
    assert len(m) <= 165
    # every dollar figure in the meta is a rules value
    allowed = {usd(mfj[0][0]), usd(mfj[1][0]), usd(sd['married']), usd(sd['single'])}
    assert set(re.findall(r'\$\d{1,3}(?:,\d{3})*', m)) == allowed


def test_mfj_65_line_from_senior_std_table():
    h = _page()
    line = re.sub(r'<[^>]+>', '', re.search(r'<p id="mfj-65">.*?</p>', h, re.S).group(0))
    yr = next(y for y in appmod.senior_std_table()['years'] if y['year'] == RULES['tax_year'])
    both = next(r for r in yr['rows'] if r['label'] == 'Married filing jointly, both 65+')
    one = next(r for r in yr['rows'] if r['label'] == 'Married filing jointly, one spouse 65+')
    assert f"{usd(both['total'])} in deductions if both spouses are 65+" in line
    assert f"{usd(one['total'])} if one is" in line
    # totals agree with the raw rules: std + 63(f) extra + senior deduction per spouse 65+
    sd, add, sr = RULES['standard_deduction'], RULES['additional_standard_deduction_65'], RULES['senior_deduction']
    assert both['total'] == sd['married'] + 2 * add['per_person']['married'] + 2 * sr['amount_per_person']
    assert one['total'] == sd['married'] + add['per_person']['married'] + sr['amount_per_person']
    assert '/senior-tax-deduction-calculator' in re.search(r'<p id="mfj-65">.*?</p>', h, re.S).group(0)
