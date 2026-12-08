"""Testovi za Mini projekat 3. TestClient poziva API bez pokretanja servera."""

from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from mp3.bezbjednost import NAZIV_VARIJABLE
from mp3.main import app

KLJUC = "test-kljuc-123"


@pytest.fixture
def klijent(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """Klijent sa podešenim API ključem (samo za vrijeme testa)."""
    monkeypatch.setenv(NAZIV_VARIJABLE, KLJUC)
    with TestClient(app) as c:
        yield c


def posalji(klijent: TestClient, tijelo: dict[str, Any], kljuc: str | None = KLJUC) -> Any:
    zaglavlja = {"X-API-Key": kljuc} if kljuc is not None else {}
    return klijent.post("/cijena", json=tijelo, headers=zaglavlja)


# --- /health -------------------------------------------------------------------


def test_health_radi_bez_kljuca(klijent: TestClient) -> None:
    odgovor = klijent.get("/health")
    assert odgovor.status_code == 200
    assert odgovor.json() == {"status": "ok"}


# --- /cijena: ispravni zahtjevi ----------------------------------------------------


@pytest.mark.parametrize(
    ("tijelo", "ocekivani_iznos"),
    [
        ({"noci": 3, "cijena_noci": 80}, 240.0),
        ({"noci": 3, "cijena_noci": 80, "popust": 0.1}, 216.0),
        ({"noci": 3, "cijena_noci": 100, "tarifa": "sezonska"}, 390.0),
        ({"noci": 2, "cijena_noci": 100, "popust": 0.5, "tarifa": "sezonska"}, 130.0),
    ],
)
def test_cijena_ispravni_zahtjevi(
    klijent: TestClient, tijelo: dict[str, Any], ocekivani_iznos: float
) -> None:
    odgovor = posalji(klijent, tijelo)
    assert odgovor.status_code == 200
    assert odgovor.json()["iznos"] == pytest.approx(ocekivani_iznos)


def test_cijena_odgovor_ima_sva_polja(klijent: TestClient) -> None:
    podaci = posalji(klijent, {"noci": 1, "cijena_noci": 100, "tarifa": "sezonska"}).json()
    assert podaci == {"iznos": 130.0, "cijena_po_tarifi": 130.0, "tarifa": "sezonska"}


# --- granični slučajevi -------------------------------------------------------


@pytest.mark.parametrize("noci", [1, 30])
def test_granice_broja_noci_prolaze(klijent: TestClient, noci: int) -> None:
    assert posalji(klijent, {"noci": noci, "cijena_noci": 50}).status_code == 200


@pytest.mark.parametrize(("popust", "ocekivano"), [(0.0, 100.0), (1.0, 0.0)])
def test_granice_popusta(klijent: TestClient, popust: float, ocekivano: float) -> None:
    odgovor = posalji(klijent, {"noci": 1, "cijena_noci": 100, "popust": popust})
    assert odgovor.json()["iznos"] == ocekivano


# --- neispravni unosi (422) ---------------------------------------------------------


@pytest.mark.parametrize(
    "tijelo",
    [
        {"noci": 0, "cijena_noci": 80},  # ispod minimuma
        {"noci": 31, "cijena_noci": 80},  # iznad maksimuma
        {"noci": 3, "cijena_noci": 0},  # cijena mora biti > 0
        {"noci": 3, "cijena_noci": -5},
        {"noci": 3, "cijena_noci": 80, "popust": 1.5},
        {"noci": 3, "cijena_noci": 80, "popust": -0.1},
        {"noci": 3, "cijena_noci": 80, "tarifa": "vip"},  # nepoznata tarifa
        {"noci": "tri", "cijena_noci": 80},  # pogrešan tip
        {"cijena_noci": 80},  # nedostaje polje
        {"noci": 3, "cijena_noci": 80, "admin": True},  # nepoznato polje
    ],
)
def test_neispravan_unos_vraca_422(klijent: TestClient, tijelo: dict[str, Any]) -> None:
    assert posalji(klijent, tijelo).status_code == 422


def test_tijelo_nije_json(klijent: TestClient) -> None:
    odgovor = klijent.post(
        "/cijena",
        content="ovo nije json",
        headers={"X-API-Key": KLJUC, "Content-Type": "application/json"},
    )
    assert odgovor.status_code == 422


# --- bezbjednost: autentikacija ------------------------------------------------


def test_bez_kljuca_vraca_401(klijent: TestClient) -> None:
    assert posalji(klijent, {"noci": 3, "cijena_noci": 80}, kljuc=None).status_code == 401


def test_pogresan_kljuc_vraca_401(klijent: TestClient) -> None:
    odgovor = posalji(klijent, {"noci": 3, "cijena_noci": 80}, kljuc="pogresan")
    assert odgovor.status_code == 401
    assert KLJUC not in odgovor.text  # odgovor ne otkriva pravi ključ


def test_server_bez_podesenog_kljuca_odbija_sve(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(NAZIV_VARIJABLE, raising=False)
    with TestClient(app) as c:
        assert posalji(c, {"noci": 3, "cijena_noci": 80}).status_code == 503
