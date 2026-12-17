# Browser batch: tax agency pages the nightly robot cannot read

Some source pages return nothing useful to the robot's fetch tool (a summary, a block, a redirect to the home page, content behind tabs or scripts, text only in an image or PDF). They are read in a real browser in an interactive chat, in one batch. Never publish a number or rule from a partial read.

## Robot rules (unattended runs)
1. Try first: WebSearch, then WebFetch a URL that appeared in the results; try one other route (the source's own menu or related page found in the same results). If it still cannot be read, it goes on the list.
2. Keep ONE open `brock` issue titled `To do: browser read batch (say "read blocked pages")`. Create it if none is open and the list is non-empty. Never open an issue or comment per page.
3. Edit the issue body in place (`gh api repos/brockbriggs/statestaxcalc/issues/<n> -X PATCH -F body=@file`). One line per page: subject, URL tried, what is missing.
4. Mark the matching BACKLOG.md item `blocked: browser batch` and keep working other items. Never add a URL you did not try. Sources that simply do not state the fact are not blocked; log them in DECISIONS.md.
5. Do not ask Brock to run it until the list holds 8 or more pages, or the blocked item is in the top 3 of BACKLOG.md.
6. After a batch: readings are in data/raw/, build from them, comment "🤖 Done", close the issue.

## How Brock runs it
In a Claude chat in the SEO Master project with the desktop app open: `read blocked pages for statestaxcalc`. About 5-15 minutes.

## Interactive chat steps
1. Read the issue; clone the repo; check out the open `agent/` PR branch if one exists.
2. Open each URL in the browser and read the page text (screenshots for images and PDFs). Open hidden content first (tabs, accordions, pickers). If the page is a home page or 404, find the real page through the site's own links; never guess a URL.
3. Save `data/raw/<subject>_<page>_<YYYY-MM-DD>.txt` with header lines SOURCE, CAPTURED, NOTE, then `=====TEXT=====` and the text. Never fill gaps from memory.
4. One commit per item, run the repo's checks, push the PR branch, comment on the issue in plain English, empty the list.
