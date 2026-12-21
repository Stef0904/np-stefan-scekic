"""Učitavanje dokumenata iz baze znanja i njihovo sječenje na manje dijelove (isječke)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Dokument:
    """Jedan dokument iz baze znanja (sažetak zvanične stranice)."""

    id: str
    naslov: str
    izvor: str
    provjereno: str
    tekst: str


@dataclass(frozen=True)
class Isjecak:
    """Dio dokumenta koji se pretražuje i šalje modelu kao kontekst."""

    dokument_id: str
    naslov: str
    izvor: str
    tekst: str
    redni_broj: int


def procitaj_dokument(putanja: Path) -> Dokument:
    """Čita markdown datoteku sa zaglavljem između linija '---' (naslov, izvor, provjereno)."""
    sadrzaj = putanja.read_text(encoding="utf-8")
    dijelovi = sadrzaj.split("---", 2)
    if not sadrzaj.startswith("---") or len(dijelovi) < 3:
        raise ValueError(f"{putanja.name}: nedostaje zaglavlje između linija '---'")
    meta: dict[str, str] = {}
    for linija in dijelovi[1].strip().splitlines():
        kljuc, _, vrijednost = linija.partition(":")
        meta[kljuc.strip()] = vrijednost.strip()
    for obavezno in ("naslov", "izvor", "provjereno"):
        if not meta.get(obavezno):
            raise ValueError(f"{putanja.name}: nedostaje polje '{obavezno}'")
    return Dokument(
        id=putanja.stem,
        naslov=meta["naslov"],
        izvor=meta["izvor"],
        provjereno=meta["provjereno"],
        tekst=dijelovi[2].strip(),
    )


def ucitaj_korpus(folder: Path) -> list[Dokument]:
    """Učitava sve .md dokumente iz foldera, sortirano po nazivu (stabilan redoslijed)."""
    datoteke = sorted(folder.glob("*.md"))
    if not datoteke:
        raise FileNotFoundError(f"U folderu {folder} nema .md dokumenata")
    return [procitaj_dokument(p) for p in datoteke]


def iseci(dokument: Dokument, max_rijeci: int = 60) -> list[Isjecak]:
    """Siječe dokument po pasusima; kratke pasuse spaja dok ne pređu max_rijeci.

    Pasus je prirodna cjelina (jedno pravilo, jedan uslov), pa se ne siječe na pola.
    Naslov se dodaje na početak svakog isječka da bi pretraga znala o čemu je riječ.
    """
    pasusi = [p.strip() for p in dokument.tekst.split("\n\n") if p.strip()]
    isjecci: list[Isjecak] = []
    trenutni: list[str] = []
    for pasus in pasusi:
        broj_rijeci = sum(len(p.split()) for p in trenutni) + len(pasus.split())
        if trenutni and broj_rijeci > max_rijeci:
            isjecci.append(_napravi(dokument, trenutni, len(isjecci)))
            trenutni = []
        trenutni.append(pasus)
    if trenutni:
        isjecci.append(_napravi(dokument, trenutni, len(isjecci)))
    return isjecci


def _napravi(dokument: Dokument, pasusi: list[str], redni_broj: int) -> Isjecak:
    return Isjecak(
        dokument_id=dokument.id,
        naslov=dokument.naslov,
        izvor=dokument.izvor,
        tekst=f"{dokument.naslov}\n" + "\n\n".join(pasusi),
        redni_broj=redni_broj,
    )
