"""Translate the English parts of DPD at export time.

Everything specific to a language lives in `shared_data/translations/<lang>/`, and
adding a language means adding a folder: see the README there. The database text
is in `dictionary.tsv`, keyed by the exact English text. Editing an English text therefore makes its translation stale
automatically: the key no longer matches and the exporter falls back to English
until the new text is translated. `dpd.db` is never modified.

Written by scripts/build/translate_dictionary.py, read by exporter/goldendict."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from db.models import DpdHeadword, DpdRoot
from tools.meaning_construction import make_meaning_combo
from tools.paths import ProjectPaths

HEADER = "english\ttranslation"

# The columns of each table that hold English prose and reach the reader.
SUTTA_FIELDS = (
    "sc_eng_sutta",
    "sc_blurb",
    "dv_main_theme",
    "dv_subtopic",
    "dv_summary",
    "dv_key_excerpt1",
    "dv_key_excerpt2",
    "dv_similes",
    "dv_stage",
    "dv_training",
    "dv_aspect",
    "dv_teacher",
    "dv_audience",
    "dv_method",
    "dv_length",
    "dv_prominence",
)
ROOT_FIELDS = (
    "root_meaning",
    "sanskrit_root_meaning",
    "dhatupatha_english",
    "dhatumanjusa_english",
    "dhatumala_english",
    "panini_english",
    "note",
)


TRANSLATIONS_DIR = ProjectPaths().translations_dir


@dataclass(frozen=True)
class Language:
    """The contents of `settings.json`, plus the language code."""

    code: str
    bookname: str
    description: str
    literally: str
    # English connecting words inside the otherwise Pāḷi grammar line
    grammar_words: dict[str, str]
    # Words in the heading above an inflection table
    inflection_words: dict[str, str]
    # Whole pieces of interface text between two html tags, such as a button
    labels: dict[str, str]
    # Distinctive interface wordings, replaced wherever they occur
    phrases: dict[str, str]


def available_languages() -> list[str]:
    """The code of every language that has a folder."""
    return sorted(p.parent.name for p in TRANSLATIONS_DIR.glob("*/settings.json"))


def dictionary_path(lang: str) -> Path:
    return TRANSLATIONS_DIR / lang / "dictionary.tsv"


@lru_cache(maxsize=None)
def load_language(lang: str) -> Language:
    path = TRANSLATIONS_DIR / lang / "settings.json"
    return Language(code=lang, **json.loads(path.read_text(encoding="utf-8")))


def load_prompt(lang: str) -> str:
    """The instructions sent to the AI with every batch."""
    path = TRANSLATIONS_DIR / lang / "prompt.txt"
    return path.read_text(encoding="utf-8").strip()


def _escape(text: str) -> str:
    return text.replace("\n", "\\n").replace("\t", "\\t")


def _unescape(text: str) -> str:
    return text.replace("\\n", "\n").replace("\\t", "\t")


def load_translations(path: Path) -> dict[str, str]:
    """Read english → translation. Later lines win, so a file that was still
    being appended to when a run stopped is safe to load."""
    translations: dict[str, str] = {}
    if not path.exists():
        return translations
    for line in path.read_text(encoding="utf-8").split("\n"):
        english, tab, translation = line.partition("\t")
        if tab and translation and line != HEADER:
            translations[_unescape(english)] = _unescape(translation)
    return translations


def format_line(english: str, translation: str) -> str:
    return f"{_escape(english)}\t{_escape(translation)}\n"


def save_translations(path: Path, translations: dict[str, str]) -> None:
    """Write the whole file in sorted order, replacing it atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(".tmp")
    with temp_path.open("w", encoding="utf-8") as file:
        file.write(f"{HEADER}\n")
        for english, translation in sorted(translations.items()):
            file.write(format_line(english, translation))
    temp_path.replace(path)


class TranslatedView:
    """Read-only view over a database row that translates the named columns,
    without mutating the tracked ORM object. Everything else is delegated."""

    _obj: object
    _fields: tuple[str, ...]
    _translate: Callable[[str], str]

    def __init__(
        self, obj: object, fields: tuple[str, ...], translate: Callable[[str], str]
    ) -> None:
        object.__setattr__(self, "_obj", obj)
        object.__setattr__(self, "_fields", fields)
        object.__setattr__(self, "_translate", translate)

    def __getattr__(self, name: str) -> Any:
        value = getattr(self._obj, name)
        if name in self._fields and isinstance(value, str):
            return self._translate(value)
        return value


@dataclass(frozen=True)
class Translator:
    """Every lookup returns the English unchanged when no translation exists."""

    language: Language
    translations: dict[str, str]

    def text(self, english: str) -> str:
        return self.translations.get(english, english)

    def meaning_html(self, i: DpdHeadword) -> str:
        """The counterpart of `make_meaning_combo_html`."""
        html = self.text(i.meaning_1 or i.meaning_2)
        if i.meaning_1:
            html = f"<b>{html}</b>"
        return html + self._literal(i)

    def meaning_combo(self, i: DpdHeadword) -> str:
        """The counterpart of `make_meaning_combo`, as used in family tables."""
        if i.meaning_1:
            return self.text(i.meaning_1) + self._literal(i)
        return self.text(i.meaning_2)

    def _literal(self, i: DpdHeadword) -> str:
        if not i.meaning_lit:
            return ""
        return f"; {self.language.literally} {self.text(i.meaning_lit)}"

    def grammar(self, line: str) -> str:
        for english, translation in self.language.grammar_words.items():
            line = re.sub(rf"\b{english}\b", translation, line)
        return line

    def sutta(self, su: object) -> Any:
        return TranslatedView(su, SUTTA_FIELDS, self.text) if su else su

    def root(self, rt: object) -> Any:
        return TranslatedView(rt, ROOT_FIELDS, self.text) if rt else rt

    def root_info(self, r: DpdRoot) -> str:
        """`root_info` is stored as finished html, with each English gloss in
        round brackets and the note in a cell of its own."""
        html = r.root_info
        for field in ROOT_FIELDS:
            english = getattr(r, field)
            if not english:
                continue
            before, after = ("<td>", "</td>") if field == "note" else ("(", ")")
            html = html.replace(
                f"{before}{english}{after}", f"{before}{self.text(english)}{after}"
            )
        return html

    def family_js(self, source: str, combos: dict[str, str]) -> str:
        """Translate one `var family_x_json = {...}` file. `combos` maps the
        English `meaning_combo` of every headword to its translation."""
        start = source.index("{")
        families = json.loads(source[start:])
        for name, family in families.items():
            for row in family["data"]:
                row[2] = combos.get(row[2], row[2])
            if "root_meaning" in family:
                family["root_meaning"] = self.text(family["root_meaning"])
            if name in self.translations:
                family["name"] = self.translations[name]
        return source[:start] + json.dumps(families, ensure_ascii=False, indent=1)

    def meaning_combos(self, headwords: list[DpdHeadword]) -> dict[str, str]:
        return {make_meaning_combo(i): self.meaning_combo(i) for i in headwords}
