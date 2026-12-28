"""Compile HTML data for variants and spelling mistakes."""

import csv

from jinja2 import Environment
from minify_html import minify

from tools.dictionary_translator import Translator
from tools.goldendict_exporter import DictEntry
from tools.niggahitas import add_niggahitas
from tools.paths import ProjectPaths
from tools.printer import printer as pr
from tools.utils import (
    RenderedSizes,
    default_rendered_sizes,
    extract_body,
    squash_whitespaces,
    sum_rendered_sizes,
)
from exporter.goldendict.ui_translations import make_jinja_env
from exporter.goldendict.data_classes import SeeData, SpellingData, VariantData


def generate_variant_spelling_html(
    pth: ProjectPaths,
    translator: Translator | None = None,
) -> tuple[list[DictEntry], RenderedSizes]:
    """Generate html for see entries, variant readings and spelling corrections."""

    pr.green_tmr("generating variants html")

    rendered_sizes: list[RenderedSizes] = []

    jinja_env = make_jinja_env(translator)

    see_dict = test_and_make_see_dict(pth)
    variant_dict = test_and_make_variant_dict(pth)
    spelling_dict = test_and_make_spelling_dict(pth)

    see_data_list, sizes = generate_see_data_list(see_dict, jinja_env)
    rendered_sizes.append(sizes)

    variant_data_list, sizes = generate_variant_data_list(variant_dict, jinja_env)
    rendered_sizes.append(sizes)

    spelling_data_list, sizes = generate_spelling_data_list(spelling_dict, jinja_env)
    rendered_sizes.append(sizes)

    variant_spelling_data_list = see_data_list + variant_data_list + spelling_data_list

    pr.yes(len(variant_spelling_data_list))
    return variant_spelling_data_list, sum_rendered_sizes(rendered_sizes)


def test_and_make_see_dict(pth: ProjectPaths) -> dict[str, str]:
    see_dict: dict[str, str] = {}

    with pth.see_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")

        for row in reader:
            see = row["see"]
            headword = row["headword"]

            # test if see equals headword
            if see == headword:
                pr.red(f"ERROR: see==headword! {see}: {headword}")
                continue

            # test if see occurs twice
            if see in see_dict:
                pr.red(f"ERROR: dupes! {see}")
                continue

            # all ok then add
            see_dict[see] = headword

    return see_dict


def generate_see_data_list(
    see_dict: dict[str, str],
    jinja_env: Environment,
) -> tuple[list[DictEntry], RenderedSizes]:
    size_dict = default_rendered_sizes()

    template = jinja_env.get_template("dpd_see.jinja")

    see_data_list: list[DictEntry] = []

    # The plain header has no per-entry variables — render it once.
    header_squashed = squash_whitespaces(SeeData("", "", jinja_env).header)

    for see, headword in see_dict.items():
        html_rendered = template.render(
            d={"header": "", "see": see, "headword": headword}
        )

        body = extract_body(html_rendered)

        final_html = header_squashed + minify(body)

        size_dict["see_entries"] += len(final_html)
        synonyms = add_niggahitas([see])

        res = DictEntry(
            word=see,
            definition_html=final_html,
            definition_plain="",
            synonyms=synonyms,
        )

        see_data_list.append(res)

    return see_data_list, size_dict


def test_and_make_variant_dict(pth: ProjectPaths) -> dict[str, str]:
    variant_dict: dict[str, str] = {}

    with pth.variant_readings_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")

        for row in reader:
            variant = row["variant"]
            main = row["main"]

            # test if variant equals main reading
            if variant == main:
                pr.red(f"ERROR: variant==main! {variant}: {main}")
                continue

            # test if variant occurs twice
            if variant in variant_dict:
                pr.red(f"ERROR: dupes! {variant}")
                continue

            # all ok then add
            variant_dict[variant] = main

    return variant_dict


def generate_variant_data_list(
    variant_dict: dict[str, str],
    jinja_env: Environment,
) -> tuple[list[DictEntry], RenderedSizes]:
    size_dict = default_rendered_sizes()

    template = jinja_env.get_template("dpd_variant_reading.jinja")

    variant_data_list: list[DictEntry] = []

    # The plain header has no per-entry variables — render it once.
    header_squashed = squash_whitespaces(VariantData("", "", jinja_env).header)

    for variant, main in variant_dict.items():
        html_rendered = template.render(
            d={"header": "", "variant": variant, "main": main}
        )

        body = extract_body(html_rendered)

        final_html = header_squashed + minify(body)

        size_dict["variant_readings"] += len(final_html)
        synonyms = add_niggahitas([variant])

        size_dict["variant_synonyms"] += len(str(synonyms))

        res = DictEntry(
            word=variant,
            definition_html=final_html,
            definition_plain="",
            synonyms=synonyms,
        )

        variant_data_list.append(res)

    return variant_data_list, size_dict


def test_and_make_spelling_dict(pth: ProjectPaths) -> dict[str, str]:
    spelling_dict: dict[str, str] = {}

    with pth.spelling_mistakes_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")

        for row in reader:
            mistake = row["mistake"]
            correction = row["correction"]

            # test if mistake equals correction
            if mistake == correction:
                pr.red(f"ERROR: mistake==correction! {mistake}: {correction}")
                continue

            # test if variant occurs twice
            if mistake in spelling_dict:
                pr.red(f"ERROR: dupes! {mistake}")
                continue

            # all ok then add
            spelling_dict[mistake] = correction

    return spelling_dict


def generate_spelling_data_list(
    spelling_dict: dict[str, str],
    jinja_env: Environment,
) -> tuple[list[DictEntry], RenderedSizes]:
    size_dict = default_rendered_sizes()

    template = jinja_env.get_template("dpd_spelling_mistake.jinja")

    spelling_data_list: list[DictEntry] = []

    # The plain header has no per-entry variables — render it once.
    header_squashed = squash_whitespaces(SpellingData("", "", jinja_env).header)

    for mistake, correction in spelling_dict.items():
        html_rendered = template.render(
            d={"header": "", "mistake": mistake, "correction": correction}
        )

        body = extract_body(html_rendered)

        final_html = header_squashed + minify(body)

        size_dict["spelling_mistakes"] += len(final_html)
        synonyms = add_niggahitas([mistake])

        size_dict["spelling_synonyms"] += len(str(synonyms))

        res = DictEntry(
            word=mistake,
            definition_html=final_html,
            definition_plain="",
            synonyms=synonyms,
        )

        spelling_data_list.append(res)

    return spelling_data_list, size_dict
