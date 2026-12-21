# ruff: noqa: E402

import sys
import types

import pytest

_aksharamukha = types.ModuleType("aksharamukha")
setattr(
    _aksharamukha,
    "transliterate",
    types.SimpleNamespace(process=lambda *args, **kwargs: ""),
)
sys.modules.setdefault("aksharamukha", _aksharamukha)

from db.models import SuttaInfo


def test_sutta_info_marks_sn_collection_as_samyutta() -> None:
    su = SuttaInfo()
    su.dpd_sutta = "devatāsaṃyutta"
    su.dpd_code = "SN1"

    assert su.is_samyutta is True
    assert su.is_vagga is False


def test_sutta_info_marks_vagga_samyuttapali_as_vagga() -> None:
    su = SuttaInfo()
    su.dpd_sutta = "sagāthāvaggasaṃyuttapāḷi"
    su.dpd_code = "SN1-11"
    su.sc_vagga = "1. Naḷavagga"

    assert su.is_samyutta is False
    assert su.is_vagga is True


def test_sutta_info_s_4nt_link_dn_mn_are_per_sutta_pages() -> None:
    su = SuttaInfo()
    su.sc_code = "MN125"
    assert su.s_4nt_link == "https://s.4nt.org/mn/mn125/index.html"

    su = SuttaInfo()
    su.sc_code = "DN24"
    assert su.s_4nt_link == "https://s.4nt.org/dn/dn24/index.html"


def test_sutta_info_s_4nt_link_sn_links_to_exact_sutta_anchor() -> None:
    su = SuttaInfo()
    su.dpd_code = "SN1.1"
    su.sc_code = "SN1.1"

    assert su.s_4nt_link == "https://s.4nt.org/sn/sn1/index.html#sn1.1"


def test_sutta_info_s_4nt_link_an_links_to_exact_sutta_anchor() -> None:
    su = SuttaInfo()
    su.dpd_code = "AN3.65"
    su.sc_code = "AN3.65"

    assert su.s_4nt_link == "https://s.4nt.org/an/an3/index.html#an3.65"


def test_sutta_info_s_4nt_link_an_bare_nipata_code_links_to_own_container() -> None:
    su = SuttaInfo()
    su.sc_code = "AN5"

    assert su.s_4nt_link == "https://s.4nt.org/an/an5/index.html"


def test_sutta_info_s_4nt_link_range_code_that_is_itself_a_real_anchor() -> None:
    su = SuttaInfo()
    su.dpd_code = "SN39.1-15"
    su.sc_code = "SN39.1-15"

    assert su.s_4nt_link == "https://s.4nt.org/sn/sn39/index.html#sn39.1-15"


def test_sutta_info_s_4nt_link_sn_peyyala_range_override() -> None:
    su = SuttaInfo()
    su.dpd_code = "SN23.23"
    su.sc_code = "SN23.23"

    assert su.s_4nt_link == "https://s.4nt.org/sn/sn23/index.html#sn23.23-33"


def test_sutta_info_s_4nt_link_an_peyyala_range_override() -> None:
    su = SuttaInfo()
    su.dpd_code = "AN3.156"
    su.sc_code = "AN3.156"

    assert su.s_4nt_link == "https://s.4nt.org/an/an3/index.html#an3.156-162"


def test_sutta_info_s_4nt_link_vagga_row_links_to_first_sutta_of_range() -> None:
    su = SuttaInfo()
    su.dpd_code = "SN12-21"
    su.dpd_sutta = "buddhavaggasaṃyutta"
    su.sc_code = "SN12.1"
    su.sc_vagga = "1. Buddhavagga"

    assert su.is_vagga is True
    assert su.s_4nt_link == "https://s.4nt.org/sn/sn12/index.html#sn12.1"


def test_sutta_info_s_4nt_link_dhp_vagga_range_override_anchors_first_verse() -> None:
    su = SuttaInfo()
    su.sc_code = "DHP90-00"

    assert su.s_4nt_link == "https://s.4nt.org/kn/dhp/index.html#dhp90"


def test_sutta_info_s_4nt_link_kn_books_link_to_exact_sutta_anchor() -> None:
    for sc_code, expected_book in [
        ("KP1", "kp"),
        ("UD1.1", "ud"),
        ("ITI1", "iti"),
        ("SNP1.1", "snp"),
        ("THAG1.1", "thag"),
        ("THIG1.1", "thig"),
        ("JA1", "ja"),
    ]:
        su = SuttaInfo()
        su.sc_code = sc_code
        assert (
            su.s_4nt_link
            == f"https://s.4nt.org/kn/{expected_book}/index.html#{sc_code.lower()}"
        )


def test_sutta_info_s_4nt_link_none_for_unknown_book() -> None:
    su = SuttaInfo()
    su.sc_code = "VIN1"

    assert su.s_4nt_link is None


def test_sutta_info_s_4nt_link_none_without_sc_code() -> None:
    su = SuttaInfo()

    assert su.s_4nt_link is None


@pytest.mark.parametrize(
    "sc_code, expected",
    [
        ("MN1", "mn1"),
        ("SN1.1", "sn1.1"),
        ("SN39.1-15", "sn39.1-15"),
        ("DHP383-423", "dhp383-423"),
        ("THIG16.1", "thig16.1"),
    ],
)
def test_sutta_info_dhamma_gift_lowercases_the_sutta_code(
    sc_code: str, expected: str
) -> None:
    su = SuttaInfo()
    su.sc_code = sc_code

    assert su.dhamma_gift == f"https://dhamma.gift/{expected}"


def test_sutta_info_dhamma_gift_none_without_sc_code() -> None:
    su = SuttaInfo()

    assert su.dhamma_gift is None


# One live row carries an empty-string sc_code rather than NULL.
def test_sutta_info_dhamma_gift_none_for_empty_sc_code() -> None:
    su = SuttaInfo()
    su.sc_code = ""

    assert su.dhamma_gift is None


@pytest.mark.parametrize(
    "sc_code, expected",
    [
        ("AN2.1-10", "AN"),
        ("AN1.1-10", "AN"),
        ("AN2.11-20", "AN"),
        ("SN12.1-10", "SN"),
        ("SN39.1-15", "SN"),
        ("AN3.1", "AN"),
        ("SN1.1", "SN"),
        ("MN1", "MN"),
        ("DN1", "DN"),
        ("SNP1.1", "SNP"),
        ("THAG1.1", "THAG"),
        ("ITI1", "ITI"),
        ("DHP1-20", "DHP"),
        ("DHP90-00", "DHP"),
        ("UD1.1", "UD"),
    ],
)
def test_sutta_info_sc_book_code_is_only_the_leading_letters(
    sc_code: str, expected: str
) -> None:
    su = SuttaInfo()
    su.sc_code = sc_code

    assert su.sc_book_code == expected


def test_sutta_info_tbw_range_code_has_no_hyphen_in_book_folder() -> None:
    su = SuttaInfo()
    su.book_code = "AN"
    su.sc_code = "AN2.1-10"

    assert su.tbw == "https://thebuddhaswords.net/an/an2.1-10.html"
    assert su.tbw_legacy == "https://f.dhamma.gift/bw/an/an2.1-10.html"


def test_sutta_info_sc_vagga_link_samyutta_with_range_sc_code() -> None:
    su = SuttaInfo()
    su.dpd_code = "SN39"
    su.dpd_sutta = "sāmaṇḍakasaṃyutta"
    su.sc_code = "SN39.1-15"

    assert su.is_samyutta is True
    assert (
        su.sc_vagga_link
        == "https://suttacentral.net/pitaka/sutta/linked/sn/sn-salayatanavaggasamyutta/sn39"
    )


def test_sutta_info_sc_now_link_is_the_lowercased_english_sujato_page() -> None:
    su = SuttaInfo()
    su.sc_code = "SN12.2"
    assert su.sc_now_link == "https://suttacentral.now/sn12.2/en/sujato"


def test_sutta_info_sc_now_link_is_none_without_sc_code() -> None:
    su = SuttaInfo()
    assert su.sc_now_link is None
    su.sc_code = ""
    assert su.sc_now_link is None
