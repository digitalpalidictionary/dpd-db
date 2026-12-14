<!-- exit 0; model group/workhorses-no-claude -->

## Restatement (naive reader)

Three AI testers drove dpdict.net and left findings + 7 replay tests. This thread fixes what code confirms: F1 tap targets ≥24px (webapp-only CSS, never the identity stylesheet), F2 one `:focus-visible` ring, F3 tooltips under `@media (hover: hover)` + named envelope tab, F4 wrap tab strip at ≤576px, F5 exact-form-first ranking in `make_dpd_html`, F6 hide the duplicate "►" link from a11y in 11 templates, F7 scroll opened sections into view, F8 add site description to the empty page, F9 gitignore the tester folder. Dropped findings have reasons; owner tests live; no forms submitted.

## Findings

**Major — spec contradicts its own gate record.** `spec.md` "Review record": "28 deduplicated findings: 23 accepted, 4 rejected, 1 escalated". `egm/gate1.md` "## Counts": 29 findings, 24 accepted. The spec's numbers are stale; the missing finding is #29.

**Major — accepted gate-1 finding #29 never made it into the spec.** `gate1.md` #29: `tests/exporter/webapp/test_deep_link_pending.py:71` requires the first `@media (max-width: 750px)` block to come before `html.search-pending` in home.css; disposition says "spec constraints". The spec's Constraints section has no such line, and "How we'll know it's done" never checks it. Failure: an implementer inserting the F1/F2 rules in the wrong spot breaks the suite for an unstated reason. Fix: add the ordering constraint (or name the test).

**Major — F2's key premise is unverified and likely false.** Spec: use "an existing CSS variable that differs between light and dark mode" in one rule. Everything I read swaps *usages*, not variable values: `home.css:86-96` (`html.dark-mode body` paints with `var(--dark)`), and `identity/css/dpd.css` (whole file read, 740 lines) defines no `:root` and no dark-mode variable redefinitions — `.dark-mode .error` hardcodes a literal. If no mode-differing variable exists, "one rule only", "existing variable" and "3:1 on both backgrounds" cannot all hold. Fix: name the variable, or authorize adding one with two mode values.

**Major — F5 silently fails for non-lowercase queries.** `toolkit.py:100` normalizes only apostrophes/ṁ/whitespace; lookup matches case-insensitively (`toolkit.py:119-120` NOCASE), but the proposed `i.lemma_clean != q` is case-sensitive. "Metta" returns rows with no exact-first boost — degraded, undocumented. Fix: casefold both sides, or state the lowercase-input contract.

**Nit — F1's one rule hits unintended buttons.** `#dpd-tab a.dpd-button` also matches `a.dpd-button.play.small` (`identity/css/dpd.css:527-541`, fixed 1.1em) and `.close`; the spec never says whether audio pills may grow to 24px.

**Nit — F9 diverges from the handoff silently.** `HANDOFF.md` suggests keeping `traces/` and `tests/` committable; F9 ignores the whole folder without a recorded reason. Gate-2 replays depend on those files staying on disk.

**Nit — R3 deliverables incomplete in the spec.** R3 asks for "the order, risks"; the spec carries files-per-fix and verification, but ordering appears only as "F1 and F4 ship together" (risks live in the assumptions list). Presumably `plan.md` holds the rest — the spec should say so.

**Nit — evidence drift.** Normalization is `toolkit.py:100` (spec says :101); the sort is ~:149-152 (spec and gate1 say :152-155). `egm/` resolves only thread-relative; the Overview uses `<repo root>` for the tester artifacts, inviting the wrong base (I first looked at repo root).

## Request-line audit

R1–R9 all carried; changes (F8 dropping the contact link) sit under an explicit Answer (R9) ✓. R1's answer is honoured in the Review record ✓.

Verified sound: F3's `target="_blank"` envelope (`home.html:107`), F5's `lemma_clean` semantics (`db/models.py:1309`), F6's two-link rows (`dpd_summary.html`) with the 11-file count cross-checked by gate1, F7's handler (`dpd.js:58-106`), F8's `site.description` as a template global (`main.py:169-171`, `site_facts.py:19-22`) and the positional-safety of `test_startup_template.py:39`.