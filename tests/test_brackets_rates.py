"""R63: /2026-tax-brackets labels marginal and effective rate; numbers unchanged."""
import re
import app as appmod


def test_labels_and_title():
    html = appmod.app.test_client().get('/2026-tax-brackets').get_data(as_text=True)
    title = re.search(r'<title>(.*?)</title>', html, re.S).group(1).strip()
    assert 'Married Filing Jointly' in title  # C2 title; values checked in test_brackets_mfj_snippet.py
    assert len(title.split(' | ')[0]) <= 65
    assert re.search(r'Marginal rate \d+% · Effective rate \d+\.\d%', html)
    assert 'Marginal vs. effective tax rate' in html
