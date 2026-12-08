"""Testovi za Mini projekat 1. Većina koristi zamjenski izvor (bez datoteka)."""

from pathlib import Path

import pytest

from mp1.izvjestavaci import DatotekaIzvjestavac
from mp1.izvori import CsvIzvor
from mp1.modeli import Izvjestaj, Rezervacija
from mp1.obracun import iznos, prosjecna_cijena
from mp1.servis import ObracunServis
from mp1.tarife import Sezonska, Standardna


class LazniIzvor:
    """Zamjenski izvor podataka: vraća rezervacije iz memorije."""

    def __init__(self, rezervacije: list[Rezervacija]) -> None:
        self.rezervacije = rezervacije
        self.broj_poziva = 0

    def ucitaj(self) -> list[Rezervacija]:
        self.broj_poziva += 1
        return self.rezervacije


class LazniIzvjestavac:
    """Zamjenski izvještavač: samo pamti šta je dobio."""

    def __init__(self) -> None:
        self.primljeni: list[Izvjestaj] = []

    def posalji(self, izvjestaj: Izvjestaj) -> None:
        self.primljeni.append(izvjestaj)


@pytest.fixture
def rezervacije() -> list[Rezervacija]:
    # isti podaci kao u originalnom skriptu
    return [Rezervacija("Ana", 3, 80), Rezervacija("Marko", 5, 65), Rezervacija("Ivana", 2, 120)]


# --- servis sa zamjenskim izvorom ---------------------------------------------


def test_ukupno_isto_kao_u_originalu(rezervacije: list[Rezervacija]) -> None:
    izvjestaj = ObracunServis(LazniIzvor(rezervacije)).napravi_izvjestaj()
    assert izvjestaj.ukupno == pytest.approx(805.0)


def test_iznosi_po_gostu(rezervacije: list[Rezervacija]) -> None:
    izvjestaj = ObracunServis(LazniIzvor(rezervacije)).napravi_izvjestaj()
    assert izvjestaj.stavke == [("Ana", 240.0), ("Marko", 325.0), ("Ivana", 240.0)]


def test_skupa_nocenja_po_pragu(rezervacije: list[Rezervacija]) -> None:
    # original je u komentaru tvrdio ['Marko'], a stvarno vraća sva tri imena (>= 240)
    assert ObracunServis(LazniIzvor(rezervacije)).napravi_izvjestaj().skupa_nocenja == [
        "Ana",
        "Marko",
        "Ivana",
    ]
    servis = ObracunServis(LazniIzvor(rezervacije), prag_skupo=300)
    assert servis.napravi_izvjestaj().skupa_nocenja == ["Marko"]


def test_sezonska_tarifa_kroz_servis(rezervacije: list[Rezervacija]) -> None:
    servis = ObracunServis(LazniIzvor(rezervacije), tarifa=Sezonska())
    assert servis.napravi_izvjestaj().ukupno == pytest.approx(805.0 * 1.3)


def test_svi_izvjestavaci_dobijaju_izvjestaj(rezervacije: list[Rezervacija]) -> None:
    izvor, prvi, drugi = LazniIzvor(rezervacije), LazniIzvjestavac(), LazniIzvjestavac()
    rezultat = ObracunServis(izvor, [prvi, drugi]).obradi()
    assert prvi.primljeni == [rezultat]
    assert drugi.primljeni == [rezultat]
    assert izvor.broj_poziva == 1


def test_prazan_izvor_javlja_gresku() -> None:
    with pytest.raises(ValueError, match="Nema ostvarenih noći"):
        ObracunServis(LazniIzvor([])).napravi_izvjestaj()


# --- pravila obračuna ---------------------------------------------------------


@pytest.mark.parametrize(
    ("popust", "ocekivano"),
    [(0.0, 240.0), (0.1, 216.0), (1.0, 0.0)],
)
def test_iznos_sa_popustom(popust: float, ocekivano: float) -> None:
    assert iznos(Rezervacija("Ana", 3, 80, popust), Standardna()) == pytest.approx(ocekivano)


def test_tarife_vracaju_float() -> None:
    # original: obracun(3, 100, Standardna()) je vraćao int 300 umjesto 300.0
    rez = Rezervacija("Ana", 3, 100)
    assert iznos(rez, Standardna()) == 300.0
    assert isinstance(iznos(rez, Standardna()), float)
    assert iznos(rez, Sezonska()) == pytest.approx(390.0)


def test_prosjecna_cijena_ponderisana() -> None:
    # isti slučaj kao test_prosjek iz originala: (2*100 + 2*50) / 4 = 75
    assert prosjecna_cijena([Rezervacija("Ana", 2, 100), Rezervacija("Marko", 2, 50)]) == 75.0


@pytest.mark.parametrize(
    "argumenti",
    [("", 2, 80, 0.0), ("Ana", 0, 80, 0.0), ("Ana", 2, -1, 0.0), ("Ana", 2, 80, 1.5)],
)
def test_neispravna_rezervacija(argumenti: tuple[str, int, float, float]) -> None:
    with pytest.raises(ValueError):
        Rezervacija(*argumenti)


# --- konkretni izvor i izvještavač (preko privremenih datoteka) --------------


def test_csv_izvor(tmp_path: Path) -> None:
    datoteka = tmp_path / "r.csv"
    datoteka.write_text("gost,noci,cijena_noci\nAna,2,100\nMarko,2,50\n", encoding="utf-8")
    assert CsvIzvor(datoteka).ucitaj() == [Rezervacija("Ana", 2, 100), Rezervacija("Marko", 2, 50)]


def test_csv_izvor_neispravan_red(tmp_path: Path) -> None:
    datoteka = tmp_path / "r.csv"
    datoteka.write_text("gost,noci,cijena_noci\nAna,dvije,100\n", encoding="utf-8")
    with pytest.raises(ValueError, match="liniji 2"):
        CsvIzvor(datoteka).ucitaj()


def test_datoteka_izvjestavac(tmp_path: Path) -> None:
    izlaz = tmp_path / "izvjestaj.txt"
    DatotekaIzvjestavac(izlaz).posalji(Izvjestaj([("Ana", 120.0)], 60.0, ["Ana"]))
    assert izlaz.read_text(encoding="utf-8").splitlines()[:2] == [
        "Ana: 120.00 EUR",
        "UKUPNO: 120.00 EUR",
    ]
