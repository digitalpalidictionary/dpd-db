# Replay before and after (local server, 2026-12-14)

- `nadia-search-and-read-entry`: s8-targetSize-6 and s8-targetSize-8 went from "known bug" to "bug fixed".
- `arjun-search-metta-inflected`: s4-targetSize-1 went from "known bug" to "bug fixed" (3 of 3 reruns; the full run timed out on a local WebKit dropdown flake that also hit the baseline).
- `tom-find-contact-docs`: baseline "known bug" on s10-targetSize-2; now stops at s2 because the envelope link is named "Email updates" (expected, F3). The footer link size it checked is measured in `measure/phase4-final/measure.json` (footer links 24px).
- `tom-lookup-metta`: stops at s3 at baseline and after (local WebKit dropdown). Not compared.
- The ranking check named in the plan did not show as a "known bug" at baseline, so nothing to compare.
- Unchanged: `arjun-search-metta`, `nadia-inflected-form-lookup`, `tom-open-feedback` pass before and after.
