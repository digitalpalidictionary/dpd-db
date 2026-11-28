"""Golden-master tests for tools/docs_changelog_and_release_notes.py.

Fixtures are captured from real DB data against the current code and frozen in
test_docs_changelog_and_release_notes_fixtures.json. The data-summary methods are
exercised on lightweight stand-ins rebuilt from those fixtures, so a refactor that
silently changes any output string is caught here.
"""

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest
from db.models import DpdHeadword, DpdRoot
from github import RateLimitExceededException

import tools.docs_changelog_and_release_notes as changelog_module
from tools.docs_changelog_and_release_notes import ChangelogGenerator

FIXTURE_PATH = (
    Path(__file__).parent / "test_docs_changelog_and_release_notes_fixtures.json"
)
FIXTURES = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def _headword_stubs() -> list[DpdHeadword]:
    stubs: list[SimpleNamespace] = []
    for row in FIXTURES["headwords"]:
        data = dict(row)
        inflections = data.pop("_inflections_list")
        stub = SimpleNamespace(**data)
        stub.inflections_list = inflections
        stubs.append(stub)
    return cast(list[DpdHeadword], stubs)


def _root_stubs() -> list[DpdRoot]:
    return cast(list[DpdRoot], [SimpleNamespace(**row) for row in FIXTURES["roots"]])


def _new_words_stubs() -> list[DpdHeadword]:
    return cast(
        list[DpdHeadword],
        [SimpleNamespace(lemma_1=lemma) for lemma in FIXTURES["new_words_lemmas"]],
    )


def _gen() -> ChangelogGenerator:
    return object.__new__(ChangelogGenerator)


def test_format_number() -> None:
    for n, expected in FIXTURES["format_number"].items():
        assert ChangelogGenerator._format_number(int(n)) == expected


def test_get_dpd_size() -> None:
    gen = _gen()
    gen.dpd_db = _headword_stubs()
    gen.root_families = {}
    gen._get_dpd_size()
    assert gen.line_1_headwords == FIXTURES["expected"]["line_1_headwords"]
    assert (
        gen.line_5_cell_of_pali_data == FIXTURES["expected"]["line_5_cell_of_pali_data"]
    )
    assert gen.root_families == FIXTURES["expected"]["root_families"]


def test_get_root_size() -> None:
    gen = _gen()
    gen.roots_db = _root_stubs()
    gen.root_families = FIXTURES["expected"]["root_families"]
    gen._get_root_size()
    assert gen.line_2_roots == FIXTURES["expected"]["line_2_roots"]


def test_get_deconstructor_size() -> None:
    gen = _gen()
    gen.deconstructor_db = [None] * FIXTURES["deconstructor_count"]
    gen._get_deconstructor_size()
    assert gen.line_3_deconstructor == FIXTURES["expected"]["line_3_deconstructor"]


def test_get_inflection_size() -> None:
    gen = _gen()
    gen.dpd_db = _headword_stubs()
    gen._get_inflection_size()
    assert gen.line_4_inflections == FIXTURES["expected"]["line_4_inflections"]


def test_get_root_data() -> None:
    gen = _gen()
    gen.roots_db = _root_stubs()
    gen._get_root_data()
    assert (
        gen.line_6_cells_of_root_data
        == FIXTURES["expected"]["line_6_cells_of_root_data"]
    )


def test_get_new_words() -> None:
    gen = _gen()
    gen.new_words_db = _new_words_stubs()
    gen._get_new_words()
    assert gen.new_words == FIXTURES["expected"]["new_words"]


def test_get_new_words_empty() -> None:
    gen = _gen()
    gen.new_words_db = []
    gen._get_new_words()
    assert gen.new_words == FIXTURES["expected"]["new_words_empty"]


# --- GitHub issues list -----------------------------------------------------
#
# #290 was closed by moving it to Discussions. GitHub reports that as
# state_reason "completed", so the old filter listed it as finished work.

SINCE = datetime(2026, 10, 26, 7, 21, 47, tzinfo=UTC)


def _fake_github(issues: list[SimpleNamespace]) -> type:
    """A stand-in for github.Github serving one repo, release and issue list."""

    class FakeGithub:
        def get_repo(self, name: str) -> SimpleNamespace:
            assert name == "digitalpalidictionary/dpd-db"
            release = SimpleNamespace(published_at=SINCE)
            return SimpleNamespace(
                get_releases=lambda: [release],
                get_issues=lambda **kwargs: issues,
            )

    return FakeGithub


def _issue(
    number: int,
    *,
    reason: str = "completed",
    is_pr: bool = False,
    timeline: list[str] | None = None,
    timeline_error: Exception | None = None,
) -> SimpleNamespace:
    kind = "pull" if is_pr else "issues"
    issue = SimpleNamespace(
        number=number,
        title=f"issue {number}",
        html_url=f"https://github.com/digitalpalidictionary/dpd-db/{kind}/{number}",
        closed_at=SINCE + timedelta(days=1),
        state_reason=reason,
        get_timeline=lambda: [
            SimpleNamespace(event=event) for event in (timeline or [])
        ],
    )
    if timeline_error is not None:
        issue.get_timeline = _raise(timeline_error)
    return issue


def _raise(error: Exception) -> Callable[[], object]:
    def inner() -> object:
        raise error

    return inner


def test_github_issues_skip_moved_to_discussion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Closed-as-completed issues are listed unless moved to Discussions."""
    monkeypatch.setattr(
        changelog_module,
        "Github",
        _fake_github(
            [
                _issue(277),
                _issue(290, timeline=["labeled", "converted_to_discussion"]),
                _issue(293, timeline=["labeled", "closed"]),
            ]
        ),
    )
    gen = _gen()
    gen._get_github_issues_list()

    assert gen.github_issues.splitlines() == [
        "- [#277 issue 277](https://github.com/digitalpalidictionary/dpd-db/issues/277)",
        "- [#293 issue 293](https://github.com/digitalpalidictionary/dpd-db/issues/293)",
    ]


def test_github_issues_skip_other_non_work(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """PRs, not-planned closures and older issues are still left out."""
    monkeypatch.setattr(
        changelog_module,
        "Github",
        _fake_github(
            [
                _issue(280, is_pr=True),
                _issue(281, reason="not_planned"),
                _issue(282, reason="duplicate"),
            ]
        ),
    )
    gen = _gen()
    gen._get_github_issues_list()

    assert gen.github_issues == ""


def test_github_issues_sorted_by_number(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        changelog_module, "Github", _fake_github([_issue(305), _issue(299)])
    )
    gen = _gen()
    gen._get_github_issues_list()

    assert [line.split(" ")[1] for line in gen.github_issues.splitlines()] == [
        "[#299",
        "[#305",
    ]


def test_github_issues_kept_when_timeline_unreadable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A rate-limited timeline must not empty the list or drop one issue."""
    monkeypatch.setattr(
        changelog_module,
        "Github",
        _fake_github(
            [
                _issue(294, timeline_error=RateLimitExceededException(403, "rate")),
                _issue(295),
            ]
        ),
    )
    gen = _gen()
    gen._get_github_issues_list()

    assert [line.split(" ")[1] for line in gen.github_issues.splitlines()] == [
        "[#294",
        "[#295",
    ]
