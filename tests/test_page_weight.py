"""Page weight: pages load the purged Bootstrap CSS, no Bootstrap JS, and the
purged file still holds every Bootstrap class the templates use."""
import glob
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = os.path.join(ROOT, "static/vendor/bootstrap.min.css")
PURGED = os.path.join(ROOT, "static/vendor/bootstrap.purged.css")


def _classes(css):
    """Classes that have a rule of their own (`.x`, `.x:hover`), not only inside
    a compound selector like `.nav-fill .nav-item`."""
    out = set()
    for prelude in re.findall(r"([^{}]+)\{", css):
        for sel in prelude.split(","):
            m = re.fullmatch(r"\s*\.(-?[_a-zA-Z][\w-]*)(::?[\w-]+(\([^)]*\))?)*\s*", sel)
            if m:
                out.add(m.group(1))
    return out


def _used_classes():
    used = set()
    files = glob.glob(os.path.join(ROOT, "templates/**/*.html"), recursive=True)
    files += [os.path.join(ROOT, "app.py")] + glob.glob(os.path.join(ROOT, "static/js/*.js"))
    for f in files:
        text = open(f, encoding="utf-8").read()
        for attr in re.findall(r'class="([^"{}]*)"', text):
            used.update(attr.split())
        used.update(re.findall(r"classList\.\w+\('([\w-]+)'", text))
    return used


def test_purged_css_has_every_bootstrap_class_used():
    full = _classes(open(FULL, encoding="utf-8").read())
    purged = _classes(open(PURGED, encoding="utf-8").read())
    missing = sorted((_used_classes() & full) - purged)
    assert not missing, f"rerun PurgeCSS (scripts/purgecss.config.cjs); missing: {missing}"


def test_purged_css_is_small():
    assert os.path.getsize(PURGED) < 60 * 1024


@pytest.mark.parametrize("path", ["/", "/tax-calculator/illinois", "/no-tax-on-overtime-calculator"])
def test_pages_skip_full_bootstrap(path):
    from app import app
    html = app.test_client().get(path).get_data(as_text=True)
    assert "bootstrap.purged.css" in html
    assert "bootstrap.min.css" not in html
    assert "bootstrap.bundle" not in html
    assert 'aria-controls="navbarNav"' in html
