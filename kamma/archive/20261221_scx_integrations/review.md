# Review: scx_integrations

Verdict: ready, with the gaps below.

Covered
- Both pages: every claim traced to the maker's two files. 21 links return 200.
- SC Now link: right URL on 4 real rows; None when sc_code is empty.
- ruff and pyright clean on `db/models.py` and the goldendict test; `dart analyze` clean on the Android app and ePitaka files.
- Docs build passes; both pages seen in a browser in light mode.

Not covered
- Dark mode not looked at. `just typecheck` not run.
- One webapp test fails alone (a time-budget test, unrelated to sutta links). Not checked against a clean checkout.
- The new row was not seen in a rendered webapp or GoldenDict page; only the model value was checked. The templates copy the SC Express row.
- Android app and ePitaka are uncommitted edits in their own repos.
