<!-- exit 0; model group/freebees -->

**Major — Phantom “long placeholder” fix**
Evidence: `exporter/webapp/templates/home.html:101-104` (search `<input>` has no `placeholder`); `exporter/webapp/templates/welcome.html:1` is the quoted sentence, included at `home.html:164-166`.
Scenario: HANDOFF Phase 1.3 “shortens” a placeholder that does not exist; the tester read welcome text as placeholder chrome.
Fix: Reject. No placeholder change. Any welcome-text edit is owner wording, not a usability bug.

**Major — Inner scrolling pane is the design, not a bug**
Evidence: `exporter/webapp/static/home.css:89-98` (`body{height:100vh;overflow:hidden}`), `home.css:611-617` (`.main-pane{overflow:hidden}`), `home.css:714-730` (`.dpd-pane{overflow-y:auto}` with styled 10px scrollbar).
Scenario: Nadia expected normal page scroll. Converting to page scroll breaks the intentional three-pane app (history/results/settings), sticky header and independent panes — large regression for one desktop persona.
Fix: Reject redesign. At most, scroll an expanded panel into view inside the existing pane. Grammar-table crowding is already covered by horizontal scrolling: `identity/css/dpd.css:14-22` (`div.dpd{overflow:auto}`).

**Major — Exact-form-first ranking is narrower than claimed**
Evidence: `exporter/webapp/toolkit.py:141-145` sorts only headwords by `pali_sort_key(x.lemma_1)`; `toolkit.py:117-121` orders lookup rows by rowid and `:147-260` interleaves headwords, roots, grammar, deconstructor, etc.
Scenario: Boosting exact lemma inside the headword branch does not make `mettā` first overall if other lookup types precede it; careless tie-breaking can also disturb metta 1/2 homonym order.
Fix: Keep only if implemented as stable first key `(lemma_1 != q, pali_sort_key(...))` for both summary and entry HTML. Verify homonym order unchanged.

**Major — Visible icon labels / stateful settings labels solve persona literalism, not user pain**
Evidence: header buttons carry tooltip text at `home.html:62-95` (RSS already has `aria-label`); settings are native checkboxes, e.g. `home.html:185-232`, whose checked state is exposed to assistive tech and shown by switch position. Welcome text at `welcome.html:1-9` already explains search, settings and docs.
Scenario: Nadia/tom sighted-AI personas want every control spelled out. Visible labels crowd the 320px header; renaming nine switches to stateful text needs JS synchronisation and can desync from checkbox state.
Fix: Reject visible labels and label rewrites. Leave intro/contact/settings wording to the owner. At most add `aria-label` where a button truly lacks a name.

**Nit — Tap targets: real below 24px, but tester counting inflates scope**
Evidence: `home.css:124-138` tab-link has no padding at `0.8em`; `home.css:562-578` `.small-button{width/height:1.3em}`; `identity/css/dpd.css:253-266` pill padding `2px 5px`, font `80%`. Counter-evidence: `.panel-toggle-button` is already 32×32 at `home.css:171-185`, and the font-size setting scales `em` targets.
Scenario: 31 sub-24px targets include dense inline/footer links counted by a desktop-mouse persona. Enlarging everything to 44px damages entry density.
Fix: Bounded webapp-only CSS: tabs, “?”, ± and pills to ~28–32px height; leave shared `identity/css/dpd.css` alone so GoldenDict/other exporters are untouched. Do not chase footer inline links.

**Nit — 320px tab strip: intentional scroll, missing affordance only**
Evidence: `home.css:468-475` `@media(max-width:576px)` deliberately sets `.tab-buttons{overflow-x:auto;scrollbar-width:none}` with comment explaining the choice; labels are long at `home.html:52-68`.
Scenario: Tom’s 320px viewport is below real iPhone SE CSS width. Wrapping/shrinking labels for this persona harms the desktop strip and worsens overflow once tap targets grow.
Fix: Keep sideways scroll; add a visible fade/scrollbar affordance at ≤576px only. Do not redesign tabs for 320px.

**Nit — Duplicate result links: assistive-tech verbosity, not sighted ambiguity**
Evidence: `REPORT.md` problem 4; summary and entry are rendered separately at `toolkit.py:147-155`.
Scenario: Two stops to one anchor annoy screen readers; sighted users are unaffected. Removing “►” in a shared template changes non-webapp outputs.
Fix: Webapp-only `aria-hidden`/`tabindex="-1"` on the second link, or reject as Nit. Do not edit shared templates blindly.

**Nit — Focus ring and touch tooltips: keep, narrowly**
Evidence: `home.css:273-292` search box has `outline:none`, focus only recolours border (measured 1.6:1); `home.css:585-608` tooltips show only on `.help:hover`, never `:focus-visible`.
Scenario: Keyboard users tabbing back lose position; touch users get sticky-hover double-taps (envelope).
Fix: Add a ≥2:1 `:focus-visible` outline on search; add `:focus-within/:focus-visible` tooltip triggers. No new visible labels, no tooltip redesign.

**Nit — Remaining tester items are noise**
Evidence: `REPORT.md` problems 9, 11, 12 self-hedge (“may be expected async”, “observed once”); examples translations belong to the separate Tipiṭaka Translations tab (`home.html:60-63`) and are not stored as DPD example translations.
Scenario: Pāḷi-only examples, spinner-only suggestion tap, and one transient 30s load invite data joins, loading-state churn and server work with no reproduced failure.
Fix: Reject all three. Revisit only with a reproduced load failure or a user (not persona) request.