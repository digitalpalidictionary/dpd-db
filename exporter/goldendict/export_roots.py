"""Compile HTML data for Roots dictionary."""

from collections import defaultdict

from minify_html import minify
from sqlalchemy.orm import Session

from db.models import DpdRoot, FamilyRoot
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
)
from exporter.goldendict.ui_translations import make_jinja_env
from exporter.goldendict.data_classes import RootsData


def generate_root_html(
    db_session: Session,
    pth: ProjectPaths,
    roots_count_dict: dict[str, int],
    translator: Translator | None = None,
) -> tuple[list[DictEntry], RenderedSizes]:
    """compile html components for each pali root"""

    pr.green_tmr("generating roots html")
    size_dict = default_rendered_sizes()
    root_data_list: list[DictEntry] = []

    jinja_env = make_jinja_env(translator)
    template = jinja_env.get_template("dpd_root.jinja")

    roots_db = db_session.query(DpdRoot).all()

    frs_by_root: dict[str, list[FamilyRoot]] = defaultdict(list)
    for fr in db_session.query(FamilyRoot).all():
        frs_by_root[fr.root_key].append(fr)

    for r in roots_db:
        frs = frs_by_root.get(r.root, [])

        # Use ViewModel
        data = RootsData(r, roots_count_dict, pth, jinja_env, frs, translator)

        html = template.render(d=data)

        # Re-calculate parts for parity
        header = data.header
        body = extract_body(html)

        final_html = squash_whitespaces(header) + minify(body)

        size_dict["root_definition"] += len(data.r.root_clean)

        synonyms: set[str] = set()
        synonyms.add(r.root_clean)
        synonyms.add(r.root.replace("√", ""))
        synonyms.add(r.root_clean.replace("√", ""))

        for fr in frs:
            synonyms.add(fr.root_family)
            synonyms.add(fr.root_family.replace("√", ""))

        synonyms = set(add_niggahitas(list(synonyms)))
        size_dict["root_synonyms"] += len(str(synonyms))

        res = DictEntry(
            word=r.root,
            definition_html=final_html,
            definition_plain="",
            synonyms=list(synonyms),
        )

        root_data_list.append(res)

    pr.yes(len(root_data_list))
    return root_data_list, size_dict
