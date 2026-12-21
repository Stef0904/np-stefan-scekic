"""Pitanje iz komandne linije: python -m asistent "Koliko dugo mogu boraviti bez vize?" """

from __future__ import annotations

import sys

from asistent.bezbjednost import OdbijenUpit
from asistent.konfiguracija import Podesavanja
from asistent.servis import AsistentServis


def main(argumenti: list[str]) -> int:
    if not argumenti:
        print('Upotreba: python -m asistent "vaše pitanje"')
        return 2
    servis = AsistentServis(Podesavanja.iz_okruzenja())
    try:
        odgovor, trajanje = servis.pitaj(" ".join(argumenti))
    except OdbijenUpit as greska:
        print(f"Odbijeno: {greska}")
        return 1
    print(odgovor.tekst)
    print()
    for broj, izvor in enumerate(odgovor.izvori, start=1):
        print(f"[{broj}] {izvor.naslov}: {izvor.url}")
    print(f"\n({odgovor.nacin}, {trajanje:.0f} ms)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
