"""Testovi učitavanja i sječenja dokumenata."""

from pathlib import Path

import pytest

from asistent.dokumenti import Dokument, iseci, procitaj_dokument, ucitaj_korpus
from asistent.konfiguracija import PODRAZUMIJEVANI_KORPUS


def test_korpus_se_ucitava_i_svaki_dokument_ima_zvanican_izvor() -> None:
    dokumenti = ucitaj_korpus(PODRAZUMIJEVANI_KORPUS)
    assert len(dokumenti) >= 9
    for d in dokumenti:
        assert d.izvor.startswith("https://"), d.id
        assert "gov.me" in d.izvor, d.id
        assert d.tekst


def test_zaglavlje_se_ispravno_cita(tmp_path: Path) -> None:
    p = tmp_path / "test.md"
    p.write_text("---\nnaslov: Naslov\nizvor: https://x.me\nprovjereno: 2026-12-21\n---\nTekst.")
    d = procitaj_dokument(p)
    assert (d.id, d.naslov, d.izvor, d.tekst) == ("test", "Naslov", "https://x.me", "Tekst.")


@pytest.mark.parametrize(
    "sadrzaj",
    [
        "bez zaglavlja",
        "---\nnaslov: A\n---\ntekst",
        "---\nnaslov: A\nizvor: \nprovjereno: x\n---\nt",
    ],
)
def test_neispravno_zaglavlje_baca_gresku(tmp_path: Path, sadrzaj: str) -> None:
    p = tmp_path / "los.md"
    p.write_text(sadrzaj)
    with pytest.raises(ValueError):
        procitaj_dokument(p)


def test_prazan_folder_baca_gresku(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        ucitaj_korpus(tmp_path)


def test_isjecanje_cuva_pasuse_i_postuje_granicu() -> None:
    pasusi = [" ".join(["rijec"] * 50) + f" kraj{i}" for i in range(5)]
    d = Dokument("d", "Naslov", "https://x.me", "2026-12-21", "\n\n".join(pasusi))
    isjecci = iseci(d, max_rijeci=120)
    assert len(isjecci) == 3  # 2 + 2 + 1 pasus
    assert all(i.tekst.startswith("Naslov\n") for i in isjecci)
    assert [i.redni_broj for i in isjecci] == [0, 1, 2]
    spojeno = " ".join(i.tekst for i in isjecci)
    assert all(f"kraj{i}" in spojeno for i in range(5))  # ništa nije izgubljeno
