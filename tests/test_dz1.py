from pathlib import Path

import pytest

from dz1.prosjecna_cijena import prosjecna_cijena


def napravi_csv(folder: Path, sadrzaj: str) -> Path:
    putanja = folder / "rez.csv"
    putanja.write_text(sadrzaj, encoding="utf-8")
    return putanja


def test_ponderisani_prosjek(tmp_path: Path) -> None:
    # (3*80 + 1*120 + 6*60) / 10 = 720 / 10 = 72.0
    p = napravi_csv(tmp_path, "gost,noci,cijena_noci\nMarko,3,80\nAna,1,120\nIvan,6,60\n")
    assert prosjecna_cijena(p) == pytest.approx(72.0)


def test_razlikuje_se_od_obicnog_prosjeka(tmp_path: Path) -> None:
    # obični prosjek bi bio (100 + 50) / 2 = 75, ponderisani je (1*100 + 4*50) / 5 = 60
    p = napravi_csv(tmp_path, "gost,noci,cijena_noci\nA,1,100\nB,4,50\n")
    assert prosjecna_cijena(p) == pytest.approx(60.0)


def test_prazna_datoteka(tmp_path: Path) -> None:
    p = napravi_csv(tmp_path, "")
    with pytest.raises(ValueError, match="prazna"):
        prosjecna_cijena(p)


def test_samo_zaglavlje(tmp_path: Path) -> None:
    p = napravi_csv(tmp_path, "gost,noci,cijena_noci\n")
    with pytest.raises(ValueError, match="Nema rezervacija"):
        prosjecna_cijena(p)


@pytest.mark.parametrize(
    "red",
    ["Marko,tri,80", "Marko,3,", "Marko,0,80", "Marko,-2,80", "Marko,3,-10", ",3,80"],
)
def test_neispravni_podaci(tmp_path: Path, red: str) -> None:
    p = napravi_csv(tmp_path, f"gost,noci,cijena_noci\n{red}\n")
    with pytest.raises(ValueError):
        prosjecna_cijena(p)


def test_nedostaje_kolona(tmp_path: Path) -> None:
    p = napravi_csv(tmp_path, "gost,noci\nMarko,3\n")
    with pytest.raises(ValueError, match="cijena_noci"):
        prosjecna_cijena(p)


def test_nepostojeca_datoteka(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        prosjecna_cijena(tmp_path / "ne_postoji.csv")
