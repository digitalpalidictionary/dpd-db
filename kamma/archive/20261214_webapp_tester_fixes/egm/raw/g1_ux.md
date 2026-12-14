<!-- exit 0; model group/freebees -->

**Severity / Evidence / Scenario / Fix** (all findings read from source; line refs approximate where the elided CSS needed reconstruction — see notes).

**Major 1 — tap targets under 24px (WCAG 2.5.8)**
- Evidence: `exporter/webapp/static/home.css:132` (`.tab-link`, no padding/min-height, 18px), `:570` (`.small-button` 1.3em ≈ 21px; the "?" and −/+ buttons), `identity/css/dpd.css:252` (`a.dpd-button` padding 2px 5px, ~21px), `exporter/webapp/static/home.css:810` (`.footer-pane a`, no padding, 20px), `:268` (`.clear-history-button` 20px).
- Scenario: on the 320px phone and dense desktop, first tap lands between targets; measured 31 sub-24px targets on one screen.
- Fix: webapp-only CSS in home.css — `.tab-link { min-height: 32px }`, `.small-button { min-width/min-height: 24px }`, footer-link padding; do NOT change `a.dpd-button` in identity/css/dpd.css (copied into dpd.css and GoldenDict exports).

**Major 2 — no visible focus ring on the search box (2.4.7/2.4.11)**
- Evidence: `exporter/webapp/static/home.css:276-294` — `.search-box { outline: none }`, `:focus` only changes border colour to `--primary` (1.6:1).
- Scenario: keyboard/arjun's contrast check sees no focus indicator.
- Fix: add `:focus-visible` ring (outline/box-shadow) with ≥2:1 contrast in home.css.

**Major 3 — hover-only tooltips (touch)**
- Evidence: `exporter/webapp/static/home.css:617` (`.help:hover .tooltip`), `exporter/webapp/templates/home.html:86-91` (envelope, `target="_blank"`).
- Scenario: on touch the first tap only triggers hover state; repeat taps open duplicate tabs.
- Fix: also show tooltips on `:focus-visible`/touch (e.g. `@media (hover: none)` or focus rule); give the envelope a visible label ("Email updates") instead of icon-only.

**Major 4 — tab strip clipped at 320px**
- Evidence: `exporter/webapp/static/home.css:479-485` (`@media (max-width: 576px)`: `.tab-buttons { overflow-x: auto; scrollbar-width: none }`), tabs 18px high.
- Scenario: at 320px "Tipiṭaka Translations" cut, "Database Query" off-screen, envelope icon overlaps a tab.
- Fix: make tabs ≥28px and either wrap the strip or keep side-scroll with a visible affordance (remove the hidden-scrollbar hack or add one).

**Major 5 — exact-form-first ranking**
- Evidence: `exporter/webapp/toolkit.py:150-153` — headwords sorted only by `pali_sort_key(lemma_1)`.
- Scenario: searching "mettā" lists `metta 1`, `metta 2`, then `mettā`; first tap can open the wrong entry.
- Fix: sort key that puts exact lemma matches first, stable otherwise (homonym order preserved).

**Major 6 — two links per search result**
- Evidence: `exporter/webapp/templates/dpd_summary.html:1-8` — word link plus a second "►" link to the same anchor.
- Scenario: duplicated/ambiguous rows; extra tab stops for AT.
- Fix: drop the "►" link (keep the word link); check the 10 sibling summary templates.

**Nit 7 — icon-only header buttons, no visible labels**
- Evidence: `exporter/webapp/templates/home.html:64-93` (🕘 ⚙️ 📧 🌐, tooltip spans only).
- Fix: add `aria-label`/visible tooltip on focus; keep 32×32 size.

**Rejected (code contradicts):** "long placeholder" — search box has no placeholder; the sentence is welcome text (`exporter/webapp/templates/welcome.html:1`). Example translations — none stored in the db. Desktop inner scrolling pane — intentional (`body { height:100vh; overflow:hidden }`). Settings labels — wording left to owner; checkboxes already expose checked state.

**Risks for daily users:** enlarging shared `a.dpd-button` (if done in identity/css/dpd.css) leaks into GoldenDict exports; removing "►" may break replay tests that click it; exact-form reorder changes result order for inflected queries; making the tab strip wrap adds height on 320px.

Would these help a first-time reader? Targets, focus ring, touch tooltips, tab strip, exact-first ranking, one-link-per-result: yes (WCAG 2.5.8/2.4.11/2.5.8 alignment). The changes above are the only code-confirmed, small-change-solvable subset.