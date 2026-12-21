"""Testovi pretrage i evaluacija na fiksnom skupu pitanja."""

import pytest

from asistent.dokumenti import Isjecak
from asistent.evaluacija import evaluiraj
from asistent.pretraga import TfidfPretrazivac


def isjecak(dok: str, tekst: str) -> Isjecak:
    return Isjecak(dok, dok, f"https://{dok}.me", tekst, 0)


def test_pretraga_nalazi_relevantan_isjecak_uprkos_padezima() -> None:
    p = TfidfPretrazivac(min_slicnost=0.0)
    p.indeksiraj(
        [
            isjecak("boravak", "Privremeni boravak stranaca odobrava Ministarstvo."),
            isjecak("karta", "Lična karta važi deset godina."),
        ]
    )
    rezultati = p.pretrazi("Kako se dobija privremenog boravka?", k=2)
    assert rezultati[0].isjecak.dokument_id == "boravak"
    assert rezultati[0].slicnost > rezultati[-1].slicnost


def test_nebitan_upit_ne_vraca_nista() -> None:
    p = TfidfPretrazivac(min_slicnost=0.2)
    p.indeksiraj([isjecak("karta", "Lična karta važi deset godina.")])
    assert p.pretrazi("xyzzy qwrtp", k=3) == []


def test_pretraga_prije_indeksiranja_baca_gresku() -> None:
    with pytest.raises(RuntimeError):
        TfidfPretrazivac().pretrazi("bilo šta", k=1)


def test_indeksiranje_praznog_spiska_baca_gresku() -> None:
    with pytest.raises(ValueError):
        TfidfPretrazivac().indeksiraj([])


def test_evaluacija_na_skupu_pitanja_prelazi_prag() -> None:
    # Prag, ne tačna vrijednost: test ne pada zbog sitnih promjena korpusa.
    rezultat = evaluiraj(TfidfPretrazivac())
    assert rezultat.broj_pitanja >= 20
    assert rezultat.pogodak_k >= 0.9, rezultat.promasaji
    assert rezultat.pogodak_1 >= 0.7
