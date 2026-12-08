from pathlib import Path

import pytest

from mp1.izvjestavaci import DatotekaIzvjestavac
from mp1.izvori import CsvIzvor
from mp1.modeli import Izvjestaj, Rezervacija
from mp1.servis import ObracunServis, izracunaj_iznos


class LazniIzvor:
    """Zamjenski izvor: vraća rezervacije iz memorije, bez datoteke."""

    def __init__(self, rezervacije: list[Rezervacija]) -> None:
        self.rezervacije = rezervacije

    def ucitaj(self) -> list[Rezervacija]:
        return self.rezervacije


class LazniIzvjestavac:
    """Zamjenski izvještavač: samo pamti šta je dobio."""

    def __init__(self) -> None:
        self.primljeni: list[Izvjestaj] = []

    def posalji(self, izvjestaj: Izvjestaj) -> None:
        self.primljeni.append(izvjestaj)


@pytest.fixture
def rezervacije() -> list[Rezervacija]:
    return [Rezervacija("Marko", 3, 80.0), Rezervacija("Ana", 1, 120.0)]


def test_iznosi_po_gostu(rezervacije: list[Rezervacija]) -> None:
    servis = ObracunServis(LazniIzvor(rezervacije), [])
    assert servis.napravi_izvjestaj().stavke == [("Marko", 240.0), ("Ana", 120.0)]


def test_ukupan_iznos(rezervacije: list[Rezervacija]) -> None:
    servis = ObracunServis(LazniIzvor(rezervacije), [])
    assert servis.napravi_izvjestaj().ukupno == pytest.approx(360.0)


def test_svi_izvjestavaci_dobijaju_isti_izvjestaj(rezervacije: list[Rezervacija]) -> None:
    prvi, drugi = LazniIzvjestavac(), LazniIzvjestavac()
    rezultat = ObracunServis(LazniIzvor(rezervacije), [prvi, drugi]).obradi()
    assert prvi.primljeni == [rezultat]
    assert drugi.primljeni == [rezultat]


def test_prazan_izvor_daje_nulu() -> None:
    izvjestavac = LazniIzvjestavac()
    rezultat = ObracunServis(LazniIzvor([]), [izvjestavac]).obradi()
    assert rezultat.ukupno == 0
    assert len(izvjestavac.primljeni) == 1


@pytest.mark.parametrize("rez", [Rezervacija("X", 0, 50.0), Rezervacija("X", 2, -1.0)])
def test_neispravna_rezervacija(rez: Rezervacija) -> None:
    with pytest.raises(ValueError):
        izracunaj_iznos(rez)


def test_csv_izvor(tmp_path: Path) -> None:
    datoteka = tmp_path / "rez.csv"
    datoteka.write_text("gost,noci,cijena_noci\nMarko,3,80\n", encoding="utf-8")
    assert CsvIzvor(datoteka).ucitaj() == [Rezervacija("Marko", 3, 80.0)]


def test_csv_izvor_neispravan_red(tmp_path: Path) -> None:
    datoteka = tmp_path / "rez.csv"
    datoteka.write_text("gost,noci,cijena_noci\nMarko,tri,80\n", encoding="utf-8")
    with pytest.raises(ValueError, match="liniji 2"):
        CsvIzvor(datoteka).ucitaj()


def test_datoteka_izvjestavac(tmp_path: Path) -> None:
    izlaz = tmp_path / "izvjestaj.txt"
    DatotekaIzvjestavac(izlaz).posalji(Izvjestaj([("Ana", 120.0)]))
    assert izlaz.read_text(encoding="utf-8") == "Ana: 120.00 EUR\nUKUPNO: 120.00 EUR"
