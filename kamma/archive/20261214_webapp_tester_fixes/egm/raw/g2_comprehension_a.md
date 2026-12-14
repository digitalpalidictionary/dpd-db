<!-- exit 0; model group/workhorses-no-claude -->

## Restatement (naive reader)

The webapp (`exporter/webapp/`) got tester findings; this spec plans fixes F1–F9 (24px tap targets, one focus ring, touch-safe tooltips/envelope, wrapped tabs at 320px, exact-form search ranking, one link per summary row, scroll-into-view on open, welcome description, gitignore), drops the rest with reasons, and verifies via pytest, a local-server replay, and owner spot-checks. Hard rule: `identity/css/dpd.css` (master, shared with GoldenDict) and the generated copy are untouchable; webapp-only CSS lives in `home.css`.

## Findings

**1. Major — F6's template list is incomplete.** The templates dir holds **12** `*_summary.html` files; F6 lists 11 and omits `spelling_summary.html` (dir listing, `exporter/webapp/templates`). All siblings (e.g. `dpd_summary.html:1-6`) carry the word link + "►" pair. Scenario: the new pytest check "every `*_summary.html` ► link carries aria-hidden" either fails on `spelling_summary.html`, or the spec's "every" claim is false for a live row type. Fix: check it and add it to the list, or state why it's excluded.

**2. Major — F2's premise is unverified.** F2 requires "an existing CSS variable that differs between light and dark mode". I found no variable definitions at all: `home.css:106-112` `:root` defines only fonts; `identity/css/dpd.css` (all 740 lines) has no `:root` and no per-mode variable overrides — every dark difference is a `.dark-mode` class rule (`home.css:144-147`, `dpd.css:733-740`; the `license-line` comment even says it avoids "a per-mode colour"). Scenario: implementer hunts for the variable, finds none, and must invent a second dark rule (violating "one rule only") or a new variable (violating "existing"). Fix: name the variable and the file that defines it (css_manager? another identity file), or permit a `.dark-mode` override.

**3. Major — F1's clear-history-button claim contradicts the code.** `.clear-history-button` is defined twice (`home.css:≈455-471` 20px/padding 5px 10px; `≈648-663` 24px/padding 0). The later rule wins, so the effective size is already 24px — the "measured now: … 20px" list is wrong, and F1 doesn't say which rule to edit. Editing the first (dead) rule changes nothing. Fix: delete the stale first rule and correct the measured-size list.

**4. Major — F3 silently breaks the 🌐 tooltip on touch.** The language icon is `<span class="language-icon help">` (`home.html:≈100-107`), not focusable, yet shares `.help:hover .tooltip` (`home.css:≈586`). Wrapping that rule in `@media (hover: hover)` and relying on `:focus-within` leaves the span unreachable by tap or keyboard on every touch device. Fix: `tabindex="0"` on the span (or exclude it) and record it in F3.

**5. Nit — F5's normalisation is overstated.** `toolkit.py:101` only strips `'` and maps ṁ→ṃ; no casefold. `lemma_clean` (`db/models.py:1308-1310`) is raw `lemma_1` minus the number. Scenario: query "Mettā" (NOCASE lookup matches) never equals `lemma_clean` "mettā" → no boost, silently. Fix: normalise both sides identically, or note the limit.

**6. Nit — F7 scroll timing unspecified.** `dpd.js:63-66` calls `window.openPanels([target])` before the hidden toggle; if app.js hydrates panels asynchronously, `scrollIntoView` right after un-hiding may fire before content grows. Fix: state whether panels are pre-rendered or scroll must wait for hydration.

**7. Nit — F8 self-contradiction.** `welcome.html:1` is the "Search for…" paragraph; F8 adds "a new first line" while saying "the existing first line … stays". Both can't be first. Test only checks presence (`test_startup_template.py:38`; spec cites :39), so nothing breaks. Fix: say "prepended before".

**8. Nit — F3 max-width vs `white-space: nowrap`.** `.tooltip` sets nowrap (`home.css:≈570-583`); a `max-width` on `.tooltip.velthuis` won't wrap anything. Fix: add `white-space: normal` if wrapping is intended.

**9. Nit — R3 narrowing without an Answer.** R3 asks for "order, risks" per fix; the spec lists fixes but states no explicit order or per-fix risks (only "ship all fixes in one deploy"). Add an order/risk line per fix or an Answer accepting the omission.

**R-line check:** R1 (Answer accepts workhorses), R2, R4–R9 all carried through; F8 honours the R9 Answer. Only R3 is narrowed without one (finding 9).

**Scope:** egm/brief.md, egm/gate1.md, egm/raw/, the 7 spec.ts files, app.js/home.js, css_manager.py unread (15-file cap); live-db facts (lookup keys, headword ids) and the F3 iOS assumption taken on trust.