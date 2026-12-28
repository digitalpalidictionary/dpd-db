"""Tests for scripts/build/translate_dictionary.py. No AI requests are made."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from scripts.build import translate_dictionary
from scripts.build.translate_dictionary import (
    BatchResult,
    Item,
    is_valid,
    make_batches,
    parse_reply,
)

BATCH = [
    Item("king", "rājan, masc"),
    Item("Aṅguttara Nikāya 6.72 (AN6.72)", "balasutta, nt"),
    Item("by us", "no, pron"),
]


def test_parse_reply_matches_by_number_not_position() -> None:
    reply = "3\tbởi chúng tôi\nsome chatter\n1\tvua\n9\tngoài phạm vi"
    assert parse_reply(reply, BATCH) == {"king": "vua", "by us": "bởi chúng tôi"}


def test_parse_reply_drops_changed_reference() -> None:
    assert parse_reply("2\tTăng Chi Bộ Kinh 6.27 (AN6.27)", BATCH) == {}


@pytest.mark.parametrize(
    ("english", "translation", "valid"),
    [
        ("king", "vua", True),
        ("king", "", False),
        ("king", "masc\tvua", False),
        ("king", "vua ⟦rājan, masc⟧", False),
        ("two (2)", "hai (2)", True),
        ("two (2)", "hai", False),
        ("1st person", "ngôi thứ nhất", True),
        ("13th", "thứ mười ba", True),
    ],
)
def test_is_valid(english: str, translation: str, valid: bool) -> None:
    assert is_valid(Item(english, ""), translation) is valid


@pytest.mark.parametrize(
    ("english", "translation", "valid"),
    [
        ("the 4 foundations", "Tứ niệm xứ", True),
        ("see <i>x</i>", "xem <i>x</i>", True),
        ("see <i>x</i>", "xem x", False),
        ("one\ntwo", "một\nhai", True),
        ("one\ntwo", "một hai", False),
        ("verse (TH2.11)", "kệ (TH2.12)", False),
    ],
)
def test_is_valid_prose(english: str, translation: str, valid: bool) -> None:
    assert is_valid(Item(english, "", is_gloss=False), translation) is valid


def test_line_breaks_survive_the_reply() -> None:
    batch = [Item("one\ntwo", "note", is_gloss=False)]
    assert parse_reply("1\tmột ⏎ hai", batch) == {"one\ntwo": "một\nhai"}


def test_make_batches_splits_by_count_and_length() -> None:
    short = [Item(str(n), "") for n in range(5)]
    long = [Item("x" * 5000, ""), Item("y" * 5000, "")]
    assert [len(b) for b in make_batches(short + long, 3)] == [3, 3, 1]


def test_repeated_failures_stop_the_run_and_keep_finished_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A usage limit fails every batch. The run must exit, not hang."""
    items = [Item(f"text {n}", "") for n in range(200)]
    path = tmp_path / "dictionary.tsv"

    def fake_batch(batch: list[Item], *_: object) -> BatchResult:
        if batch[0].english == "text 0":
            return BatchResult({"text 0": "một"}, 0.0)
        return BatchResult({}, 0.0, "limit")

    module = translate_dictionary
    monkeypatch.setattr(module, "collect_items", lambda *_: items)
    monkeypatch.setattr(module, "translate_batch", fake_batch)
    monkeypatch.setattr(module, "get_db_session", MagicMock())
    monkeypatch.setattr(module, "dictionary_path", lambda _: path)
    monkeypatch.setattr(module.shutil, "which", lambda _: "claude")
    monkeypatch.setattr("sys.argv", ["x", "--lang", "vi", "--batch-size", "1"])

    with pytest.raises(SystemExit):
        module.main()
    assert translate_dictionary.load_translations(path) == {"text 0": "một"}
