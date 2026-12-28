"""Tests for tools/dictionary_translator.py."""

import json
from pathlib import Path

import pytest

from db.models import DpdHeadword, DpdRoot, SuttaInfo
from tools.dictionary_translator import (
    HEADER,
    Translator,
    available_languages,
    format_line,
    load_language,
    load_prompt,
    load_translations,
    save_translations,
)

TRANSLATIONS = {
    "king": "vua",
    "earth lord": "chúa đất",
    "go": "đi",
    "going": "sự đi",
    "line one\nline two": "dòng một\ndòng hai",
}
TRANSLATOR = Translator(load_language("vi"), TRANSLATIONS)


@pytest.mark.parametrize(
    ("meaning_1", "meaning_2", "meaning_lit", "html", "combo"),
    [
        ("king", "", "", "<b>vua</b>", "vua"),
        (
            "king",
            "ruler",
            "earth lord",
            "<b>vua</b>; nghĩa đen: chúa đất",
            "vua; nghĩa đen: chúa đất",
        ),
        # make_meaning_combo leaves the literal meaning off meaning_2
        ("", "king", "earth lord", "vua; nghĩa đen: chúa đất", "vua"),
        ("not yet done", "", "", "<b>not yet done</b>", "not yet done"),
    ],
)
def test_meanings(
    meaning_1: str, meaning_2: str, meaning_lit: str, html: str, combo: str
) -> None:
    i = DpdHeadword(meaning_1=meaning_1, meaning_2=meaning_2, meaning_lit=meaning_lit)
    assert TRANSLATOR.meaning_html(i) == html
    assert TRANSLATOR.meaning_combo(i) == combo


def test_grammar_replaces_whole_words_only() -> None:
    assert TRANSLATOR.grammar("pp of gacchati, from offa") == (
        "pp của gacchati, từ offa"
    )


def test_views_translate_named_columns_without_touching_the_row() -> None:
    su = SuttaInfo(sc_eng_sutta="king", dpd_sutta="king")
    view = TRANSLATOR.sutta(su)
    assert view.sc_eng_sutta == "vua"
    assert view.dpd_sutta == "king"
    assert su.sc_eng_sutta == "king"
    assert TRANSLATOR.sutta(None) is None


def test_root_info_translates_only_the_glosses() -> None:
    r = DpdRoot(
        root_meaning="go",
        dhatupatha_english="going",
        note="king",
        root_info="<td>√gam + a (go)</td><td>gamu (going) #1</td><td>king</td>",
    )
    assert TRANSLATOR.root_info(r) == (
        "<td>√gam + a (đi)</td><td>gamu (sự đi) #1</td><td>vua</td>"
    )


def test_family_js() -> None:
    families = {
        "king": {
            "root_meaning": "go",
            "data": [["rāja", "masc", "king; lit. x", "✔"], ["a", "adj", "?", "✘"]],
        }
    }
    source = f"var family_set_json = {json.dumps(families)}"
    result = TRANSLATOR.family_js(source, {"king; lit. x": "vua; nghĩa đen: x"})
    assert result.startswith("var family_set_json = {")
    family = json.loads(result.partition(" = ")[2])["king"]
    assert [row[2] for row in family["data"]] == ["vua; nghĩa đen: x", "?"]
    assert family["root_meaning"] == "đi"
    assert family["name"] == "vua"


def test_save_is_sorted_and_round_trips(tmp_path: Path) -> None:
    path = tmp_path / "new" / "vi.tsv"
    save_translations(path, TRANSLATIONS)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert lines[1:] == sorted(lines[1:])
    assert len(lines) == len(TRANSLATIONS) + 1
    assert load_translations(path) == TRANSLATIONS


def test_load_survives_an_interrupted_append(tmp_path: Path) -> None:
    path = tmp_path / "vi.tsv"
    lines = format_line("king", "cũ") + format_line("king", "vua")
    path.write_text(f"{HEADER}\n{lines}earth lo", encoding="utf-8")
    assert load_translations(path) == {"king": "vua"}


def test_load_missing_file(tmp_path: Path) -> None:
    assert load_translations(tmp_path / "vi.tsv") == {}


@pytest.mark.parametrize("lang", available_languages())
def test_every_language_folder_is_complete(lang: str) -> None:
    language = load_language(lang)
    assert language.bookname and language.description and language.literally
    assert set(language.grammar_words) == {"of", "from"}
    assert set(language.inflection_words) == {
        "is",
        "declension",
        "conjugation",
        "like",
        "irregular",
    }
    assert "⟦" in load_prompt(lang) and "⏎" in load_prompt(lang)
