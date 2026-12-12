import re
from app import app


def test_tracker_jump_select_lists_every_row():
    html = app.test_client().get('/states-that-tax-overtime-and-tips').get_data(as_text=True)
    sel = html[html.index('id="tr-jump-sel"'):]
    sel = sel[:sel.index('</select>')]
    opts = re.findall(r'<option value="([a-z-]+)">', sel)
    rows = re.findall(r'data-tracker-state="([a-z-]+)"', html)
    assert len(rows) == 51
    assert opts == rows
    # the select sits above the summary table
    assert html.index('id="tr-jump-sel"') < html.index('class="table tr-sum')
