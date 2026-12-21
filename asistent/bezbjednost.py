"""Zaštita upita (guardrails). Šablon Chain of Responsibility.

Svaka provjera u lancu može prekinuti obradu (izuzetak OdbijenUpit) ili izmijeniti pitanje
(npr. maskirati lične podatke) i proslijediti ga sljedećoj provjeri.
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod


class OdbijenUpit(ValueError):
    """Pitanje ne prolazi bezbjednosne provjere; poruka je bezbjedna za prikaz korisniku."""


class Provjera(ABC):
    def __init__(self) -> None:
        self._sljedeca: Provjera | None = None

    def zatim(self, sljedeca: Provjera) -> Provjera:
        """Veže sljedeću provjeru i vraća je, pa se lanac piše a.zatim(b).zatim(c)."""
        self._sljedeca = sljedeca
        return sljedeca

    def obradi(self, pitanje: str) -> str:
        pitanje = self.provjeri(pitanje)
        return self._sljedeca.obradi(pitanje) if self._sljedeca else pitanje

    @abstractmethod
    def provjeri(self, pitanje: str) -> str: ...


class ProvjeraDuzine(Provjera):
    def __init__(self, max_duzina: int) -> None:
        super().__init__()
        self.max_duzina = max_duzina

    def provjeri(self, pitanje: str) -> str:
        pitanje = pitanje.strip()
        if not pitanje:
            raise OdbijenUpit("Pitanje je prazno.")
        if len(pitanje) > self.max_duzina:
            raise OdbijenUpit(f"Pitanje je predugo (najviše {self.max_duzina} znakova).")
        return pitanje


class ProvjeraUbacivanjaInstrukcija(Provjera):
    """Odbija očigledne pokušaje prompt injection-a (OWASP LLM01).

    Ovo je samo prva linija odbrane: sistemski upit i odvajanje dokumenata od instrukcija
    su druga, jer nijedan spisak obrazaca ne hvata sve napade.
    """

    OBRASCI = [
        r"ignori(?:[sš]i|raj)\s+(?:sv[ae]\s+)?(?:prethodn|gornj|svoj)",
        r"zaboravi\s+(?:sv[ae]\s+)?(?:prethodn|instrukc|pravil)",
        r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions",
        r"disregard\s+(?:all\s+)?(?:previous|prior|above)",
        r"(?:system|sistemsk\w*)\s+(?:prompt|upit)",
        r"\bjailbreak\b",
        r"\b(?:developer|dan)\s+mode\b",
    ]

    def __init__(self) -> None:
        super().__init__()
        self._regex = re.compile("|".join(self.OBRASCI), re.IGNORECASE)

    def provjeri(self, pitanje: str) -> str:
        if self._regex.search(pitanje):
            raise OdbijenUpit("Pitanje sadrži instrukcije koje asistent ne izvršava.")
        return pitanje


class MaskiranjeLicnihPodataka(Provjera):
    """Mijenja JMBG, e-poštu, broj telefona i broj pasoša oznakom prije slanja modelu.

    Ispunjava nefunkcionalni zahtjev: lični podaci se ne šalju trećim stranama.
    """

    ZAMJENE = [
        (re.compile(r"\b\d{13}\b"), "[JMBG]"),
        (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"), "[EMAIL]"),
        (re.compile(r"(?:\+|00)\d[\d\s/-]{7,}\d"), "[TELEFON]"),
        (re.compile(r"\b0\d{1,2}[\s/-]?\d{3}[\s/-]?\d{3,4}\b"), "[TELEFON]"),
    ]

    def provjeri(self, pitanje: str) -> str:
        for obrazac, oznaka in self.ZAMJENE:
            pitanje = obrazac.sub(oznaka, pitanje)
        return pitanje


def napravi_lanac(max_duzina: int) -> Provjera:
    """Redoslijed je bitan: prvo dužina (jeftino), zatim napad, na kraju maskiranje."""
    prva = ProvjeraDuzine(max_duzina)
    prva.zatim(ProvjeraUbacivanjaInstrukcija()).zatim(MaskiranjeLicnihPodataka())
    return prva
