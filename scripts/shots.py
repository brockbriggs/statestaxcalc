#!/usr/bin/env python3
"""Screenshot pages of a locally served site for design audits and design PRs.

Usage:
  python3 scripts/shots.py --base http://localhost:8765 --out docs/design/shots/2026-12-08 / /pole-barn/40x60/
  python3 scripts/shots.py --base http://localhost:8765 --out docs/design/shots/2026-12-08 --label after /

For each route it saves (JPEG, quality 60):
  <slug>-<label>-phone-top.jpg     first phone screen, 375x812 (what a visitor sees before scrolling)
  <slug>-<label>-phone-full.jpg    whole page at 375 wide (cut at 6000 px)
  <slug>-<label>-desktop-top.jpg   first desktop screen, 1280x800
and prints one JSON line per route with checks an agent can act on:
  sideways_scroll  page is wider than the phone screen (bad)
  first_screen_h1  the H1 is inside the first phone screen
  first_screen_cta a link/button styled as a call to action is inside the first phone screen
  visuals          count of img/svg/canvas/picture on the page
  html_kb          size of the HTML document
Exit code 1 if any route fails to load.

Chrome: uses /usr/bin/google-chrome when present (cloud sessions have it), else Playwright's own Chromium.
Install once per session: pip install --break-system-packages -q playwright
"""
import argparse, json, os, re, sys

CTA_JS = """() => {
  const vh = window.innerHeight;
  const els = [...document.querySelectorAll('a,button')].filter(e => {
    const r = e.getBoundingClientRect(); if (r.top >= vh || r.bottom <= 0 || r.width === 0) return false;
    const s = getComputedStyle(e); const bg = s.backgroundColor;
    return bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent' && r.height >= 36;
  });
  const h1 = document.querySelector('h1'); const hr = h1 ? h1.getBoundingClientRect() : null;
  return {
    sideways_scroll: document.documentElement.scrollWidth > window.innerWidth + 1,
    first_screen_h1: !!(hr && hr.top < vh),
    first_screen_cta: els.map(e => e.innerText.trim().slice(0, 40)).filter(Boolean).slice(0, 3),
    visuals: document.querySelectorAll('img,svg,canvas,picture').length,
    html_kb: Math.round(document.documentElement.outerHTML.length / 1024),
  };
}"""


def slug(route):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", route).strip("-")
    return s or "home"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="now")
    ap.add_argument("--route", action="append", default=[], metavar="URL_PREFIX=FILE",
                    help="Serve a CDN file from disk (the cloud blocks most CDNs). Repeatable.")
    ap.add_argument("--add-css", action="append", default=[], metavar="FILE",
                    help="Inject a local stylesheet after load (e.g. compiled Tailwind). Repeatable.")
    ap.add_argument("routes", nargs="+")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright missing: run `pip install --break-system-packages -q playwright` and retry")
    os.makedirs(a.out, exist_ok=True)
    chrome = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    failed = False
    with sync_playwright() as p:
        b0 = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome else p.chromium.launch()
        maps = [r.split("=", 1) for r in a.route]

        class B:  # every page gets the CDN routes and injected CSS
            def new_page(self, **kw):
                pg = b0.new_page(**kw)

                def handle(route, request):
                    u = request.url
                    if re.match(r"https?://(localhost|127\.0\.0\.1)", u):
                        return route.continue_()
                    for prefix, f in maps:
                        if u.startswith(prefix):
                            ctype = "text/css" if f.endswith(".css") else "application/javascript"
                            return route.fulfill(path=f, content_type=ctype)
                    return route.abort()  # the cloud blocks other hosts; failing fast beats a 30 s hang

                pg.route("**/*", handle)
                return pg
            def close(self):
                b0.close()
        b = B()
        for r in a.routes:
            url = a.base.rstrip("/") + r
            name = f"{slug(r)}-{a.label}"
            try:
                ph = b.new_page(viewport={"width": 375, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
                ph.goto(url, wait_until="load", timeout=30000)
                for c in a.add_css: ph.add_style_tag(path=c)
                ph.wait_for_timeout(300)
                ph.screenshot(path=f"{a.out}/{name}-phone-top.jpg", type="jpeg", quality=60)
                checks = ph.evaluate(CTA_JS)
                ph.close()
                pf = b.new_page(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True)
                pf.goto(url, wait_until="load", timeout=30000)
                for c in a.add_css: pf.add_style_tag(path=c)
                h = min(pf.evaluate("document.documentElement.scrollHeight"), 6000)
                pf.set_viewport_size({"width": 375, "height": h})
                pf.screenshot(path=f"{a.out}/{name}-phone-full.jpg", type="jpeg", quality=50)
                pf.close()
                dk = b.new_page(viewport={"width": 1280, "height": 800})
                dk.goto(url, wait_until="load", timeout=30000)
                for c in a.add_css: dk.add_style_tag(path=c)
                dk.wait_for_timeout(300)
                dk.screenshot(path=f"{a.out}/{name}-desktop-top.jpg", type="jpeg", quality=60)
                dk.close()
                print(json.dumps({"route": r, "ok": True, **checks}))
            except Exception as e:
                failed = True
                print(json.dumps({"route": r, "ok": False, "error": str(e)[:200],
                                  "fix": "Is the local server running at --base? Start it as docs/DESIGN.md 'Serve locally' says."}))
        b.close()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
