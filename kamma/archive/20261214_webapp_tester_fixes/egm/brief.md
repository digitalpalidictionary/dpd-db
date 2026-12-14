# EGM brief — 20261214_webapp_tester_fixes

## Request

- use omp freebees for subegents

Read <repo root>/web-agent-testers/HANDOFF.md and
web-agent-testers/REPORT.md in this repo. Three AI testers used dpdict.net
and left findings, screenshots, and 7 replayable Playwright tests.

Make a fix plan from the handoff: inspect the webapp code first, list the
files you would change per fix, the order, risks, and how each fix gets
verified. Wait for my go-ahead before editing any code.

Hard rules: dpdict.net is live — never submit the feedback form or any form
that messages real people. Do not npm install in the repo root (Python repo);
replay tests in a scratch folder as the handoff describes.

Later message (user, 2026-12-14): "Listen, you don't have to agree with the
findings. That's why I asked you to do the EGM. only whats genuinely useful
must make it into the plan. but i think it makes some valid points."

## Facts verified by reading the source (2026-12-14)

Webapp = FastAPI app `exporter/webapp/main.py`, page template
`exporter/webapp/templates/home.html`, styles `exporter/webapp/static/home.css`,
scripts `exporter/webapp/static/app.js`, `home.js`, `dpd.js`. Local serve:
`just webapp` (uvicorn on port 8080, reads the local `dpd.db`).

1. Top tabs (`.tab-link`, home.css:132) have `font-size: 0.8em` and no
   padding or min-height. The header icon buttons (`.panel-toggle-button`,
   `.email-button`) are already 32x32px.
2. "?" help and the font-size "- / +" buttons are `.small-button`
   (home.css:570), 1.3em square.
3. Entry pills are `a.dpd-button`, styled in `identity/css/dpd.css:252`
   (padding 2px 5px, font-size 80%). That file is the shared master stylesheet:
   `tools/css_manager.py` copies it into the webapp (`exporter/webapp/static/dpd.css`,
   regenerated on every webapp start) AND into every GoldenDict export.
   So a size change there changes GoldenDict too; a webapp-only change belongs in home.css.
4. Footer links: `.footer-pane a` (home.css:810), no padding.
5. Search box: `.search-box { outline: none }`, focus only changes the 2px
   border colour to `--primary` (home.css:275-293). No `:focus-visible` rule exists.
6. Tooltips are hover-only: `.help:hover .tooltip { visibility: visible }`
   (home.css:617). The "?" button's Velthuis help lives only in that tooltip,
   no JS. The envelope is an `<a target="_blank">` to a Google Form with a
   hover tooltip "Email updates" (home.html:87-91); on touch devices the first
   tap triggers the hover state. Each tap on a target=_blank link opens a new tab.
7. History/Settings header buttons hide below 750px (home.css:1107).
8. At max-width 576px the tab strip is deliberately `overflow-x: auto;
   scrollbar-width: none` (home.css:479-485, comment: tabs scroll sideways
   instead of pushing the buttons off screen). The scrollbar is hidden on purpose.
9. Search ranking: `make_dpd_html` in `exporter/webapp/toolkit.py:143-166`
   sorts the headwords of each lookup row with `pali_sort_key(lemma_1)`.
   In the live db, lookup keys `metta` and `mettā` both hold headwords
   [53198 metta 1 adj, 53199 metta 2 nt, 53212 mettā fem], so both searches show
   metta 1, metta 2, mettā in that order. The "metta grammar" row is a separate
   grammar summary from the same lookup row.
10. Every summary row template (dpd_summary.html and 10 sibling *_summary.html)
    renders the word link AND a "►" link to the same anchor.
11. The search box has NO placeholder. The sentence "Search for Pāḷi or English
    words above using Unicode or Velthuis characters." is the first line of
    `templates/welcome.html`, shown on the empty home page.
12. Settings switches are `<input type=checkbox>` with aria-labels such as
    "grammar closed / open" and the same visible text (home.html:191-259).
    A checkbox already exposes its checked state to screen readers.
13. Desktop layout is an app shell: body `height:100vh; overflow:hidden`
    (home.css:101-113), `.dpd-pane` scrolls inside. Below 750px body is
    `height:auto; overflow:auto` (home.css:1111) so phones scroll the whole page.
14. Opening an entry section (grammar, declension, ...) is handled in
    `static/dpd.js:58-106`; it toggles `.hidden` and never scrolls the opened
    section into view.
15. Examples: DPD stores `example_1`, `source_1`, `sutta_1` (Pāḷi + citation);
    there is no English translation column for examples.
16. Search suggestions (`app.js:1594-1658`) are plain `div.dropdown-item`s;
    a click fills the box and calls `performSearch()`, which shows a loading
    state on the search button.
17. The Russian site is a different host (`changeLanguage` in home.js:353
    swaps to `ru.` hostname); no Russian template of home.html is in this repo.
18. The docs site (docs.dpdict.net, header truncation finding) is mkdocs,
    built from `docs/`, separate from the webapp.
19. Webapp tests live in `tests/exporter/webapp/` (29 files), e.g.
    `test_dpd_headword.py`, `test_startup_template.py`.

## Anchored hypothesis

The testers found real but mostly small usability faults in the dpdict.net
webapp. Fix only the ones the code confirms and that a CSS/template/one-function
change solves: bigger tap targets (webapp-only CSS), a visible focus ring,
tooltips that work on touch, a readable tab strip at 320px, exact-form-first
ranking in `make_dpd_html`, and one link per result for assistive tech.
Reject findings the code contradicts (placeholder, example translations,
desktop inner pane as a "bug") and leave content wording (intro sentence,
settings labels) to the owner.
