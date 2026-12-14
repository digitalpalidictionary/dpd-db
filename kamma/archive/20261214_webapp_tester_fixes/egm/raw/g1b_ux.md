<!-- exit 0; model group/freebees -->

**Major — Tap-target fix overshoots WCAG and harms dense daily use**
Evidence: `exporter/webapp/static/home.css:132` tabs have no padding/min-height; `identity/css/dpd.css:252` pills are `padding:2px 5px`; `exporter/webapp/static/home.css:570` `.small-button` is 1.3em square.
Failure: WCAG 2.2 SC 2.5.8 (AA) requires only 24×24px. Raising every tab/pill/button to 32–44px, as the handoff suggests, inflates each entry header — entries carry ~10 pills (`grammar…feedback`) in a flex-wrap box (`identity/css/dpd.css:245`) inside a fixed `100vh` app shell (`home.css:101`). Daily desktop users see fewer entries per screen and scroll more in the inner pane; the cure reproduces finding 5.
Fix: Webapp-only override reaching exactly ≥24px height (padding-block), keeping font-size/inline density. 44px is AAA (2.5.5), not required here.

**Major — “Readable 320px tab strip” is not solved by taller targets**
Evidence: `exporter/webapp/static/home.css:479-485` deliberately sets `overflow-x:auto; scrollbar-width:none` at ≤576px; tab labels are full text in `exporter/webapp/templates/home.html:64-80`.
Failure: Enlarging tabs without shortening/wrapping labels increases horizontal overflow; “Database Query” stays off-screen, now tap-bigger but undiscoverable. A first-time phone user still cannot see it.
Fix: At ≤576px, wrap tabs onto a second row or visually shorten labels with matching accessible names, and reserve space for header icons so nothing overlaps. Verify at 320px that all four tabs are visible without sideways scrolling.

**Major — Touch tooltips cannot fix the envelope; they entrench the two-tap bug**
Evidence: `exporter/webapp/templates/home.html:87-91` envelope is `<a target="_blank">` with hover-only tooltip; `exporter/webapp/static/home.css:617` shows tooltips on `:hover` only.
Failure: An anchor cannot both reveal a tooltip on first tap and open on first tap. “Tooltips that work on touch” preserves the reported double-tap/duplicate-tab behaviour. The “?” button (`home.html:131`) needs the opposite treatment — it is a `<button>`, so click/focus toggling works there.
Fix: Give the envelope a visible text label or `aria-label="Email updates"` and let one tap open it once; convert “?” to an `aria-expanded` disclosure shown by `.help:focus-visible/.focus-within` as well as click, with `max-width` so its nowrap tooltip (`home.css:590-606`) does not overflow a 320px viewport.

**Major — Focus-ring fix is scoped to one element the code strips elsewhere**
Evidence: `exporter/webapp/static/home.css:275-293` search box: `outline:none`, focus only recolors border (~1.6:1 measured); `home.css:132-148` `.tab-link` also sets `outline:none` with no `:focus-visible` rule anywhere.
Failure: Keyboard desktop users tabbing through tabs/pills/buttons get no visible focus (SC 2.4.7), and a focus indicator clipped by the scrolling tab strip or dropdown would fail SC 2.4.11 (Focus Not Obscured).
Fix: One shared `:focus-visible` rule (≥2px outline, ≥3:1 against adjacent colours, `outline-offset`) applied to tabs, search box, pills and icon buttons — not search-only. Keep the search border change as enhancement, not the sole indicator.

**Major — Exact-form-first ranking only works within one lookup row**
Evidence: `exporter/webapp/toolkit.py:143-166` sorts headwords of each lookup row by `pali_sort_key(lemma_1)` only, then iterates rows sequentially.
Failure: Searching `mettā` works if boosted, but ASCII/Velthuis `metta` never equals lemma `mettā`; an exact match in a later lookup row still loses to earlier rows. A naive `lemma_1 == q` key can also disturb homonym order (metta 1 before 2) unless secondary sort is stable.
Fix: Stable sort key `(lemma != normalized_q, pali_sort_key, id)` applied across all rows, with `q` normalized the same way lookup keys are. Test `mettā`, `metta`, and Velthuis input.

**Nit — One-link-per-result: deleting “►” removes a sighted affordance**
Evidence: `exporter/webapp/templates/dpd_summary.html:1-7` renders word link and “►” link to the same anchor.
Failure: Full deletion helps screen readers but removes the right-edge click target sighted daily users may rely on.
Fix: Keep “►” visually, add `aria-hidden="true" tabindex="-1"`; or make the whole row one link, which also enlarges the target.

**Nit — Footer links are the wrong target for padding**
Evidence: `exporter/webapp/static/home.css:810` `.footer-pane a` has no padding; links sit inline in a sentence (`home.html:263-285`).
Failure: SC 2.5.8 exempts inline links whose size is set by line-height; block padding on inline anchors causes overlap and uneven separators.
Fix: Increase footer line-height/padding-block on the pane, not per-link boxes.