"""Translate the fixed interface text of the GoldenDict templates and scripts.

The wordings come from `labels` and `phrases` in each language's settings.json, and
are matched however the text is wrapped. tests/exporter/goldendict/
test_ui_translations.py fails if a wording is no longer found in the templates."""

import re
from functools import lru_cache
from pathlib import Path

from jinja2 import Environment, FunctionLoader

from exporter.jinja2_env import get_jinja2_env
from tools.dictionary_translator import Translator, load_language

TEMPLATES_DIR = "exporter/goldendict/templates"


def translate_inflection_heading(html: str, lang: str) -> str:
    """Translate the heading stored at the top of `inflections_html`, e.g.
    `<b>citta</b> is <b>a nt</b> declension (like <b>rūpa</b>)`."""
    words = load_language(lang).inflection_words
    return re.sub(
        r"</b> is <b>(.*?)</b> (declension|conjugation) \((like|irregular)\b",
        lambda m: f"</b> {words['is']} {words[m[2]]} <b>{m[1]}</b> ({words[m[3]]}",
        html,
        count=1,
    )


def _flexible(text: str) -> str:
    """A pattern matching `text` however its words are wrapped or indented."""
    return r"\s+".join(re.escape(word) for word in text.split())


@lru_cache(maxsize=None)
def _patterns(lang: str) -> list[tuple[re.Pattern[str], str]]:
    language = load_language(lang)
    # Longest phrase first, so a short one never breaks up a longer one.
    phrases = sorted(language.phrases.items(), key=lambda x: len(x[0]), reverse=True)
    patterns = [
        (re.compile(_flexible(english), re.IGNORECASE), translation)
        for english, translation in phrases
    ]
    patterns += [
        (re.compile(rf"(?<=[>}}])(\s*){_flexible(english)}(\s*)(?=[<{{])"), translation)
        for english, translation in language.labels.items()
    ]
    return patterns


def translate_ui(source: str, lang: str) -> str:
    """Translate the interface text in a template, script or piece of html."""
    for pattern, translation in _patterns(lang):

        def replace(match: re.Match[str], text: str = translation) -> str:
            before, after = match.groups() if match.groups() else ("", "")
            return f"{before}{text}{after}"

        source = pattern.sub(replace, source)
    return source


def make_jinja_env(translator: Translator | None = None) -> Environment:
    """The GoldenDict template environment, translated if asked."""
    env = get_jinja2_env(TEMPLATES_DIR)
    if translator:
        lang = translator.language.code
        env.loader = FunctionLoader(
            lambda name: translate_ui(
                (Path(TEMPLATES_DIR) / name).read_text(encoding="utf-8"), lang
            )
        )
    return env
