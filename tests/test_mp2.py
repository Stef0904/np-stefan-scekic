"""Testovi za Mini projekat 2: po jedan ili više testova za svaki šablon."""

import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from mp2.dekoratori import mjeri_vrijeme
from mp2.eksperiment import Eksperiment, IrisEksperiment, Podaci
from mp2.fabrika import dostupni_modeli, napravi_model
from mp2.metrike import dohvati_metriku, f1_makro, tacnost
from mp2.posmatraci import AlarmPosmatrac, DnevnikPosmatrac

# --- Factory -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("naziv", "klasa"),
    [
        ("linearni", LogisticRegression),
        ("stablo", DecisionTreeClassifier),
        ("knn", KNeighborsClassifier),
    ],
)
def test_fabrika_pravi_ispravan_model(naziv: str, klasa: type) -> None:
    assert isinstance(napravi_model(naziv), klasa)


def test_fabrika_prosljedjuje_parametre() -> None:
    model = napravi_model("knn", n_neighbors=7)
    assert isinstance(model, KNeighborsClassifier)
    assert model.n_neighbors == 7


def test_fabrika_nepoznat_model() -> None:
    with pytest.raises(ValueError, match="Nepoznat model"):
        napravi_model("neuronska_mreza")


def test_fabrika_svaki_put_novi_objekat() -> None:
    assert napravi_model("stablo") is not napravi_model("stablo")


# --- Strategy ------------------------------------------------------------------


def test_metrike_poznate_vrijednosti() -> None:
    y_tacno, y_pred = [0, 1, 1, 0], [0, 1, 0, 0]
    assert tacnost(y_tacno, y_pred) == pytest.approx(0.75)
    # klasa 0: P=2/3, R=1 -> F1=0.8; klasa 1: P=1, R=0.5 -> F1=0.667; makro = 0.733
    assert f1_makro(y_tacno, y_pred) == pytest.approx((0.8 + 2 / 3) / 2)


def test_metrika_bira_se_po_nazivu() -> None:
    assert dohvati_metriku("tacnost") is tacnost
    with pytest.raises(ValueError, match="Nepoznata metrika"):
        dohvati_metriku("rmse")


# --- Observer ------------------------------------------------------------------


def test_posmatrac_dobija_dogadjaje_redom() -> None:
    dnevnik = DnevnikPosmatrac()
    IrisEksperiment("knn", metrike=["tacnost"], posmatraci=[dnevnik]).pokreni()
    assert dnevnik.dogadjaji() == [
        "pocetak",
        "podaci_spremni",
        "trening_zavrsen",
        "metrika",
        "kraj",
    ]


def test_vise_posmatraca_i_pretplata_naknadno() -> None:
    prvi, drugi = DnevnikPosmatrac(), DnevnikPosmatrac()
    eksperiment = IrisEksperiment("stablo", posmatraci=[prvi])
    eksperiment.pretplati(drugi)
    eksperiment.pokreni()
    assert prvi.zapisi == drugi.zapisi


def test_alarm_reaguje_samo_ispod_praga() -> None:
    alarm = AlarmPosmatrac(prag=0.9)
    alarm.obavijesti("metrika", {"naziv": "tacnost", "vrijednost": 0.95})
    alarm.obavijesti("metrika", {"naziv": "f1", "vrijednost": 0.5})
    alarm.obavijesti("kraj", {"model": "knn"})
    assert len(alarm.upozorenja) == 1
    assert "f1" in alarm.upozorenja[0]


# --- Template Method -------------------------------------------------------------


class LazniEksperiment(Eksperiment):
    """Mali ručno zadat skup, da test ne zavisi od iris-a. Bilježi redoslijed koraka."""

    def __init__(self) -> None:
        super().__init__("knn", metrike=["tacnost"], n_neighbors=1)
        self.koraci: list[str] = []

    def ucitaj(self) -> Podaci:
        self.koraci.append("ucitaj")
        X = [[0.0], [0.1], [1.0], [1.1]]
        y = [0, 0, 1, 1]
        return Podaci(X, X, y, y)

    def pripremi(self, podaci: Podaci) -> Podaci:
        self.koraci.append("pripremi")
        return podaci


def test_template_method_fiksan_redoslijed() -> None:
    eksperiment = LazniEksperiment()
    rezultat = eksperiment.pokreni()
    assert eksperiment.koraci == ["ucitaj", "pripremi"]
    assert rezultat.metrike == {"tacnost": 1.0}


def test_eksperiment_bez_ucitaj_ne_moze_da_se_napravi() -> None:
    with pytest.raises(TypeError):
        Eksperiment("knn")  # type: ignore[abstract]


# --- Decorator -----------------------------------------------------------------


def test_dekorator_upisuje_vrijeme() -> None:
    rezultat = IrisEksperiment("linearni").pokreni()
    assert set(rezultat.vremena) == {"ucitaj", "treniraj", "evaluiraj"}
    assert all(t >= 0 for t in rezultat.vremena.values())


def test_dekorator_cuva_ime_i_rezultat(capsys: pytest.CaptureFixture[str]) -> None:
    @mjeri_vrijeme
    def saberi(a: int, b: int) -> int:
        return a + b

    assert saberi(2, 3) == 5
    assert saberi.__name__ == "saberi"
    assert "saberi je trajala" in capsys.readouterr().out


# --- Cijeli tok na iris skupu ---------------------------------------------------


@pytest.mark.parametrize("naziv", dostupni_modeli())
def test_iris_svi_modeli_dobri(naziv: str) -> None:
    rezultat = IrisEksperiment(naziv).pokreni()
    assert rezultat.metrike["tacnost"] > 0.85


def test_iris_ponovljiv_rezultat() -> None:
    prvi = IrisEksperiment("stablo", seme=7).pokreni()
    drugi = IrisEksperiment("stablo", seme=7).pokreni()
    assert prvi.metrike == drugi.metrike
