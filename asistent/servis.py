"""AsistentServis: jedna jednostavna ulazna tačka za API i komandnu liniju (šablon Facade)."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass

from asistent.alati import SesijaAlata
from asistent.bezbjednost import OdbijenUpit, napravi_lanac
from asistent.dokumenti import Dokument, iseci, ucitaj_korpus
from asistent.generatori import Generator, Odgovor, napravi_generator
from asistent.konfiguracija import Podesavanja
from asistent.pretraga import Pretrazivac, TfidfPretrazivac

log = logging.getLogger(__name__)


@dataclass
class Statistika:
    """Osnovni nadzor (LLMOps): broj pitanja, odbijenih i prosječno trajanje."""

    pitanja: int = 0
    odbijena: int = 0
    ukupno_ms: float = 0.0

    @property
    def prosjek_ms(self) -> float:
        uspjesna = self.pitanja - self.odbijena
        return self.ukupno_ms / uspjesna if uspjesna else 0.0


class AsistentServis:
    def __init__(
        self,
        podesavanja: Podesavanja,
        pretrazivac: Pretrazivac | None = None,
        generator: Generator | None = None,
    ) -> None:
        self.podesavanja = podesavanja
        self.pretrazivac = pretrazivac or TfidfPretrazivac()
        self.generator = generator or napravi_generator(podesavanja)
        self.lanac = napravi_lanac(podesavanja.max_duzina_pitanja)
        self.statistika = Statistika()
        self.dokumenti: list[Dokument] = []
        self.ponovo_ucitaj()

    def ponovo_ucitaj(self) -> int:
        """Učitava i indeksira korpus. Vraća broj isječaka."""
        self.dokumenti = ucitaj_korpus(self.podesavanja.korpus)
        isjecci = [i for d in self.dokumenti for i in iseci(d)]
        self.pretrazivac.indeksiraj(isjecci)
        log.info("Indeksirano %d dokumenata, %d isječaka", len(self.dokumenti), len(isjecci))
        return len(isjecci)

    def pitaj(self, pitanje: str) -> tuple[Odgovor, float]:
        """Vraća odgovor i trajanje u milisekundama. Baca OdbijenUpit za nebezbjedno pitanje."""
        self.statistika.pitanja += 1
        try:
            cisto_pitanje = self.lanac.obradi(pitanje)
        except OdbijenUpit:
            self.statistika.odbijena += 1
            raise
        pocetak = time.perf_counter()
        alati = SesijaAlata(self.pretrazivac, self.podesavanja.broj_rezultata)
        odgovor = self.generator.odgovori(cisto_pitanje, alati)
        trajanje = (time.perf_counter() - pocetak) * 1000
        self.statistika.ukupno_ms += trajanje
        # U evidenciju ide samo maskirano pitanje (bez ličnih podataka).
        log.info("pitanje=%r nacin=%s ms=%.0f", cisto_pitanje[:80], odgovor.nacin, trajanje)
        return odgovor, trajanje
