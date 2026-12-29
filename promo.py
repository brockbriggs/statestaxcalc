"""Paid-link layout test: which layout shows today, and how often each is seen
and clicked.

Layout rotates by calendar day (Boise date), not per visitor: the site sets no
cookies, and a daily rotation keeps one visitor on one layout all day.
?layout=<name> previews a layout; previews are never counted.

Counts are totals only (day, offer, layout, page, event). No IP address,
browser details or calculator numbers are stored.
"""
import os
import re
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

LAYOUTS = ('row', 'question', 'facts')
EVENTS = ('view', 'click')
DB_PATH = os.environ.get('PROMO_DB') or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'instance', 'promo_counts.db')
_BOT = re.compile(r'bot|crawl|spider|slurp|headless|lighthouse|preview|python|curl|wget', re.I)


def today():
    return datetime.now(ZoneInfo('America/Boise')).date()


def layout_for(day):
    return LAYOUTS[day.toordinal() % len(LAYOUTS)]


def is_bot(user_agent):
    return not user_agent or bool(_BOT.search(user_agent))


def _connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=2)
    con.execute('CREATE TABLE IF NOT EXISTS promo (day TEXT, offer TEXT, layout TEXT, page TEXT,'
                ' event TEXT, n INTEGER NOT NULL, PRIMARY KEY (day, offer, layout, page, event))')
    return con


def record(offer, layout, page, event):
    """Add one. Returns False instead of raising: counting never breaks a page."""
    try:
        con = _connect()
        try:
            with con:
                con.execute('INSERT INTO promo VALUES (?,?,?,?,?,1) ON CONFLICT(day, offer, layout, page, event)'
                            ' DO UPDATE SET n = n + 1', (today().isoformat(), offer, layout, page, event))
        finally:
            con.close()
        return True
    except (sqlite3.Error, OSError):
        return False


def totals(by):
    """[{key, view, click}] summed by 'layout' or 'page'."""
    assert by in ('layout', 'page')
    if not os.path.exists(DB_PATH):
        return []
    try:
        con = _connect()
        try:
            rows = con.execute(f'SELECT offer, {by}, event, SUM(n) FROM promo GROUP BY 1, 2, 3').fetchall()
        finally:
            con.close()
    except (sqlite3.Error, OSError):
        return []
    out = {}
    for offer, key, event, n in rows:
        out.setdefault((offer, key), {'offer': offer, 'key': key, 'view': 0, 'click': 0})[event] = n
    return [out[k] for k in sorted(out)]
