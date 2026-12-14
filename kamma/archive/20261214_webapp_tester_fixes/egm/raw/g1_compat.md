<!-- exit 0; model group/freebees -->

**Findings (confirmed against source; rejected items noted at end)**

1. **Major** — `exporter/webapp/static/home.css:132` (`.tab-link`, font-size 0.8em, no padding/min-height). Tabs measure 18px high; all personas. **Fix:** webapp-only `min-height`/padding ≥32px in home.css.
2. **Major** — `exporter/webapp/static/home.css:275-293` (`.search-box { outline: none }`, `:focus` only retints border). Focus delta 1.6:1. **Fix:** `:focus-visible` ring in home.css.
3. **Major** — `exporter/webapp/static/home.css:617` (`.help:hover .tooltip` only). Touch: first tap shows hover only; envelope (`home.html:87-91`, `target="_blank"`) needs two taps and every tap opens a new tab. **Fix:** tooltip on `:focus-within`/tap; envelope opens once.
4. **Major** — `exporter/webapp/static/home.css:479-485` (≤576px: `overflow-x:auto`, `scrollbar-width:none`). At 320px tabs cut off / off-screen, envelope overlaps. **Fix:** webapp-only home.css change (wrap or expose scrollbar at ≤320px); envelope out of strip.
5. **Major** — `exporter/webapp/toolkit.py:143-166` (headwords sorted by `pali_sort_key(lemma_1)`). Searching "mettā" returns lookup row "metta" (headwords metta 1, metta 2, mettā) → wrong order. **Fix:** exact lookup-key match first in `make_dpd_html`.
6. **Major** — `exporter/webapp/templates/dpd_summary.html:2` and `:7` (same for 10 sibling `*_summary.html`): word link + "►" link to the same `#anchor`. **Fix:** keep one link per row, drop "►".

Rejected (code contradicts): welcome sentence/placeholder (`welcome.html:1`; `test_startup_template.py` asserts it), example English translations (db has none), desktop inner pane (`home.css:101-113`, `home.css:1111` — phones scroll whole page).

**Leaks / rollback**
- `identity/css/dpd.css:252` (`a.dpd-button`, padding 2px 5px) is copied by `tools/css_manager.py` into `exporter/webapp/static/dpd.css`, the GoldenDict css-and-fonts bundle, and `exporter/wxt_extension`. Any pill-size edit there leaks into GoldenDict + extension. **Roll back:** revert `home.css` hunk; never edit `identity/css/dpd.css`.
- Summary templates + `toolkit.py`: their `dpd_html` feeds `/search_json` and `/gd` (GoldenDict route). Anchors (`#metta_1`) unchanged by fix 6. **Roll back:** git revert of `toolkit.py` and the 11 `*_summary.html`.
- localStorage (home.html inline script): theme/sans-serif/fontSize/pane keys untouched by all six fixes.
- Russian site: different host (`home.js:353`); no Russian template in repo.
- Permalinks: unaffected.

**Tests (tests/exporter/webapp/)** — none I read pins the "►" duplicate or result order. `test_startup_template.py` asserts the welcome sentence (rejected change, so no break). `test_deep_link_pending.py` asserts home.css ordering (`@media (max-width: 750px)` before `html.search-pending`) — CSS edits must preserve that order. Ranking/► changes are only observable via `/search_json` and `/gd`, which no such test asserts.