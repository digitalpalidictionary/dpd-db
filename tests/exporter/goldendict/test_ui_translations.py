"""Tests for exporter/goldendict/ui_translations.py."""

import re
from pathlib import Path

import pytest

from db.families import root_info
from exporter.goldendict.ui_translations import (
    _flexible,
    make_jinja_env,
    translate_inflection_heading,
    translate_ui,
)
from tools.dictionary_translator import Translator, available_languages, load_language

SOURCES = [
    *Path("exporter/goldendict/templates").glob("*.jinja"),
    *Path("exporter/goldendict/javascript").glob("*_template.js"),
    Path("exporter/goldendict/javascript/main.js"),
    Path(str(root_info.__file__)),
    Path("db/families/root_matrix.py"),
]
ALL_TEXT = "\n".join(p.read_text(encoding="utf-8") for p in SOURCES)


@pytest.mark.parametrize("lang", available_languages())
def test_every_wording_still_exists_in_the_sources(lang: str) -> None:
    language = load_language(lang)
    wordings = [*language.labels, *language.phrases]
    missing = [
        w for w in wordings if not re.search(_flexible(w), ALL_TEXT, re.IGNORECASE)
    ]
    assert missing == []


def test_labels_match_whole_text_nodes_only() -> None:
    source = '<th>\n  Root\n</th><a data-target="set_x">set</a><p>set of Root</p>'
    assert translate_ui(source, "vi") == (
        '<th>\n  Ngữ căn\n</th><a data-target="set_x">nhóm</a><p>set of Root</p>'
    )


@pytest.mark.parametrize(
    ("english", "vietnamese"),
    [
        (
            "<b>x</b> is <b>a nt</b> declension (like <b>citta</b>)",
            "<b>x</b> theo biến cách <b>a nt</b> (giống như <b>citta</b>)",
        ),
        (
            "<b>x</b> is <b>ati pr</b> conjugation (irregular)",
            "<b>x</b> theo cách chia <b>ati pr</b> (bất quy tắc)",
        ),
    ],
)
def test_translate_inflection_heading(english: str, vietnamese: str) -> None:
    assert translate_inflection_heading(english, "vi") == vietnamese


def test_wrapped_phrase() -> None:
    assert (
        "từ điển"
        in translate_ui(
            "Is some word missing from\n        the dictionary?", "vi"
        ).lower()
    )


def test_loading_placeholders_stay_as_main_js_expects() -> None:
    env = make_jinja_env(Translator(load_language("vi"), {}))
    assert env.loader
    source, _, _ = env.loader.get_source(env, "dpd_headword.jinja")
    assert "frequency loading..." in source
    assert ">\n" in source and "ngữ pháp</a>" in source


@pytest.mark.parametrize("path", SOURCES, ids=lambda p: p.name)
def test_code_and_links_are_untouched(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    translated = translate_ui(source, "vi")
    for pattern in (
        r"\{%.*?%\}",
        r"\{\{.*?\}\}",
        r'href="[^"]*"',
        r'data-target="[^"]*"',
    ):
        assert re.findall(pattern, source) == re.findall(pattern, translated)
