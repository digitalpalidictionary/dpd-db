"""Database model for use by SQLAlchemy."""

import inspect
import json
import re
from functools import cached_property, lru_cache
from typing import List, Optional

from aksharamukha import transliterate
from sqlalchemy import DateTime, ForeignKey, Index, and_, case, null
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    foreign,
    mapped_column,
    object_session,
    relationship,
)
from sqlalchemy.sql import func

from tools.pali_sort_key import pali_sort_key
from tools.pos import CONJUGATIONS, DECLENSIONS, EXCLUDE_FROM_FREQ


class Base(DeclarativeBase):
    pass


class DbInfo(Base):
    """
    Store general key-value data such as
    1. dpd_db info, release_version, etc
    2. cached values, cf_set, etc.
    """

    __tablename__ = "db_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(unique=True)
    value: Mapped[str] = mapped_column(default="")

    # value pack unpack
    def value_pack(self, data) -> None:
        self.value = json.dumps(data, ensure_ascii=False)

    @property
    def value_unpack(self) -> list[str]:
        return json.loads(self.value)


class InflectionTemplates(Base):
    """Inflection templates for generating html tables."""

    __tablename__ = "inflection_templates"
    pattern: Mapped[str] = mapped_column(primary_key=True)
    like: Mapped[str] = mapped_column(default="")
    data: Mapped[str] = mapped_column(default="")

    # inflection templates pack unpack
    def inflection_template_pack(self, list: list[str]) -> None:
        self.data = json.dumps(list, ensure_ascii=False)

    @property
    def inflection_template_unpack(self) -> list[str]:
        return json.loads(self.data)

    def __repr__(self) -> str:
        return f"InflectionTemplates: {self.pattern} {self.like} {self.data}"


class DpdRoot(Base):
    __tablename__ = "dpd_roots"

    root: Mapped[str] = mapped_column(primary_key=True)
    root_in_comps: Mapped[str] = mapped_column(default="")
    root_has_verb: Mapped[str] = mapped_column(default="")
    root_group: Mapped[int] = mapped_column(default=0)
    root_sign: Mapped[str] = mapped_column(default="")
    root_meaning: Mapped[str] = mapped_column(default="")
    sanskrit_root: Mapped[str] = mapped_column(default="")
    sanskrit_root_meaning: Mapped[str] = mapped_column(default="")
    sanskrit_root_class: Mapped[str] = mapped_column(default="")
    root_example: Mapped[str] = mapped_column(default="")
    dhatupatha_num: Mapped[str] = mapped_column(default="")
    dhatupatha_root: Mapped[str] = mapped_column(default="")
    dhatupatha_pali: Mapped[str] = mapped_column(default="")
    dhatupatha_english: Mapped[str] = mapped_column(default="")
    dhatumanjusa_num: Mapped[int] = mapped_column(default=0)
    dhatumanjusa_root: Mapped[str] = mapped_column(default="")
    dhatumanjusa_pali: Mapped[str] = mapped_column(default="")
    dhatumanjusa_english: Mapped[str] = mapped_column(default="")
    dhatumala_root: Mapped[str] = mapped_column(default="")
    dhatumala_pali: Mapped[str] = mapped_column(default="")
    dhatumala_english: Mapped[str] = mapped_column(default="")
    panini_root: Mapped[str] = mapped_column(default="")
    panini_sanskrit: Mapped[str] = mapped_column(default="")
    panini_english: Mapped[str] = mapped_column(default="")
    note: Mapped[str] = mapped_column(default="")
    matrix_test: Mapped[str] = mapped_column(default="")
    root_info: Mapped[str] = mapped_column(default="")
    root_matrix: Mapped[str] = mapped_column(default="")

    created_at: Mapped[Optional[DateTime]] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[Optional[DateTime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    pw: Mapped[List["DpdHeadword"]] = relationship(back_populates="rt")

    @cached_property
    def root_clean(self) -> str:
        """Remove digits from the end"""
        return re.sub(r" \d.*$", "", self.root)

    @cached_property
    def root_no_sign(self) -> str:
        """Remove digits from the end and root sign"""
        return re.sub(r"\d| |√", "", self.root)

    @cached_property
    def root_(self) -> str:
        """Replace whitespace with underscores"""
        return self.root.replace(" ", "_")

    @cached_property
    def root_no_sign_(self) -> str:
        """Remove root sign and replace whitespace with underscores.
        Useful for html links."""
        return self.root.replace(" ", "_").replace("√", "")

    @cached_property
    def root_link(self) -> str:
        return self.root.replace(" ", "%20")

    @cached_property
    def root_count(self) -> int:
        db_session = object_session(self)
        if db_session is None:
            raise Exception("No db_session")

        return (
            db_session.query(DpdHeadword)
            .filter(DpdHeadword.root_key == self.root)
            .count()
        )

    @cached_property
    def root_family_list(self) -> list:
        db_session = object_session(self)
        if db_session is None:
            raise Exception("No db_session")

        results = (
            db_session.query(DpdHeadword)
            .filter(DpdHeadword.root_key == self.root)
            .group_by(DpdHeadword.family_root)
            .all()
        )
        family_list = [i.family_root for i in results if i.family_root is not None]
        family_list = sorted(family_list, key=lambda x: pali_sort_key(x))
        return family_list

    def __repr__(self) -> str:
        return f"""DpdRoot: {self.root} {self.root_group} {self.root_sign} ({self.root_meaning})"""


class FamilyRoot(Base):
    __tablename__ = "family_root"
    root_family_key: Mapped[str] = mapped_column(primary_key=True)
    root_key: Mapped[str] = mapped_column(primary_key=True)
    root_family: Mapped[str] = mapped_column(default="")
    root_meaning: Mapped[str] = mapped_column(default="")
    html: Mapped[str] = mapped_column(default="")
    data: Mapped[str] = mapped_column(default="")
    count: Mapped[int] = mapped_column(default=0)

    # root family pack unpack
    def data_pack(self, list: list[str]) -> None:
        self.data = json.dumps(list, ensure_ascii=False, indent=1)

    @property
    def data_unpack(self) -> list[str]:
        return json.loads(self.data)

    @cached_property
    def root_family_link(self) -> str:
        return self.root_family.replace(" ", "%20")

    @cached_property
    def root_family_(self) -> str:
        return self.root_family.replace(" ", "_")

    @cached_property
    def root_family_clean(self) -> str:
        """Remove root sign"""
        return self.root_family.replace("√", "")

    @cached_property
    def root_family_clean_no_space(self) -> str:
        """Remove root sign and space"""
        return self.root_family.replace("√", "").replace(" ", "")

    @cached_property
    def root_family_key_typst(self) -> str:
        return self.root_family_key.replace(" ", "_").replace("√", "")

    def __repr__(self) -> str:
        return f"FamilyRoot: {self.root_family_key} {self.count}"


class Lookup(Base):
    __tablename__ = "lookup"

    lookup_key: Mapped[str] = mapped_column(primary_key=True)
    headwords: Mapped[str] = mapped_column(default="")
    roots: Mapped[str] = mapped_column(default="")
    deconstructor: Mapped[str] = mapped_column(default="")
    variant: Mapped[str] = mapped_column(default="")
    see: Mapped[str] = mapped_column(default="")
    spelling: Mapped[str] = mapped_column(default="")
    grammar: Mapped[str] = mapped_column(default="")
    help: Mapped[str] = mapped_column(default="")
    abbrev: Mapped[str] = mapped_column(default="")
    abbrev_other: Mapped[str] = mapped_column(default="")
    epd: Mapped[str] = mapped_column(default="")
    rpd: Mapped[str] = mapped_column(default="")
    other: Mapped[str] = mapped_column(default="")
    sinhala: Mapped[str] = mapped_column(default="")
    devanagari: Mapped[str] = mapped_column(default="")
    thai: Mapped[str] = mapped_column(default="")

    __table_args__ = (Index("ix_lookup_key_nocase", lookup_key.collate("NOCASE")),)

    # headwords pack unpack

    def headwords_pack(self, list: list[int]) -> None:
        if list:
            self.headwords = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def headwords_unpack(self) -> list[int]:
        if self.headwords:
            return json.loads(self.headwords)
        else:
            return []

    # roots pack unpack

    def roots_pack(self, list: list[str]) -> None:
        if list:
            self.roots = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def roots_unpack(self) -> list[str]:
        if self.roots:
            return json.loads(self.roots)
        else:
            return []

    # deconstructor pack unpack

    def deconstructor_pack(self, list: list[str]) -> None:
        if list:
            self.deconstructor = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def deconstructor_unpack(self) -> list[str]:
        if self.deconstructor:
            return json.loads(self.deconstructor)
        else:
            return []

    # variant pack unpack

    def variant_pack(self, data) -> None:
        if data:
            self.variant = json.dumps(data, ensure_ascii=False)
        else:
            raise ValueError("A dict must be provided to pack.")

    @property
    def variant_unpack(self) -> dict:
        if self.variant:
            return json.loads(self.variant)
        else:
            return {}

    # spelling pack unpack

    def spelling_pack(self, list: list[str]) -> None:
        if list:
            self.spelling = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def spelling_unpack(self) -> list[str]:
        if self.spelling:
            return json.loads(self.spelling)
        else:
            return []

    # see pack unpack

    def see_pack(self, list: list[str]) -> None:
        if list:
            self.see = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def see_unpack(self) -> list[str]:
        if self.see:
            return json.loads(self.see)
        else:
            return []

    # grammar pack unpack
    # TODO add a method to unpack to html

    def grammar_pack(self, list: list[tuple[str, str, str]]) -> None:
        if list:
            self.grammar = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def grammar_unpack(self) -> list[str]:
        if self.grammar:
            return json.loads(self.grammar)
        else:
            return []

    # help pack unpack

    def help_pack(self, string: str) -> None:
        if string:
            self.help = json.dumps(string, ensure_ascii=False)
        else:
            raise ValueError("A string must be provided to pack.")

    @property
    def help_unpack(self) -> str:
        if self.help:
            return json.loads(self.help)
        else:
            return ""

    # abbreviations pack unpack

    def abbrev_pack(self, dict: dict[str, str]) -> None:
        if dict:
            self.abbrev = json.dumps(dict, ensure_ascii=False, indent=1)
        else:
            raise ValueError("A dict must be provided to pack.")

    @property
    def abbrev_unpack(self) -> dict[str, str]:
        if self.abbrev:
            return json.loads(self.abbrev)
        else:
            return {}

    # abbreviations_other pack unpack

    def abbrev_other_pack(self, data: list[dict[str, str]]) -> None:
        self.abbrev_other = json.dumps(data, ensure_ascii=False)

    @property
    def abbrev_other_unpack(self) -> list[dict[str, str]]:
        if self.abbrev_other:
            return json.loads(self.abbrev_other)
        return []

    # epd pack unpack

    def epd_pack(self, list: list[tuple[str, str, str]]) -> None:
        if dict:
            self.epd = json.dumps(list, ensure_ascii=False, indent=1)
        else:
            raise ValueError("A dict must be provided to pack.")

    @property
    def epd_unpack(self) -> list[tuple[str, str, str]]:
        if self.epd:
            return json.loads(self.epd)
        else:
            return []

    # rpd pack unpack

    def rpd_pack(self, list: list[tuple[str, str, str]]) -> None:
        if dict:
            self.rpd = json.dumps(list, ensure_ascii=False, indent=1)
        else:
            raise ValueError("A dict must be provided to pack.")

    @property
    def rpd_unpack(self) -> list[tuple[str, str, str]]:
        if self.rpd:
            return json.loads(self.rpd)
        else:
            return []

    # pack unpack sinhala

    def sinhala_pack(self, list: list[str]) -> None:
        if list:
            self.sinhala = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def sinhala_unpack(self) -> list[str]:
        if self.sinhala:
            return json.loads(self.sinhala)
        else:
            return []

    # pack unpack devanagari

    def devanagari_pack(self, list: list[str]) -> None:
        if list:
            self.devanagari = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def devanagari_unpack(self) -> list[str]:
        if self.devanagari:
            return json.loads(self.devanagari)
        else:
            return []

    # pack unpack thai

    def thai_pack(self, list: list[str]) -> None:
        if list:
            self.thai = json.dumps(list, ensure_ascii=False)
        else:
            raise ValueError("A list must be provided to pack.")

    @property
    def thai_unpack(self) -> list[str]:
        if self.thai:
            return json.loads(self.thai)
        else:
            return []

    def __repr__(self) -> str:
        return f"""
key:           {self.lookup_key}
headwords:     {self.headwords}
roots:         {self.roots}
deconstructor: {self.deconstructor}
variant:       {self.variant}
spelling:      {self.spelling}
grammar:       {self.grammar}
help:          {self.help}
abbrev:        {self.abbrev}
sinhala:       {self.sinhala}
devanagari:    {self.devanagari}
thai:          {self.thai}
"""


# class PaliWord(Base):
#     """DO NOT USE !!! JUST FOR CONVERTING OLD FILE FORMATS !!!"""
#     __tablename__ = "pali_words"

#     id: Mapped[int] = mapped_column(primary_key=True)
#     pali_1: Mapped[str] = mapped_column(unique=True)
#     pali_2: Mapped[str] = mapped_column(default='')
#     pos: Mapped[str] = mapped_column(default='')
#     grammar: Mapped[str] = mapped_column(default='')
#     derived_from: Mapped[str] = mapped_column(default='')
#     neg: Mapped[str] = mapped_column(default='')
#     verb: Mapped[str] = mapped_column(default='')
#     trans:  Mapped[str] = mapped_column(default='')
#     plus_case:  Mapped[str] = mapped_column(default='')

#     meaning_1: Mapped[str] = mapped_column(default='')
#     meaning_lit: Mapped[str] = mapped_column(default='')
#     meaning_2: Mapped[str] = mapped_column(default='')

#     non_ia: Mapped[str] = mapped_column(default='')
#     sanskrit: Mapped[str] = mapped_column(default='')

#     root_key: Mapped[str] = mapped_column(default='')
#     root_sign: Mapped[str] = mapped_column(default='')
#     root_base: Mapped[str] = mapped_column(default='')

#     family_root: Mapped[str] = mapped_column(default='')
#     family_word: Mapped[str] = mapped_column(default='')
#     family_compound: Mapped[str] = mapped_column(default='')
#     family_set: Mapped[str] = mapped_column(default='')

#     construction:  Mapped[str] = mapped_column(default='')
#     derivative: Mapped[str] = mapped_column(default='')
#     suffix: Mapped[str] = mapped_column(default='')
#     phonetic: Mapped[str] = mapped_column(default='')
#     compound_type: Mapped[str] = mapped_column(default='')
#     compound_construction: Mapped[str] = mapped_column(default='')
#     non_root_in_comps: Mapped[str] = mapped_column(default='')

#     source_1: Mapped[str] = mapped_column(default='')
#     sutta_1: Mapped[str] = mapped_column(default='')
#     example_1: Mapped[str] = mapped_column(default='')

#     source_2: Mapped[str] = mapped_column(default='')
#     sutta_2: Mapped[str] = mapped_column(default='')
#     example_2: Mapped[str] = mapped_column(default='')

#     antonym: Mapped[str] = mapped_column(default='')
#     synonym: Mapped[str] = mapped_column(default='')
#     variant: Mapped[str] = mapped_column(default='')
#     commentary: Mapped[str] = mapped_column(default='')
#     notes: Mapped[str] = mapped_column(default='')
#     cognate: Mapped[str] = mapped_column(default='')
#     link: Mapped[str] = mapped_column(default='')
#     origin: Mapped[str] = mapped_column(default='')

#     stem: Mapped[str] = mapped_column(default='')
#     pattern: Mapped[str] = mapped_column(default='')

#     created_at: Mapped[Optional[DateTime]] = mapped_column(
#         DateTime(timezone=True), server_default=func.now())
#     updated_at: Mapped[Optional[DateTime]] = mapped_column(
#         DateTime(timezone=True), onupdate=func.now())


# KN books s.4nt.org serves as one page per book, nested under "kn/".
_S4NT_KN_BOOKS = frozenset(
    {
        "kp",
        "dhp",
        "ud",
        "iti",
        "snp",
        "vv",
        "pv",
        "thag",
        "thig",
        "ja",
        "mnd",
        "cnd",
        "ps",
        "ne",
        "pe",
        "cp",
        "bv",
        "mil",
        "tha-ap",
        "thi-ap",
    }
)

# s.4nt.org container pages (SN saṃyutta, AN nipāta, KN book) embed one TOC
# anchor id per sutta/verse, almost always exactly `sc_code.lower()`. These
# 45 sc_codes are the exceptions where the site groups things differently
# than DPD does - 19 peyyala-compressed sutta runs (DPD codes each sutta in
# the run individually; the site groups them under one combined anchor) and
# 26 DHP vagga-range codes (DPD codes a whole vagga as one row; the site has
# no combined anchor, so this pins to the vagga's first verse instead).
# Derived once by extracting every real anchor id from the site's own
# cloned repo (github.com/frankksutta/s.4nt) and cross-checking against
# every sc_code in dpd.db - not guessed.
_S4NT_ANCHOR_OVERRIDES = {
    "AN3.156": "an3.156-162",
    "AN3.163": "an3.163-182",
    "DHP1-20": "dhp1",
    "DHP100-115": "dhp100",
    "DHP116-128": "dhp116",
    "DHP129-145": "dhp129",
    "DHP146-156": "dhp146",
    "DHP157-166": "dhp157",
    "DHP167-178": "dhp167",
    "DHP179-196": "dhp179",
    "DHP197-208": "dhp197",
    "DHP209-220": "dhp209",
    "DHP21-32": "dhp21",
    "DHP221-234": "dhp221",
    "DHP235-255": "dhp235",
    "DHP256-272": "dhp256",
    "DHP273-289": "dhp273",
    "DHP290-305": "dhp290",
    "DHP306-319": "dhp306",
    "DHP320-333": "dhp320",
    "DHP33-43": "dhp33",
    "DHP334-359": "dhp334",
    "DHP360-382": "dhp360",
    "DHP383-423": "dhp383",
    "DHP44-59": "dhp44",
    "DHP60-75": "dhp60",
    "DHP76-89": "dhp76",
    "DHP90-00": "dhp90",
    "SN12.83": "sn12.83-92",
    "SN12.93-103": "sn12.93-213",
    "SN23.23": "sn23.23-33",
    "SN23.35": "sn23.35-45",
    "SN33.11": "sn33.11-15",
    "SN33.16": "sn33.16-20",
    "SN33.51": "sn33.51-54",
    "SN34.46": "sn34.46-49",
    "SN34.50": "sn34.50-52",
    "SN34.53": "sn34.53-54",
    "SN35.33": "sn35.33-42",
    "SN35.43": "sn35.43-51",
    "SN43.14": "sn43.14-43",
    "SN45.104": "sn45.104-108",
    "SN45.110": "sn45.110-114",
    "SN45.116": "sn45.116-120",
    "SN45.141": "sn45.141-145",
}


class SuttaInfo(Base):
    __tablename__ = "sutta_info"
    # dpd
    book: Mapped[str] = mapped_column(default="")
    book_code: Mapped[str] = mapped_column(default="")
    dpd_code: Mapped[str] = mapped_column(default="")
    dpd_sutta: Mapped[str] = mapped_column(primary_key=True)
    dpd_sutta_var: Mapped[str] = mapped_column(default="")
    # cst
    cst_code: Mapped[str] = mapped_column(default="")
    cst_nikaya: Mapped[str] = mapped_column(default="")
    cst_book: Mapped[str] = mapped_column(default="")
    cst_section: Mapped[str] = mapped_column(default="")
    cst_vagga: Mapped[str] = mapped_column(default="")
    cst_sutta: Mapped[str] = mapped_column(default="")
    cst_paranum: Mapped[str] = mapped_column(default="")
    cst_m_page: Mapped[str] = mapped_column(default="")
    cst_v_page: Mapped[str] = mapped_column(default="")
    cst_p_page: Mapped[str] = mapped_column(default="")
    cst_t_page: Mapped[str] = mapped_column(default="")
    cst_file: Mapped[str] = mapped_column(default="")
    # sutta central
    sc_code: Mapped[str] = mapped_column(default="")
    sc_book: Mapped[str] = mapped_column(default="")
    sc_vagga: Mapped[str] = mapped_column(default="")
    sc_sutta: Mapped[str] = mapped_column(default="")
    sc_eng_sutta: Mapped[str] = mapped_column(default="")
    sc_blurb: Mapped[str] = mapped_column(default="")
    # sc_card_link: Mapped[str] = mapped_column(default="")
    # sc_pali_link: Mapped[str] = mapped_column(default="")
    # sc_eng_link: Mapped[str] = mapped_column(default="")
    sc_file_path: Mapped[str] = mapped_column(default="")
    dpr_code: Mapped[str] = mapped_column(default="")
    dpr_link: Mapped[str] = mapped_column(default="")
    # bjt
    bjt_sutta_code: Mapped[str] = mapped_column(default="")
    bjt_web_code: Mapped[str] = mapped_column(default="")
    bjt_filename: Mapped[str] = mapped_column(default="")
    bjt_book_id: Mapped[str] = mapped_column(default="")
    bjt_page_num: Mapped[str] = mapped_column(default="")
    bjt_page_offset: Mapped[str] = mapped_column(default="")
    bjt_piṭaka: Mapped[str] = mapped_column(default="")
    bjt_nikāya: Mapped[str] = mapped_column(default="")
    bjt_major_section: Mapped[str] = mapped_column(default="")
    bjt_book: Mapped[str] = mapped_column(default="")
    bjt_minor_section: Mapped[str] = mapped_column(default="")
    bjt_vagga: Mapped[str] = mapped_column(default="")
    bjt_sutta: Mapped[str] = mapped_column(default="")

    dv_pts: Mapped[str] = mapped_column(default="")
    dv_main_theme: Mapped[str] = mapped_column(default="")
    dv_subtopic: Mapped[str] = mapped_column(default="")
    dv_summary: Mapped[str] = mapped_column(default="")
    dv_similes: Mapped[str] = mapped_column(default="")
    dv_key_excerpt1: Mapped[str] = mapped_column(default="")
    dv_key_excerpt2: Mapped[str] = mapped_column(default="")
    dv_stage: Mapped[str] = mapped_column(default="")
    dv_training: Mapped[str] = mapped_column(default="")
    dv_aspect: Mapped[str] = mapped_column(default="")
    dv_teacher: Mapped[str] = mapped_column(default="")
    dv_audience: Mapped[str] = mapped_column(default="")
    dv_method: Mapped[str] = mapped_column(default="")
    dv_length: Mapped[str] = mapped_column(default="")
    dv_prominence: Mapped[str] = mapped_column(default="")
    dv_nikayas_parallels: Mapped[str] = mapped_column(default="")
    dv_āgamas_parallels: Mapped[str] = mapped_column(default="")
    dv_taisho_parallels: Mapped[str] = mapped_column(default="")
    dv_sanskrit_parallels: Mapped[str] = mapped_column(default="")
    dv_vinaya_parallels: Mapped[str] = mapped_column(default="")
    dv_others_parallels: Mapped[str] = mapped_column(default="")
    dv_partial_parallels_nā: Mapped[str] = mapped_column(default="")
    dv_partial_parallels_all: Mapped[str] = mapped_column(default="")
    dv_suggested_suttas: Mapped[str] = mapped_column(default="")

    @cached_property
    def sc_card_link(self) -> str | None:
        if self.sc_code:
            return f"https://suttacentral.net/{self.sc_code}"
        else:
            return None

    @cached_property
    def sc_pali_link(self) -> str | None:
        if self.sc_code:
            return f"https://suttacentral.net/{self.sc_code}/pli/ms"
        else:
            return None

    @cached_property
    def sc_eng_link(self) -> str | None:
        if self.sc_code:
            return f"https://suttacentral.net/{self.sc_code}/en/sujato"
        else:
            return None

    @cached_property
    def has_tpr(self) -> bool:
        from tools.cache_load import load_tpr_codes_set

        tpr_codes = load_tpr_codes_set()

        if self.dpd_code:
            code = self.dpd_code.lower().strip()
            if code in tpr_codes:
                return True
            # Handle cases like an5.31.1 -> an5.31
            if "." in code:
                base_code = code.split(".")[0]
                if base_code in tpr_codes:
                    return True
        return False

    @cached_property
    def epitaka_code(self) -> str | None:
        """The code an ePitaka sutta link carries, or None.

        It is the DPD code, which follows the CST numbering that ePitaka's texts
        follow. The SuttaCentral code is off by one or two in the Saṃyutta and
        Aṅguttara nikāyas, so it is not used. Group pages (saṃyutta, nipāta,
        vagga, paṇṇāsaka) have no sutta to open.
        """
        if self.is_samyutta or self.is_nipata or self.is_vagga or self.is_pannasaka:
            return None
        code = (self.dpd_code or "").strip().lower()
        return code or None

    @cached_property
    def epitaka_link(self) -> str | None:
        """A link that opens this sutta in the ePitaka app, or None."""
        if not self.epitaka_code:
            return None
        return f"epitaka://sutta?code={self.epitaka_code}"

    @cached_property
    def epitaka_web_link(self) -> str | None:
        """The same sutta as a web link, for pages whose reader program only
        hands web links to the system (GoldenDict). epitaka.org shows a page
        with an Open App button, and Android opens the app directly."""
        if not self.epitaka_code:
            return None
        return f"https://epitaka.org/app/sutta?code={self.epitaka_code}"

    @cached_property
    def sc_vagga_link(self) -> str | None:
        import unicodedata

        book_code = self.sc_book_code
        if not book_code:
            return None

        # DHP vagga pages use the verse range directly (e.g. dhp76-89)
        if book_code.lower() == "dhp":
            return f"https://suttacentral.net/{self.dpd_code.lower()}"

        # SN individual saṃyutta: pitaka path with parent-vagga slug + saṃyutta number
        # (e.g. SN1 → pitaka/sutta/linked/sn/sn-sagathavaggasamyutta/sn1)
        if book_code.lower() == "sn" and self.is_samyutta:
            m = re.match(r"^SN(\d+)$", self.dpd_code, re.IGNORECASE)
            if m:
                n = int(m.group(1))
                _sn_vagga_map = [
                    (range(1, 12), "sagathavaggasamyutta"),
                    (range(12, 22), "nidanavaggasamyutta"),
                    (range(22, 35), "khandhavaggasamyutta"),
                    (range(35, 45), "salayatanavaggasamyutta"),
                    (range(45, 57), "mahavaggasamyutta"),
                ]
                for rng, slug in _sn_vagga_map:
                    if n in rng:
                        return f"https://suttacentral.net/pitaka/sutta/linked/sn/sn-{slug}/sn{n}"
            return None

        # SN vaggasaṃyuttapāḷi: full pitaka path, slug from dpd_sutta minus pāḷi suffix
        # (e.g. sagāthāvaggasaṃyuttapāḷi → pitaka/sutta/linked/sn/sn-sagathavaggasamyutta)
        if book_code.lower() == "sn" and self.dpd_sutta.endswith("saṃyuttapāḷi"):
            samyutta_name = self.dpd_sutta.removesuffix("pāḷi")
            slug = "".join(
                c
                for c in unicodedata.normalize("NFD", samyutta_name)
                if unicodedata.category(c) != "Mn"
            ).lower()
            return f"https://suttacentral.net/pitaka/sutta/linked/sn/sn-{slug}"

        # MN paṇṇāsapāḷi: full pitaka path, slug from dpd_sutta minus pāḷi suffix
        # (e.g. mūlapaṇṇāsapāḷi → pitaka/sutta/middle/mn/mn-mulapannasa)
        if book_code.lower() == "mn" and self.dpd_sutta.endswith("paṇṇāsapāḷi"):
            pannasa_name = self.dpd_sutta.removesuffix("pāḷi")
            slug = "".join(
                c
                for c in unicodedata.normalize("NFD", pannasa_name)
                if unicodedata.category(c) != "Mn"
            ).lower()
            return f"https://suttacentral.net/pitaka/sutta/middle/mn/mn-{slug}"

        # DN vaggapāḷi: sc_vagga is not populated; derive slug from dpd_sutta
        # (e.g. sīlakkhandhavaggapāḷi → dn-silakkhandhavagga)
        if book_code.lower() == "dn" and self.dpd_sutta.endswith("vaggapāḷi"):
            vagga_name = self.dpd_sutta.removesuffix("pāḷi")
            slug = "".join(
                c
                for c in unicodedata.normalize("NFD", vagga_name)
                if unicodedata.category(c) != "Mn"
            ).lower()
            return f"https://suttacentral.net/dn-{slug}"

        # AN individual nipāta: pitaka path with nipāta number
        # (e.g. AN1 → pitaka/sutta/numbered/an/an1)
        if book_code.lower() == "an" and self.is_nipata:
            m = re.match(r"^AN(\d+)$", self.dpd_code, re.IGNORECASE)
            if m:
                return (
                    f"https://suttacentral.net/pitaka/sutta/numbered/an/an{m.group(1)}"
                )
            return None

        if not self.sc_vagga:
            return None

        # Strip leading "N. " numbering (e.g. "1. Buddhavagga" → "Buddhavagga")
        vagga_name = re.sub(r"^\d+\.\s*", "", self.sc_vagga)

        slug = "".join(
            c
            for c in unicodedata.normalize("NFD", vagga_name)
            if unicodedata.category(c) != "Mn"
        ).lower()

        # SN/AN include the section number (samyutta/nipāta) in the prefix.
        # Derive from dpd_code (e.g. SN12.1-10 → sn12, AN8.51-60 → an8).
        # MN/DN/KN have no section level, so just use the book code (e.g. mn).
        m = re.match(r"^([A-Za-z]+)(\d+)\.(\d+)", self.dpd_code)
        if m:
            prefix = f"{m.group(1)}{m.group(2)}".lower()
        else:
            prefix = book_code.lower()

        return f"https://suttacentral.net/{prefix}-{slug}"

    @cached_property
    def sc_book_code(self) -> str | None:
        if self.sc_code:
            return re.sub(r"\d.*", "", self.sc_code)
        else:
            return None

    @cached_property
    def sc_github(self) -> str | None:
        if self.sc_code:
            return (
                f"https://github.com/suttacentral/sc-data/blob/main/{self.sc_file_path}"
            )
        else:
            return None

    @cached_property
    def sc_express_link(self) -> str | None:
        if self.sc_code:
            return f"https://suttacentral.express/{self.sc_code.lower()}/en/sujato"
        else:
            return None

    @cached_property
    def sc_now_link(self) -> str | None:
        if self.sc_code:
            return f"https://suttacentral.now/{self.sc_code.lower()}/en/sujato"
        else:
            return None

    @cached_property
    def dhamma_gift(self) -> str | None:
        if self.sc_code:
            return f"https://dhamma.gift/{self.sc_code.lower()}"
        else:
            return None

    @cached_property
    def tbw(self) -> str | None:
        sc_book_code = self.sc_book_code
        if self.sc_code and sc_book_code:
            if self.book_code in [
                "DN",
                "MN",
                "SN",
                "AN",
                "KHP",
                "DHP",
                "UD",
                "ITI",
                "SNP",
                "TH",
                "THI",
            ]:
                if sc_book_code == "iti":
                    return "https://thebuddhaswords.net/it/it.html"
                else:
                    return f"https://thebuddhaswords.net/{sc_book_code.lower()}/{self.sc_code.lower()}.html"
            else:
                return None
        else:
            return None

    @cached_property
    def tbw_legacy(self) -> str | None:
        sc_book_code = self.sc_book_code
        if self.sc_code and sc_book_code:
            if self.book_code in [
                "DN",
                "MN",
                "SN",
                "AN",
                "KHP",
                "DHP",
                "UD",
                "ITI",
                "SNP",
                "TH",
                "THI",
            ]:
                if sc_book_code == "iti":
                    return "https://f.dhamma.gift/bw/it/it.html"
                else:
                    return f"https://f.dhamma.gift/bw/{sc_book_code.lower()}/{self.sc_code.lower()}.html"
            else:
                return None
        else:
            return None

    @cached_property
    def sc_voice_link(self) -> str | None:
        if self.sc_code:
            return f"https://www.sc-voice.net/#/sutta/{self.sc_code.lower()}/en/sujato"
        else:
            return None

    @cached_property
    def s_4nt_link(self) -> str | None:
        sc_code = self.sc_code
        sc_book_code = self.sc_book_code
        if not (sc_code and sc_book_code):
            return None

        book = sc_book_code.lower()
        code = sc_code.lower()

        if book in ("dn", "mn"):
            # one page per sutta - already exact, no fragment needed
            return f"https://s.4nt.org/{book}/{code}/index.html"

        if book in ("sn", "an"):
            # one page per saṃyutta/nipāta - derive its number from the code
            m = re.match(rf"^{book}(\d+)", code)
            if not m:
                return None
            path = f"{book}/{book}{m.group(1)}"
            if code == f"{book}{m.group(1)}":
                # bare nipāta-only code (e.g. "AN5") - no sutta to anchor to
                return f"https://s.4nt.org/{path}/index.html"
            # vagga rows share sc_code with their first sutta, so this also
            # lands a vagga link on the first sutta of that vagga - correct
            # and simple, since that's right at the top of the vagga anyway
            fragment = _S4NT_ANCHOR_OVERRIDES.get(sc_code, code)
            return f"https://s.4nt.org/{path}/index.html#{fragment}"

        if book in _S4NT_KN_BOOKS:
            # one page per book, nested under "kn/" - anchor to the sutta/verse
            fragment = _S4NT_ANCHOR_OVERRIDES.get(sc_code, code)
            return f"https://s.4nt.org/kn/{book}/index.html#{fragment}"

        return None

    @cached_property
    def tpp_org(self) -> str | None:
        if self.cst_code:
            tpp_org_code = re.sub(r"romn\/|\.xml", "", self.cst_file)
            return (
                f"https://tipitakapali.org/book/{tpp_org_code}#para{self.cst_paranum}"
            )
        else:
            return None

    @cached_property
    def sutta_info_count(self) -> int:
        all_names: set[str] = {self.dpd_sutta}
        if self.dpd_sutta_var:
            for alias in self.dpd_sutta_var.split(";"):
                alias = alias.strip()
                if alias:
                    all_names.add(alias)
        db_session = object_session(self)
        if db_session is None:
            return 0
        return (
            db_session.query(DpdHeadword)
            .filter(DpdHeadword.lemma_1.in_(all_names))
            .count()
        )

    @cached_property
    def sutta_codes_list(self) -> list[str]:
        from tools.sutta_codes import make_list_of_sutta_codes

        return make_list_of_sutta_codes(self)

    @cached_property
    def is_samyutta(self) -> bool:
        if not (self.dpd_sutta and self.dpd_code):
            return False
        if "." in self.dpd_code or "-" in self.dpd_code:
            return False
        base = re.sub(r" \d+$", "", self.dpd_sutta)
        return base.endswith("saṃyutta")

    @cached_property
    def is_nipata(self) -> bool:
        if not (self.dpd_sutta and self.dpd_code):
            return False
        if "." in self.dpd_code or "-" in self.dpd_code:
            return False
        names = [self.dpd_sutta, self.dpd_sutta_var]
        return any("nipāta" in name for name in names if name)

    @cached_property
    def is_vagga(self) -> bool:
        names = [self.dpd_sutta, self.dpd_sutta_var]
        if any("vagga" in name or "vaggo" in name for name in names if name):
            return True
        return "-" in self.dpd_code and bool(
            self.cst_vagga or self.sc_vagga or self.bjt_vagga
        )

    @cached_property
    def is_pannasaka(self) -> bool:
        names = [self.dpd_sutta, self.dpd_sutta_var]
        return any(
            name and ("paṇṇāsapāḷi" in name or "paṇṇāsaka" in name) for name in names
        )

    @cached_property
    def dv_exists(self) -> bool:
        if (
            self.dv_main_theme
            or self.dv_subtopic
            or self.dv_stage
            or self.dv_training
            or self.dv_aspect
            or self.dv_teacher
            or self.dv_audience
            or self.dv_method
            or self.dv_length
            or self.dv_prominence
            or self.dv_nikayas_parallels
            or self.dv_āgamas_parallels
            or self.dv_taisho_parallels
            or self.dv_sanskrit_parallels
            or self.dv_vinaya_parallels
            or self.dv_others_parallels
            or self.dv_partial_parallels_nā
            or self.dv_partial_parallels_all
            or self.dv_summary
            or self.dv_key_excerpt1
            or self.dv_key_excerpt2
            or self.dv_similes
            or self.dv_suggested_suttas
        ):
            return True
        else:
            return False

    @cached_property
    def dv_parallels_exists(self) -> bool:
        if (
            self.dv_nikayas_parallels
            or self.dv_āgamas_parallels
            or self.dv_taisho_parallels
            or self.dv_sanskrit_parallels
            or self.dv_vinaya_parallels
            or self.dv_others_parallels
            or self.dv_partial_parallels_nā
            or self.dv_partial_parallels_all
        ):
            return True
        else:
            return False

    def __repr__(self) -> str:
        return f"SuttaInfo: {self.dpd_code} {self.dpd_sutta}"

    @cached_property
    def bjt_github_link(self):
        if self.bjt_filename:
            return f"https://github.com/pathnirvana/tipitaka.lk/blob/master/public/static/text/{self.bjt_filename}.json"
        else:
            return None

    @cached_property
    def bjt_tipitaka_lk_link(self):
        if self.bjt_web_code:
            return f"https://tipitaka.lk/{self.bjt_web_code}"
        else:
            return None

    @cached_property
    def bjt_open_tipitaka_lk_link(self):
        if self.bjt_web_code:
            return f"https://open.tipitaka.lk/latn/{self.bjt_web_code}"
        else:
            return None


@lru_cache(maxsize=1)
def _load_sutta_alias_map() -> dict[str, str]:
    """Return a dict mapping every sutta name (canonical + aliases) to its canonical dpd_sutta key."""
    from db.db_helpers import get_db_session
    from tools.paths import ProjectPaths

    pth = ProjectPaths()
    with get_db_session(pth.dpd_db_path) as db:
        rows = db.query(SuttaInfo.dpd_sutta, SuttaInfo.dpd_sutta_var).all()
    result: dict[str, str] = {}
    for dpd_sutta, dpd_sutta_var in rows:
        result[dpd_sutta] = dpd_sutta
        if dpd_sutta_var:
            for alias in dpd_sutta_var.split(";"):
                alias = alias.strip()
                if alias:
                    result[alias] = dpd_sutta
    return result


# aksharamukha's convert_default() rescans PreProcess/PostProcess via
# inspect.getmembers() on every transliterate.process() call in the whole
# project (lemma_ipa below, tools/translit.py, tools/sinhala_tools.py,
# audio/bhashini_class.py), regardless of whether pre/post options are
# passed. Neither module defines functions dynamically, so the scan result
# is constant for the process lifetime; caching it benefits every caller.
# pyrefly: ignore  # lru_cache collapses getmembers' overloads; correct at runtime
transliterate.getmembers = lru_cache(maxsize=None)(inspect.getmembers)


@lru_cache(maxsize=None)
def _lemma_ipa_transliterate(lemma_clean: str) -> str:
    return str(transliterate.process("IASTPali", "IPA", lemma_clean))


class DpdHeadword(Base):
    __tablename__ = "dpd_headwords"

    id: Mapped[int] = mapped_column(primary_key=True)
    lemma_1: Mapped[str] = mapped_column(
        ForeignKey("sutta_info.dpd_sutta"), unique=True, default=""
    )
    lemma_2: Mapped[str] = mapped_column(default="")
    pos: Mapped[str] = mapped_column(default="")
    grammar: Mapped[str] = mapped_column(default="")
    derived_from: Mapped[str] = mapped_column(default="")
    neg: Mapped[str] = mapped_column(default="")
    verb: Mapped[str] = mapped_column(default="")
    trans: Mapped[str] = mapped_column(default="")
    plus_case: Mapped[str] = mapped_column(default="")

    meaning_1: Mapped[str] = mapped_column(default="")
    meaning_lit: Mapped[str] = mapped_column(default="")
    meaning_2: Mapped[str] = mapped_column(default="")

    non_ia: Mapped[str] = mapped_column(default="")
    sanskrit: Mapped[str] = mapped_column(default="")

    root_key: Mapped[str] = mapped_column(ForeignKey("dpd_roots.root"), default="")
    root_sign: Mapped[str] = mapped_column(default="")
    root_base: Mapped[str] = mapped_column(default="")

    family_root: Mapped[str] = mapped_column(default="")
    family_word: Mapped[str] = mapped_column(
        ForeignKey("family_word.word_family"), default=""
    )
    family_compound: Mapped[str] = mapped_column(default="")
    family_idioms: Mapped[str] = mapped_column(default="")
    family_set: Mapped[str] = mapped_column(default="")

    construction: Mapped[str] = mapped_column(default="")
    derivative: Mapped[str] = mapped_column(default="")
    suffix: Mapped[str] = mapped_column(default="")
    phonetic: Mapped[str] = mapped_column(default="")
    compound_type: Mapped[str] = mapped_column(default="")
    compound_construction: Mapped[str] = mapped_column(default="")
    non_root_in_comps: Mapped[str] = mapped_column(default="")

    source_1: Mapped[str] = mapped_column(default="")
    sutta_1: Mapped[str] = mapped_column(default="")
    example_1: Mapped[str] = mapped_column(default="")

    source_2: Mapped[str] = mapped_column(default="")
    sutta_2: Mapped[str] = mapped_column(default="")
    example_2: Mapped[str] = mapped_column(default="")

    antonym: Mapped[str] = mapped_column(default="")
    synonym: Mapped[str] = mapped_column(default="")
    # TODO DELETE ON NEXT DB MODEL CHANGE — data migrated to var_text on
    # 2026-07-25 (scripts/fix/variant_to_var_text.py); the column is now always
    # empty. Drop it along with variant_list, the gui2 remnants, and the
    # `variant` branches in the exporters and templates.
    variant: Mapped[str] = mapped_column(default="")
    var_phonetic: Mapped[str] = mapped_column(default="")
    var_text: Mapped[str] = mapped_column(default="")
    commentary: Mapped[str] = mapped_column(default="")
    notes: Mapped[str] = mapped_column(default="")
    cognate: Mapped[str] = mapped_column(default="")
    link: Mapped[str] = mapped_column(default="")
    origin: Mapped[str] = mapped_column(default="")

    stem: Mapped[str] = mapped_column(default="")
    pattern: Mapped[str] = mapped_column(
        ForeignKey("inflection_templates.pattern"), default=""
    )

    created_at: Mapped[Optional[DateTime]] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[Optional[DateTime]] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    # derived data

    inflections: Mapped[str] = mapped_column(default="")
    inflections_api_ca_eva_iti: Mapped[str] = mapped_column(default="")
    inflections_sinhala: Mapped[str] = mapped_column(default="")
    inflections_devanagari: Mapped[str] = mapped_column(default="")
    inflections_thai: Mapped[str] = mapped_column(default="")
    inflections_html: Mapped[str] = mapped_column(default="")
    freq_data: Mapped[str] = mapped_column(default="")
    freq_html: Mapped[str] = mapped_column(default="")
    ebt_count: Mapped[int] = mapped_column(default=0, server_default="0")

    # pali_root
    rt: Mapped[DpdRoot] = relationship(uselist=False)

    fr = relationship(
        "FamilyRoot",
        primaryjoin=and_(
            root_key == foreign(FamilyRoot.root_key),
            family_root == foreign(FamilyRoot.root_family),
        ),
        uselist=False,
        sync_backref=False,
    )

    #  FamilyWord
    fw = relationship("FamilyWord", uselist=False)

    # inflection templates
    it: Mapped[InflectionTemplates] = relationship()

    # sutta info
    @cached_property
    def su(self) -> "SuttaInfo | None":
        alias_map = _load_sutta_alias_map()
        canonical = alias_map.get(self.lemma_1)
        if canonical is None:
            return None
        db_session = object_session(self)
        if db_session is None:
            return None
        return db_session.get(SuttaInfo, canonical)

    @hybrid_property
    def root_family_key(self):  # type:ignore
        if self.root_key and self.family_root:
            return f"{self.root_key} {self.family_root}"
        else:
            return ""

    @root_family_key.expression
    def root_family_key(cls):
        return case(
            (
                and_(cls.root_key != null(), cls.family_root != null()),  # type:ignore
                cls.root_key + " " + cls.family_root,
            ),
            else_="",
        )

    @cached_property
    def lemma_1_(self) -> str:
        return self.lemma_1.replace(" ", "_").replace(".", "_")

    @cached_property
    def lemma_link(self) -> str:
        return self.lemma_1.replace(" ", "%20")

    @cached_property
    def lemma_clean(self) -> str:
        return re.sub(r" \d.*$", "", self.lemma_1)

    @cached_property
    def lemma_number(self) -> str:
        """Extract the number portion from lemma_1 (e.g., '1.01' from 'dhamma 1.01')."""
        match = re.search(r" (\d+\.\d+)$", self.lemma_1)
        return match.group(1) if match else ""

    @cached_property
    def lemma_ipa(self) -> str:
        return _lemma_ipa_transliterate(self.lemma_clean)

    # meaning construction

    @cached_property
    def meaning_combo(self) -> str:
        """`meaning_1` if it exists, else `meaning_2`, plus `literal meaning` if it exists."""
        from tools.meaning_construction import make_meaning_combo

        return make_meaning_combo(self)

    @cached_property
    def meaning_combo_html(self) -> str:
        """`meaning_1` in bold tags if it exists, else `meaning_1`, plus `literal meaning` if it exists."""
        from tools.meaning_construction import make_meaning_combo_html

        return make_meaning_combo_html(self)

    @cached_property
    def root_base_clean(self) -> str:
        from tools.meaning_construction import clean_construction

        return clean_construction(self.root_base)

    @cached_property
    def construction_summary(self) -> str:
        from tools.meaning_construction import summarize_construction

        return summarize_construction(self)

    @cached_property
    def construction_clean(self) -> str:
        from tools.meaning_construction import clean_construction

        return clean_construction(self.construction)

    @cached_property
    def degree_of_completion_html(self) -> str:
        """How complete is a word's information?
        ✔ complete, meaning_1 and example.
        ◑ semi-complete, meaning_1 and no example.
        ✘ incomplete, meaning_2 and no example.
        Styled in gray html tags.
        """
        from tools.degree_of_completion import degree_of_completion

        return degree_of_completion(self)

    @cached_property
    def degree_of_completion(self) -> str:
        """How complete is a word's information?
        ✔ complete, meaning_1 and example.
        ◑ semi-complete, meaning_1 and no example.
        ✘ incomplete, meaning_2 and no example.
        Styled in plain text.
        """
        from tools.degree_of_completion import degree_of_completion

        return degree_of_completion(self, html=False)

    @cached_property
    def lemma_trad(self) -> str:
        from tools.lemma_traditional import make_lemma_trad

        return make_lemma_trad(self)

    @cached_property
    def lemma_trad_clean(self) -> str:
        from tools.lemma_traditional import make_lemma_trad_clean

        return make_lemma_trad_clean(self)

    # root

    @cached_property
    def root_clean(self) -> str:
        try:
            if self.root_key is None:
                return ""
            else:
                return re.sub(r" \d.*$", "", self.root_key)
        except Exception as e:
            print(f"{self.lemma_1}: {e}")
            return ""

    @cached_property
    def construction_line1(self) -> str:
        if self.construction:
            return re.sub("\n.*", "", self.construction)
        else:
            return ""

    @cached_property
    def construction_line1_clean(self) -> str:
        from tools.meaning_construction import clean_construction

        return clean_construction(self.construction_line1)

    @cached_property
    def construction_line1_clean_list(self) -> list[str]:
        return self.construction_line1_clean.split(" + ")

    @cached_property
    def family_compound_list(self) -> list:
        if self.family_compound:
            return self.family_compound.split(" ")
        else:
            return [self.lemma_clean]

    @cached_property
    def family_idioms_list(self) -> list:
        if self.family_idioms:
            return self.family_idioms.split(" ")
        else:
            return [self.lemma_clean]

    @cached_property
    def family_set_list(self) -> list:
        if self.family_set:
            return self.family_set.split("; ")
        else:
            return []

    @cached_property
    def root_count(self) -> int:
        db_session = object_session(self)
        if db_session is None:
            raise Exception("No db_session")

        return (
            db_session.query(DpdHeadword.id)
            .filter(DpdHeadword.root_key == self.root_key)
            .count()
        )

    @cached_property
    def pos_list(self) -> list:
        db_session = object_session(self)
        if db_session is None:
            raise Exception("No db_session")

        pos_db = db_session.query(DpdHeadword.pos).group_by(DpdHeadword.pos).all()
        return sorted([i.pos for i in pos_db])

    @cached_property
    def antonym_list(self) -> list:
        if self.antonym:
            return self.antonym.split(", ")
        else:
            return []

    @cached_property
    def synonym_list(self) -> list:
        if self.synonym:
            return self.synonym.split(", ")
        else:
            return []

    @cached_property
    def variant_list(self) -> list:
        if self.variant:
            return self.variant.split(", ")
        else:
            return []

    @cached_property
    def sanskrit_clean(self) -> str:
        sanskrit_clean = re.sub(r"\[.+\]", "", self.sanskrit)
        return sanskrit_clean.strip()

    # derived data properties

    @cached_property
    def inflections_list(self) -> list[str]:
        if self.inflections:
            return self.inflections.split(",")
        else:
            return []

    @cached_property
    def inflections_list_api_ca_eva_iti(self) -> list[str]:
        if self.inflections_api_ca_eva_iti:
            return self.inflections_api_ca_eva_iti.split(",")
        else:
            return []

    @cached_property
    def inflections_list_all(self) -> list[str]:
        all_inflections = []
        all_inflections.extend(self.inflections.split(","))
        all_inflections.extend(self.inflections_api_ca_eva_iti.split(","))
        return all_inflections

    @cached_property
    def inflections_sinhala_list(self) -> list[str]:
        if self.inflections_sinhala:
            return self.inflections_sinhala.split(",")
        else:
            return []

    @cached_property
    def inflections_devanagari_list(self) -> list[str]:
        if self.inflections_devanagari:
            return self.inflections_devanagari.split(",")
        else:
            return []

    @cached_property
    def inflections_thai_list(self) -> list[str]:
        if self.inflections_thai:
            return self.inflections_thai.split(",")
        else:
            return []

    @cached_property
    def freq_data_unpack(self) -> dict[str, str | list[int]]:
        if self.freq_data:
            return json.loads(self.freq_data)
        else:
            return {}

    # typst

    @cached_property
    def meaning_1_typst(self) -> str:
        return self.meaning_1.replace("*", r"\*")

    @cached_property
    def meaning_2_typst(self) -> str:
        return self.meaning_2.replace("*", r"\*")

    @cached_property
    def sanskrit_typst(self) -> str:
        return self.sanskrit.replace("[", r"\[").replace("]", r"\]")

    @cached_property
    def root_family_key_typst(self) -> str:
        return self.root_family_key.replace(" ", "_").replace("√", "")

    @cached_property
    def root_base_typst(self) -> str:
        return self.root_base.replace("*", "\\*")

    @cached_property
    def root_sign_typst(self) -> str:
        return self.root_sign.replace("*", "\\*")

    @cached_property
    def construction_typst(self) -> str:
        return self.construction.replace("\n", r"\ ").replace("*", "\\*")

    @cached_property
    def construction_summary_typst(self) -> str:
        from tools.meaning_construction import summarize_construction

        return summarize_construction(self).replace("*", "\\*")

    @cached_property
    def suffix_typst(self) -> str:
        return self.suffix.replace("*", "\\*")

    @cached_property
    def compound_construction_typst(self) -> str:
        return (
            self.compound_construction.replace("*", "\\*")
            .replace("<b>", "#strong[")
            .replace("</b>", "]")
        )

    @cached_property
    def compound_construction_txt(self) -> str:
        return self.compound_construction.replace("<b>", "").replace("</b>", "")

    @cached_property
    def phonetic_typst(self) -> str:
        return self.phonetic.replace("\n", r"\ ")

    @cached_property
    def phonetic_txt(self) -> str:
        return self.phonetic.replace("\n", r", ")

    @cached_property
    def commentary_typst(self) -> str:
        return (
            self.commentary.replace("\n", r"\ ")
            .replace("<b>", "#strong[")
            .replace("</b>", "]")
        )

    @cached_property
    def notes_typst(self) -> str:
        return (
            self.notes.replace("*", r"\*")
            .replace("\n", r"\ ")
            .replace("<b>", "#strong[")
            .replace("</b>", "]")
            .replace("<i>", "_")
            .replace("</i>", "_")
        )

    @cached_property
    def notes_txt(self) -> str:
        notes_clean = (
            self.notes.replace("\n", r" ")
            .replace("<b>", "")
            .replace("</b>", "")
            .replace("<i>", "")
            .replace("</i>", "")
        )
        return re.sub(r"\.$", "", notes_clean)

    @cached_property
    def cognate_typst(self) -> str:
        return self.cognate.replace("*", "\\*")

    @cached_property
    def link_typst(self) -> str:
        link_string: str = ""
        for website in self.link.split("\n"):
            link_string += f"""#link("{website}")\\n"""
        return link_string

    @cached_property
    def link_txt(self) -> str:
        return ", ".join(self.link.split("\n"))

    @cached_property
    def link_list(self) -> list[str]:
        return self.link.split("\n")

    @cached_property
    def example_1_typst(self) -> str:
        return (
            self.example_1.replace("\n", r"\ ")
            .replace("<b>", "#strong[")
            .replace("</b>", "]")
        )

    @cached_property
    def example_2_typst(self) -> str:
        return (
            self.example_2.replace("\n", r"\ ")
            .replace("<b>", "#strong[")
            .replace("</b>", "]")
        )

    @cached_property
    def sutta_1_typst(self) -> str:
        return self.sutta_1.replace("\n", ", ")

    @cached_property
    def sutta_2_typst(self) -> str:
        return self.sutta_2.replace("\n", ", ")

    # needs_button

    @cached_property
    def needs_sutta_info_button(self) -> int:
        from tools.cache_load import load_sutta_info_set

        sutta_info_set = load_sutta_info_set()
        return self.lemma_1 in sutta_info_set

    @cached_property
    def needs_audio_button(self) -> bool:
        from tools.cache_load import load_audio_set

        audio_set = load_audio_set()
        return self.lemma_clean in audio_set

    @cached_property
    def audio_male1(self) -> bool:
        from tools.cache_load import load_audio_dict

        return load_audio_dict().get(self.lemma_clean, (False, False, False))[0]

    @cached_property
    def audio_male2(self) -> bool:
        from tools.cache_load import load_audio_dict

        return load_audio_dict().get(self.lemma_clean, (False, False, False))[1]

    @cached_property
    def audio_female1(self) -> bool:
        from tools.cache_load import load_audio_dict

        return load_audio_dict().get(self.lemma_clean, (False, False, False))[2]

    @cached_property
    def needs_grammar_button(self) -> bool:
        return bool(self.meaning_1)

    @cached_property
    def needs_example_button(self) -> bool:
        return bool(self.meaning_1 and self.example_1 and not self.example_2)

    @cached_property
    def needs_examples_button(self) -> bool:
        return bool(self.meaning_1 and self.example_1 and self.example_2)

    @cached_property
    def needs_conjugation_button(self) -> bool:
        return bool(self.pos in CONJUGATIONS)

    @cached_property
    def needs_declension_button(self) -> bool:
        return bool(self.pos in DECLENSIONS)

    @cached_property
    def needs_root_family_button(self) -> bool:
        return bool(self.family_root)

    @cached_property
    def needs_word_family_button(self) -> bool:
        return bool(self.family_word)

    @cached_property
    def cf_set(self) -> frozenset[str]:
        from tools.cache_load import load_cf_set

        return load_cf_set()

    @cached_property
    def idioms_set(self) -> frozenset[str]:
        from tools.cache_load import load_idioms_set

        return load_idioms_set()

    @cached_property
    def needs_compound_family_button(self) -> bool:
        return bool(
            self.meaning_1
            and " " not in self.family_compound
            and "sandhi" not in self.pos
            and "idiom" not in self.pos
            and "?" not in self.compound_type
            and (
                any(item in self.cf_set for item in self.family_compound_list)
                or (
                    self.lemma_clean in self.cf_set  # type:ignore
                    and not self.family_compound
                )
            )
        )

        # alternative logic
        # i.meaning_1
        # and i.lemma_clean in cf_set)
        # or (
        #     i.meaning_1
        #     and i.family_compound
        #     and any(item in cf_set
        #         for item in i.family_compound_list))

    @cached_property
    def needs_compound_families_button(self) -> bool:
        return bool(
            self.meaning_1
            and " " in self.family_compound
            and "sandhi" not in self.pos
            and "idiom" not in self.pos
            and len(self.lemma_clean) < 30
            and (
                any(item in self.cf_set for item in self.family_compound_list)
                or (
                    self.lemma_clean in self.cf_set  # type:ignore
                    and not self.family_compound
                )
            )
        )

    @cached_property
    def needs_idioms_button(self) -> bool:
        return bool(
            self.meaning_1
            and (
                any(item in self.idioms_set for item in self.family_idioms_list)
                or (not self.family_idioms_list and self.lemma_clean in self.idioms_set)
            )
        )

    @cached_property
    def needs_set_button(self) -> bool:
        return bool(
            self.meaning_1 and self.family_set and len(self.family_set_list) == 1
        )

    @cached_property
    def needs_sets_button(self) -> bool:
        return bool(
            self.meaning_1 and self.family_set and len(self.family_set_list) > 1
        )

    @cached_property
    def needs_frequency_button(self) -> bool:
        return bool(self.pos not in EXCLUDE_FROM_FREQ)

    def __repr__(self) -> str:
        return f"""DpdHeadword: {self.id} {self.lemma_1} {self.pos} {self.meaning_1}"""


class FamilyCompound(Base):
    __tablename__ = "family_compound"
    compound_family: Mapped[str] = mapped_column(primary_key=True)
    html: Mapped[str] = mapped_column(default="")
    data: Mapped[str] = mapped_column(default="")
    count: Mapped[int] = mapped_column(default=0)

    # family_compound pack unpack
    def data_pack(self, list: list[str]) -> None:
        self.data = json.dumps(list, ensure_ascii=False, indent=1)

    @property
    def data_unpack(self) -> list[str]:
        return json.loads(self.data)

    def __repr__(self) -> str:
        return f"FamilyCompound: {self.compound_family} {self.count}"


class FamilyWord(Base):
    __tablename__ = "family_word"
    word_family: Mapped[str] = mapped_column(primary_key=True)
    html: Mapped[str] = mapped_column(default="")
    data: Mapped[str] = mapped_column(default="")
    count: Mapped[int] = mapped_column(default=0)

    dpd_headwords: Mapped[List["DpdHeadword"]] = relationship(
        "DpdHeadword", back_populates="fw"
    )

    # family_word pack unpack
    def data_pack(self, list: list[str]) -> None:
        self.data = json.dumps(list, ensure_ascii=False, indent=1)

    @property
    def data_unpack(self) -> list[str]:
        return json.loads(self.data)

    def __repr__(self) -> str:
        return f"FamilyWord: {self.word_family} {self.count}"


class FamilySet(Base):
    __tablename__ = "family_set"
    set: Mapped[str] = mapped_column(primary_key=True)
    html: Mapped[str] = mapped_column(default="")
    data: Mapped[str] = mapped_column(default="")
    count: Mapped[int] = mapped_column(default=0)

    # family_set pack unpack
    def data_pack(self, list: list[str]) -> None:
        self.data = json.dumps(list, ensure_ascii=False, indent=1)

    @property
    def data_unpack(self) -> list[str]:
        return json.loads(self.data)

    def __repr__(self) -> str:
        return f"FamilySet: {self.set} {self.count}"


class FamilyIdiom(Base):
    __tablename__ = "family_idiom"
    idiom: Mapped[str] = mapped_column(primary_key=True)
    html: Mapped[str] = mapped_column(default="")
    data: Mapped[str] = mapped_column(default="")
    count: Mapped[int] = mapped_column(default=0)

    # idioms data pack unpack
    def data_pack(self, list: list[str]) -> None:
        self.data = json.dumps(list, ensure_ascii=False, indent=1)

    @property
    def data_unpack(self) -> list[str]:
        return json.loads(self.data)

    def __repr__(self) -> str:
        return f"FamilyIdiom: {self.idiom} {self.count}"


class BoldDefinition(Base):
    __tablename__ = "bold_definitions"

    id: Mapped[int] = mapped_column(primary_key=True)
    file_name: Mapped[str] = mapped_column(default="")
    ref_code: Mapped[str] = mapped_column(default="")
    nikaya: Mapped[str] = mapped_column(default="")
    book: Mapped[str] = mapped_column(default="")
    title: Mapped[str] = mapped_column(default="")
    subhead: Mapped[str] = mapped_column(default="")
    bold: Mapped[str] = mapped_column(default="")
    bold_end: Mapped[str] = mapped_column(default="")
    commentary: Mapped[str] = mapped_column(default="")

    def update_bold_definition(
        self,
        file_name,
        ref_code,
        nikaya,
        book,
        title,
        subhead,
        bold,
        bold_end,
        commentary,
    ):
        self.file_name = file_name
        self.ref_code = ref_code
        self.nikaya = nikaya
        self.book = book
        self.title = title
        self.subhead = subhead
        self.bold = bold
        self.bold_end = bold_end
        self.commentary = commentary

    def __repr__(self) -> str:
        return f"""
{"file_name":<20}{self.file_name}
{"ref_code":<20}{self.ref_code}
{"nikaya":<20}{self.nikaya}
{"book":<20}{self.book}
{"title":<20}{self.title}
{"subhead":<20}{self.subhead}
{"bold":<20}{self.bold}
{"bold_end":<20}{self.bold_end}
{"commentary":<20}{self.commentary}
"""
