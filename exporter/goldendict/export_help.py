"""Compile HTML data for Help, Abbreviations, Thanks & Bibliography."""

from dataclasses import dataclass

from jinja2 import Environment
from minify_html import minify

from tools.configger import config_read
from tools.dictionary_translator import Translator
from tools.goldendict_exporter import DictEntry
from tools.paths import ProjectPaths
from tools.version import (
    AUTHOR,
    DOI,
    EXAMPLE_ID,
    EXAMPLE_LEMMA,
    make_citation,
    make_permalink,
)
from tools.printer import printer as pr
from tools.tsv_read_write import read_tsv_dict, read_tsv_dot_dict
from tools.utils import (
    RenderedSizes,
    default_rendered_sizes,
    extract_body,
    squash_whitespaces,
)
from exporter.goldendict.ui_translations import make_jinja_env
from exporter.goldendict.data_classes import (
    AbbrevOtherData,
    AbbreviationsData,
    HelpData,
)


@dataclass
class Abbreviation:
    """defining the abbreviations.tsv columns"""

    abbrev: str
    meaning: str
    pali: str
    example: str
    information: str


@dataclass
class Help:
    """defining the help.tsv columns"""

    help: str
    meaning: str


def generate_help_html(
    pth: ProjectPaths,
    translator: Translator | None = None,
) -> tuple[list[DictEntry], RenderedSizes]:
    """generating html of all help files used in the dictionary"""
    pr.green_tmr("generating help html")

    size_dict = default_rendered_sizes()

    jinja_env = make_jinja_env(translator)

    help_data_list: list[DictEntry] = []

    abbrev = add_abbrev_html(pth, jinja_env, translator)
    help_data_list.extend(abbrev)
    size_dict["help"] += len(str(abbrev))

    help_html = add_help_html(pth, jinja_env, translator)
    help_data_list.extend(help_html)
    size_dict["help"] += len(str(help_html))

    # Header for bibliography and thanks
    dummy_data = AbbreviationsData(None, jinja_env)
    header = dummy_data.header

    bibliography = add_bibliography(pth, header)
    help_data_list.extend(bibliography)
    size_dict["help"] += len(str(bibliography))

    thanks = add_thanks(pth, header)
    help_data_list.extend(thanks)
    size_dict["help"] += len(str(thanks))

    citation = add_citation(header)
    help_data_list.extend(citation)
    size_dict["help"] += len(str(citation))

    abbrev_other = add_abbrev_other_html(pth, jinja_env, translator)
    help_data_list.extend(abbrev_other)
    size_dict["help"] += len(str(abbrev_other))

    pr.yes(len(help_data_list))
    return help_data_list, size_dict


def _translate_columns(
    rows: list[dict[str, str]],
    columns: tuple[str, ...],
    translator: Translator | None,
) -> None:
    if not translator:
        return
    for row in rows:
        for column in columns:
            row[column] = translator.text(row[column] or "")


def add_abbrev_html(
    pth: ProjectPaths,
    jinja_env: Environment,
    translator: Translator | None = None,
) -> list[DictEntry]:
    help_data_list: list[DictEntry] = []

    file_path = pth.abbreviations_tsv_path
    rows = read_tsv_dict(file_path)
    _translate_columns(rows, ("meaning", "explanation"), translator)

    def _csv_row_to_abbreviations(x: dict[str, str]) -> Abbreviation:
        return Abbreviation(
            abbrev=x["abbrev"],
            meaning=x["meaning"],
            pali=x["pāli"],
            example=x["example"],
            information=x["explanation"],
        )

    items = list(map(_csv_row_to_abbreviations, rows))
    template = jinja_env.get_template("help_abbrev.jinja")

    # The secondary header has no per-entry variables — render it once.
    header_squashed = squash_whitespaces(AbbreviationsData(None, jinja_env).header)

    for i in items:
        html_rendered = template.render(d={"header": "", "i": i})

        body = extract_body(html_rendered)

        final_html = header_squashed + minify(body)

        help_data_list.append(
            DictEntry(
                word=i.abbrev,
                definition_html=final_html,
                definition_plain="",
                synonyms=[],
            )
        )

    return help_data_list


def add_abbrev_other_html(
    pth: ProjectPaths,
    jinja_env: Environment,
    translator: Translator | None = None,
) -> list[DictEntry]:
    help_data_list: list[DictEntry] = []

    rows = read_tsv_dict(pth.abbreviations_other_tsv_path)
    _translate_columns(rows, ("meaning", "notes"), translator)

    # group by abbreviation
    grouped: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        key = row["abbreviation"]
        if not key:
            continue
        grouped.setdefault(key, []).append(
            {
                "source": row["source"],
                "meaning": row["meaning"],
                "notes": row["notes"],
            }
        )

    template = jinja_env.get_template("help_abbrev_other.jinja")

    # The secondary header has no per-entry variables — render it once.
    header_squashed = squash_whitespaces(AbbrevOtherData("", [], jinja_env).header)

    for abbreviation, entries in grouped.items():
        html_rendered = template.render(
            d={"header": "", "abbreviation": abbreviation, "rows": entries}
        )

        body = extract_body(html_rendered)

        final_html = header_squashed + minify(body)

        help_data_list.append(
            DictEntry(
                word=abbreviation,
                definition_html=final_html,
                definition_plain="",
                synonyms=[],
            )
        )

    return help_data_list


def add_help_html(
    pth: ProjectPaths,
    jinja_env: Environment,
    translator: Translator | None = None,
) -> list[DictEntry]:
    help_data_list: list[DictEntry] = []

    file_path = pth.help_tsv_path
    rows = read_tsv_dict(file_path)
    _translate_columns(rows, ("meaning",), translator)

    def _csv_row_to_help(x: dict[str, str]) -> Help:
        return Help(
            help=x["help"],
            meaning=x["meaning"],
        )

    items = list(map(_csv_row_to_help, rows))
    template = jinja_env.get_template("help_help.jinja")

    # The secondary header has no per-entry variables — render it once.
    header_squashed = squash_whitespaces(HelpData(None, jinja_env).header)

    for i in items:
        html_rendered = template.render(d={"header": "", "i": i})

        body = extract_body(html_rendered)

        final_html = header_squashed + minify(body)

        help_data_list.append(
            DictEntry(
                word=i.help,
                definition_html=final_html,
                definition_plain="",
                synonyms=[],
            )
        )

    return help_data_list


def add_bibliography(pth: ProjectPaths, header: str) -> list[DictEntry]:
    help_data_list: list[DictEntry] = []

    file_path = pth.bibliography_tsv_path
    bibliography_dict = read_tsv_dot_dict(file_path)

    html = ""
    html += "<body>"
    html += "<div class='tertiary'>"
    html += "<h2>Bibliography</h2>"

    list_open = False
    for i in bibliography_dict:
        if i.category:
            if list_open:
                html += "</ul>"
            html += f"<h3 class='dpd'>{i.category}</h3>"
            html += "<ul>"
            list_open = True
        if i.surname:
            html += f"<li><b>{i.surname}</b>"
        if i.firstname:
            html += f", {i.firstname}"
        if i.year:
            html += f", {i.year}"
        if i.title:
            html += f". <i>{i.title}</i>"
        if i.city and i.publisher:
            html += f", {i.city}: {i.publisher}"
        if not i.city and i.publisher:
            html += f", {i.publisher}"
        if i.site:
            html += (
                f", accessed through <a href='{i.site}'  target='_blank'>{i.site}</a>"
            )
        if i.surname:
            html += "</li>"

    if list_open:
        html += "</ul>"
    html += "</div></body></html>"
    html = squash_whitespaces(header) + minify(html)

    help_data_list.append(
        DictEntry(
            word="bibliography",
            definition_html=html,
            definition_plain="",
            synonyms=["dpd bibliography", "bibliography", "bib"],
        )
    )

    return help_data_list


def add_thanks(pth: ProjectPaths, header: str) -> list[DictEntry]:
    help_data_list: list[DictEntry] = []

    file_path = pth.thanks_tsv_path
    thanks = read_tsv_dot_dict(file_path)

    html = ""
    html += "<body>"
    html += "<div class='tertiary'>"

    list_open = False
    for i in thanks:
        if i.category:
            if list_open:
                html += "</ul>"
            html += f"<h2>{i.category}</h2>"
            html += f"<p>{i.what}</p>"
            html += "<ul>"
            list_open = True
        if i.who:
            html += f"<li><b>{i.who}</b>"
        if i.where:
            html += f" {i.where}"
        if i.what and not i.category:
            html += f" {i.what}"
        if i.who:
            html += "</li>"

    if list_open:
        html += "</ul>"
    html += "</div></body></html>"
    html = squash_whitespaces(header) + minify(html)

    help_data_list.append(
        DictEntry(
            word="thanks",
            definition_html=html,
            definition_plain="",
            synonyms=["dpd thanks", "thankyou", "thanks", "anumodana"],
        )
    )

    return help_data_list


def add_citation(header: str) -> list[DictEntry]:
    """A 'cite' entry carrying the citation for this build.

    Built here rather than stored in a TSV so that the version it names is the
    version the reader actually has, offline, without a lookup elsewhere."""

    version = config_read("version", "version") or "unknown"
    citation = make_citation(version, DOI)

    html = ""
    html += "<body>"
    html += "<div class='tertiary'>"
    html += "<h2>How to Cite DPD</h2>"
    html += "<p>DPD is revised every month. Always cite the version you used.</p>"
    html += "<h3 class='dpd'>The dictionary</h3>"
    html += f"<p>{citation}</p>"
    html += "<h3 class='dpd'>A single entry</h3>"
    html += (
        f"<p>{AUTHOR}. &ldquo;{EXAMPLE_LEMMA}.&rdquo; Digital Pāḷi Dictionary, "
        f"version {version}. {make_permalink(EXAMPLE_ID)}</p>"
    )
    html += (
        "<p>The permalink is on the second line after the <b>feedback</b> button "
        "under each entry. Ids are permanent and never reused.</p>"
    )
    html += (
        "<p><a href='https://digitalpalidictionary.github.io/how_to_cite/'>"
        "Chicago, MLA and APA forms</a></p>"
    )
    html += "</div></body></html>"
    html = squash_whitespaces(header) + minify(html)

    return [
        DictEntry(
            word="cite",
            definition_html=html,
            definition_plain="",
            synonyms=["dpd cite", "cite", "citation", "how to cite", "version"],
        )
    ]
