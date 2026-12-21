"""Testovi agenta i generatora. Claude API se zamjenjuje lažnim klijentom (bez mreže i troška)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any

import pytest

from asistent.alati import SesijaAlata
from asistent.generatori import ClaudeAgent, LokalniGenerator, napravi_generator
from asistent.konfiguracija import Podesavanja
from asistent.servis import AsistentServis


@dataclass
class Blok:
    type: str
    text: str = ""
    name: str = ""
    input: dict[str, Any] = field(default_factory=dict)
    id: str = ""


@dataclass
class Poruka:
    stop_reason: str
    content: list[Blok]


class LaziKlijent:
    """Vraća unaprijed zadate odgovore i pamti šta mu je poslato."""

    def __init__(self, odgovori: list[Poruka]) -> None:
        self.odgovori = list(odgovori)
        self.pozivi: list[dict[str, Any]] = []
        self.beta = self
        self.messages = self

    def create(self, **kwargs: Any) -> Poruka:
        self.pozivi.append(kwargs)
        return self.odgovori.pop(0)


@pytest.fixture(scope="module")
def servis() -> AsistentServis:
    return AsistentServis(Podesavanja(generator="lokalni"))


def sesija(servis: AsistentServis) -> SesijaAlata:
    return SesijaAlata(servis.pretrazivac, 4, danas=date(2026, 12, 21))


def test_agent_pretrazuje_pa_odgovara_sa_izvorima(servis: AsistentServis) -> None:
    klijent = LaziKlijent(
        [
            Poruka(
                "tool_use",
                [
                    Blok(
                        "tool_use",
                        name="pretrazi_dokumente",
                        input={"upit": "boravak bez vize"},
                        id="t1",
                    )
                ],
            ),
            Poruka("end_turn", [Blok("text", text="Do 90 dana [1].")]),
        ]
    )
    odgovor = ClaudeAgent(klijent, "model-x").odgovori("Koliko mogu ostati?", sesija(servis))
    assert odgovor.tekst == "Do 90 dana [1]."
    assert odgovor.nacin == "claude"
    assert odgovor.izvori and all(i.url.startswith("https://") for i in odgovor.izvori)
    # Drugi poziv mora sadržati rezultat alata sa dokumentima označenim kao podaci.
    rezultat = klijent.pozivi[1]["messages"][-1]["content"][0]
    assert rezultat["tool_use_id"] == "t1"
    assert "<dokument izvor=" in rezultat["content"]
    assert klijent.pozivi[0]["model"] == "model-x"


def test_agent_koristi_kalkulator_boravka(servis: AsistentServis) -> None:
    klijent = LaziKlijent(
        [
            Poruka(
                "tool_use",
                [
                    Blok(
                        "tool_use",
                        name="izracunaj_boravak_90_180",
                        id="t1",
                        input={"boravci": [{"ulazak": "2026-12-01"}]},
                    )
                ],
            ),
            Poruka("end_turn", [Blok("text", text="Ostalo vam je 69 dana.")]),
        ]
    )
    ClaudeAgent(klijent, "m").odgovori("Ušao sam 1.12.", sesija(servis))
    rezultat = klijent.pozivi[1]["messages"][-1]["content"][0]["content"]
    assert '"iskorisceno_dana": 21' in rezultat and '"preostalo_dana": 69' in rezultat


def test_greska_alata_se_vraca_modelu_kao_is_error(servis: AsistentServis) -> None:
    klijent = LaziKlijent(
        [
            Poruka(
                "tool_use",
                [
                    Blok(
                        "tool_use",
                        name="izracunaj_boravak_90_180",
                        id="t1",
                        input={"boravci": [{"ulazak": "nije-datum"}]},
                    )
                ],
            ),
            Poruka("end_turn", [Blok("text", text="Provjerite datum.")]),
        ]
    )
    ClaudeAgent(klijent, "m").odgovori("pitanje", sesija(servis))
    rezultat = klijent.pozivi[1]["messages"][-1]["content"][0]
    assert rezultat["is_error"] is True


def test_agent_se_zaustavlja_nakon_max_iteracija(servis: AsistentServis) -> None:
    korak = Poruka(
        "tool_use", [Blok("tool_use", name="pretrazi_dokumente", input={"upit": "viza"}, id="t")]
    )
    klijent = LaziKlijent([korak] * 3)
    odgovor = ClaudeAgent(klijent, "m", max_iteracija=3).odgovori("pitanje", sesija(servis))
    assert "dozvoljenom broju koraka" in odgovor.tekst
    assert len(klijent.pozivi) == 3


def test_odbijanje_modela(servis: AsistentServis) -> None:
    klijent = LaziKlijent([Poruka("refusal", [])])
    assert "ne mogu" in ClaudeAgent(klijent, "m").odgovori("x", sesija(servis)).tekst


def test_nepoznat_alat_je_greska(servis: AsistentServis) -> None:
    with pytest.raises(ValueError):
        sesija(servis).izvrsi("obrisi_sve", {})


def test_lokalni_generator_bez_rezultata(servis: AsistentServis) -> None:
    class PrazanPretrazivac:
        def indeksiraj(self, isjecci: list[Any]) -> None: ...

        def pretrazi(self, upit: str, k: int) -> list[Any]:
            return []

    odgovor = LokalniGenerator().odgovori("x", SesijaAlata(PrazanPretrazivac()))
    assert "Nisam pronašao" in odgovor.tekst and odgovor.izvori == []


def test_fabrika_pravi_odgovarajuci_generator() -> None:
    assert isinstance(napravi_generator(Podesavanja(generator="lokalni")), LokalniGenerator)
    agent = napravi_generator(Podesavanja(generator="claude"), klijent=object())
    assert isinstance(agent, ClaudeAgent)
    with pytest.raises(ValueError):
        napravi_generator(Podesavanja(generator="nepoznat"))


def test_podesavanja_iz_okruzenja(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NP_GENERATOR", " Claude ")
    monkeypatch.setenv("NP_BROJ_REZULTATA", "6")
    p = Podesavanja.iz_okruzenja()
    assert (p.generator, p.broj_rezultata) == ("claude", 6)
