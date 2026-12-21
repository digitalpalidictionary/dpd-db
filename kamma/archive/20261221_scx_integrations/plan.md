# Plan: add SuttaCentral Express and SuttaCentral Now

## Phase 1: Facts and links

- [x] Check every link the pages will use returns 200 (use `--limit-rate`)
  → verify: a status list with no non-200 entry, or each exception named.
- [x] Spot-check three `.now` sutta URLs (DN, SN, a Khuddaka code)
  → verify: each returns 200.

## Phase 2: Docs pages

- [x] Copy the pictures from the email into `docs/pics/sutta_central_express/`
  as `main-view`, `lookup`, `turn-on`, each `-light` and `-dark`
  → verify: 6 files exist.
- [x] Write `docs/integrations/sutta_central_express.md`
  → verify: every sentence traces to the spec's fact list.
- [x] Write `docs/integrations/sutta_central_now.md`
  → verify: same.
- [x] Add both to the `mkdocs.yaml` nav, `README.md` and `newsletter/useful_links.md`
  → verify: `grep -n -i "sutta central\|suttacentral" ...` shows alphabetical position.

## Phase 3: Sutta links (R2)

- [x] Add `sc_now_link` to the sutta info model in `db/models.py`
  → verify: one DN, one SN and one Khuddaka row give the expected URL.
- [x] Add the "SC Now" row to the webapp and GoldenDict templates, and to
  `docs/features/sutta_info.md`
  → verify: rendered output of a sutta word holds the row.
- [x] Update the test that builds a fake sutta info object (only the GoldenDict test has one)
  → verify: both test files pass.
- [x] Add `scNowLink` and its row to the Android app and to ePitaka
  → verify: `dart analyze` clean on the touched files.

## Phase 4: Review

- [x] Lint, format, pyright on the touched Python files; run the related tests
- [x] `just typecheck` (0 errors)
- [x] Docs build, then look at both pages in light and dark mode (both looked at)
- [x] Privacy scan of every touched file

## Notes

- Phase 1: 21 links returned 200, including `.now` URLs for MN 1, DN 22, SN 12.2 and Snp 1.1.
- Spec change: README order is alphabetical, so the two lines sit after "Sutta Central", not before it. Newsletter: Express in Apps, Now in Websites before Voice.
- SC Express already existed in the db model, both templates, the Android app and ePitaka. Only SC Now was added.
- `++v++` key markup is not enabled in this docs build. The pages use bold **V** and **D**.
- `sc_now_link` checked on 4 real rows and one row with no sc_code (gives None).
- Tests: 617 passed, 1 failed. `test_the_most_filters_allowed_run_within_the_budget` fails alone too. It runs headword filters against the live db and gets an error inside its time budget. It never reads sutta links. Not checked against a clean checkout.
- `dart analyze` clean on the four touched Dart files. `just typecheck`: 0 errors.
- Docs build ran (one old README warning). Both pages looked at in light and dark mode.
- Review by omp powerhouses (served by glm-5.4), omp freebees (muse-ember-1.1-free) and opencode (glm-5.4). Real findings fixed: no test guarded the link (added model, GoldenDict, webapp and Dart tests; reverting the model property fails 3 tests); Express "any link" and "every Pāḷi word" overstated; Now "Which DPD" and no-JavaScript step unclear; broken list sentence; newsletter lacked an Express web link; a pyright error in the touched test file. Not real: the "unsupported sentences" — all trace to the maker's files, now listed in the spec.
- The failing webapp budget test failed again with the same result and is not checked against a clean checkout. ePitaka has no sutta info test file, so it got no Dart test.
- Privacy scan: only the two public product contact addresses from the maker's files.

