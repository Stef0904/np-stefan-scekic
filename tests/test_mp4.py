"""Testovi za Mini projekat 4: brže verzije moraju dati ISTI rezultat kao polazna."""

from collections.abc import Callable
from typing import Any

import numpy as np
import pytest

from mp4 import brza, skalirano, spora
from mp4.podaci import Rezervacije, generisi

PythonVerzija = Callable[[list[dict[str, Any]]], tuple[list[float], list[float]]]


@pytest.fixture
def podaci() -> Rezervacije:
    return generisi(5_000, seme=1)


def test_poznat_primjer_rucno_izracunat() -> None:
    lista = [
        {"noci": 2, "cijena_noci": 100.0, "popust": 0.0, "mjesec": 1},  # 200
        {"noci": 1, "cijena_noci": 100.0, "popust": 0.1, "mjesec": 7},  # 100*1.3*0.9 = 117
        {"noci": 3, "cijena_noci": 50.0, "popust": 0.0, "mjesec": 7},  # 3*50*1.3 = 195
    ]
    prihod, prosjek = spora.prihod_po_mjesecu(lista)
    assert prihod[0] == pytest.approx(200.0)
    assert prihod[6] == pytest.approx(312.0)
    assert prosjek[6] == pytest.approx(312.0 / 4)
    assert sum(prihod) == pytest.approx(512.0)


@pytest.mark.parametrize(
    "funkcija", [spora.prihod_po_mjesecu, spora.prihod_po_mjesecu_bez_uskog_grla]
)
def test_python_verzije_iste(podaci: Rezervacije, funkcija: PythonVerzija) -> None:
    ocekivano = spora.prihod_po_mjesecu(podaci.kao_lista())
    dobijeno = funkcija(podaci.kao_lista())
    assert np.allclose(ocekivano[0], dobijeno[0])
    assert np.allclose(ocekivano[1], dobijeno[1])


def test_numpy_isto_kao_python(podaci: Rezervacije) -> None:
    p_spora, pr_spora = spora.prihod_po_mjesecu(podaci.kao_lista())
    p_brza, pr_brza = brza.prihod_po_mjesecu(podaci)
    assert np.allclose(p_spora, p_brza)
    assert np.allclose(pr_spora, pr_brza)


@pytest.mark.parametrize("velicina_bloka", [100, 1_000, 10_000])
def test_dask_isto_kao_numpy(podaci: Rezervacije, velicina_bloka: int) -> None:
    p_numpy, _ = brza.prihod_po_mjesecu(podaci)
    p_dask, _ = skalirano.prihod_iz_numpy(podaci, velicina_bloka=velicina_bloka)
    assert np.allclose(p_numpy, p_dask)


def test_mjesec_bez_rezervacija_daje_nulu() -> None:
    rez = Rezervacije(
        noci=np.array([2]),
        cijena_noci=np.array([100.0]),
        popust=np.array([0.0]),
        mjesec=np.array([3]),
    )
    prihod, prosjek = brza.prihod_po_mjesecu(rez)
    assert len(prihod) == 12
    assert prihod[2] == 200.0
    assert prosjek[2] == 100.0
    assert prihod.sum() == 200.0  # ostali mjeseci su 0, bez dijeljenja nulom
    assert np.all(prosjek[np.arange(12) != 2] == 0)


def test_prazan_ulaz() -> None:
    prihod, prosjek = spora.prihod_po_mjesecu([])
    assert prihod == [0.0] * 12
    assert prosjek == [0.0] * 12


def test_sezonski_koeficijenti_isti_svuda() -> None:
    iz_funkcije = [spora.sezonski_koeficijent(m) for m in range(1, 13)]
    assert iz_funkcije == list(brza.KOEFICIJENTI)
    assert iz_funkcije == skalirano.KOEFICIJENTI_LISTA


def test_dask_generisano_ponovljivo_i_smisleno() -> None:
    p1, n1 = skalirano.prihod_generisano(20_000, velicina_bloka=5_000, seme=3)
    p2, n2 = skalirano.prihod_generisano(20_000, velicina_bloka=5_000, seme=3)
    assert np.array_equal(p1, p2)
    assert len(p1) == 12 and np.all(p1 > 0)
    prosjek = p1 / n1
    # najniža moguća cijena noćenja je 30 * 0.8, a najviša 300 * 1.3
    assert np.all((prosjek > 30 * 0.8) & (prosjek < 300 * 1.3))


def test_podaci_u_dozvoljenim_granicama() -> None:
    rez = generisi(10_000)
    assert rez.noci.min() >= 1 and rez.noci.max() <= 14
    assert rez.mjesec.min() >= 1 and rez.mjesec.max() <= 12
    assert set(np.unique(rez.popust)) <= {0.0, 0.1, 0.2}
    assert len(rez.kao_lista()) == len(rez) == 10_000
