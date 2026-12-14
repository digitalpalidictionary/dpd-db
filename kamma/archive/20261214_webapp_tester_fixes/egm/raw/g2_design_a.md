<!-- exit 0; model group/workhorses-no-claude -->

**Blocker — F3 makes the "?" help unreachable on iOS touch.** F3 states as fact "a tap on '?' focuses the button, so `:focus-within` shows the Velthuis help" (spec F3). WebKit does not reliably focus `<button>`s on tap, and the spec lists only the `hover:hover` part as an assumption. Once `.help:hover .tooltip` (home.css:597-599) is wrapped away on `hover:none` devices, the tooltip has no trigger at all on tom's iPhone: the two-tap bug becomes a zero-tap bug. Fix: verify on a real iPhone; if taps don't focus, toggle with real state (`<details>`, checkbox, or one click handler) instead of `:focus-within`.

**Major — F4 squeezes header icons below 24px at 320px, regressing F1.** `.top-controls` is a no-wrap flex row; today the ≤576px rule (home.css:479-485) gives `.tab-buttons` `min-width:0; overflow-x:auto`, so the strip scrolls and the 32px icons survive. `flex-wrap` inside `.tab-buttons` restores its min-content (widest tab ≈134px), so flex-shrink transfers the squeeze to `.header-controls`/`.panel-toggle-button` (width:32px, shrinkable) — icons land ~19-20px. The spec asserts "the header icons keep their place" without touching `.top-controls`. Fix: wrap `.top-controls` too, or pin `.header-controls` min-width; verify at 320px.

**Major — F5 silently fails for non-lowercase queries.** toolkit.py:101 only strips `'`, ṁ→ṃ and trims — no case-fold, no NFC; `lemma_clean` (models.py:1309) is raw db text. Typing "Metta": lookup matches via NOCASE, but `lemma_clean != q` is true for every row, so exact-first never fires and the tester bug persists with no error. The spec never checks whether `auto_translit_to_roman` lowercases. Fix: normalise both sides (casefold+NFC) or state the limitation.

**Major — F7 races the lazy-panel path.** dpd.js:63-65 calls `window.openPanels([target])` ("the webapp sends panel contents separately, app.js") before toggling `hidden`; an immediate `scrollIntoView` can run before panel content is inserted, scrolling to an empty box. Fix: scroll only after content exists (openPanels completion), or state why it's synchronous.

**Major — F7 `block:"nearest"` under-specifies tall sections.** An opened declension can exceed the pane; `nearest` guarantees only intersection (top sliver at pane bottom) — the very bug reported. The existing `nearest` use in dpd.js is for the small variants button. Fix: define oversized-target behaviour (e.g. `block:"start"` and its trade-off) and verify in both engines.

**Major — F2's premise is unverified.** "An existing CSS variable that differs between light and dark mode": home.css `:root` (home.css:33-36) holds fonts only, and identity/css/dpd.css (read whole, 740 lines) defines no colour variables or dark-mode variable overrides; even `--text-color` (`.panel-toggle-button`) has no visible source. Fix: name the variable, its definition file, and measure ≥3:1 on both backgrounds before promising "one rule only".

**Major — F1's blanket pill rule inflates the tiny play buttons.** `#dpd-tab a.dpd-button { min-height:24px }` (ID specificity) overrides `a.dpd-button.play.small`'s deliberate 1.1em (identity/css/dpd.css, `/* small play button */`), blowing up inline example-play buttons. Fix: exclude `.play.small` and justify the WCAG exception.

**Major — F3's tooltip fix doesn't work as written.** `.tooltip` sets `white-space: nowrap` (home.css, `/* .help */` area); `.tooltip.velthuis { max-width }` without `white-space: normal` clips, not wraps. The same hover-reveal pattern lives on for `[data-title]` tooltips (identity/css/dpd.css) on entry pills, footer and `/gd` — two-tap remains there, unaddressed.

**Nit — F1 contradicts the file on `.clear-history-button`.** Defined twice in home.css; the later block already sets 24px and wins, so the edit is a no-op and the 20px block is dead code.

**Nit — F4 defers design.** Wrapped second-row tabs inherit top-strip-only borders (`1px 1px 0 1px`) and radius; "must still look right" decides nothing. The 577-660px band overflows today with no rule and no plan.

**Nit — F9 overrules the handoff silently.** HANDOFF.md proposes keeping `traces/`+`tests/` committable; F9 ignores the whole folder, dropping the 7 regression tests from git.

**Nit — REPORT finding 5b ("grammar table cramped at 320px") is dropped with no reason**, violating the spec's own "drops the rest with a reason".