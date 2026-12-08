# np-stefan-scekic

Repozitorijum za predmet **Napredno programiranje**. Isti repozitorijum se koristi za sve
domaće zadatke, mini projekte i završni projekat.

## Sadržaj

| Folder | Zadatak |
|---|---|
| `dz1/` | Domaći 1: priprema okruženja, funkcija `prosjecna_cijena` i testovi |
| `mp1/` | Mini projekat 1: refaktoring obrade rezervacija (SOLID: S i D) |
| `tests/` | pytest testovi |
| `data/` | primjer podataka (`rezervacije.csv`) |

## Pokretanje (Windows, VS Code)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt

pytest            # pokreće testove
ruff check .      # provjera stila i grešaka
python dz1/prosjecna_cijena.py data/rezervacije.csv
python -m mp1.main data/rezervacije.csv
```

## Domaći 1: `prosjecna_cijena`

Funkcija čita CSV sa kolonama `gost, noci, cijena_noci` i vraća prosječnu cijenu noćenja
**ponderisanu brojem noćenja**:

```
prosjek = (zbir noci * cijena_noci) / (zbir noci)
```

Za `data/rezervacije.csv`: (3·80 + 1·120 + 6·60) / 10 = **72.00 EUR**.

Greške koje funkcija prijavljuje (`ValueError`): prazna datoteka, nedostaje kolona, nema
nijedne rezervacije, broj noći nije cio broj ili nije pozitivan, cijena je negativna ili
nije broj, prazno ime gosta. Ako datoteka ne postoji, javlja se `FileNotFoundError`.

### Upotrijebljeni upit (AI asistent: Claude)

> Kontekst: Python 3.12; podaci o rezervacijama u CSV datoteci (kolone: gost, noci, cijena_noci).
> Zadatak: napisati funkciju koja vraća prosječnu cijenu noćenja ponderisanu brojem noćenja.
> Ograničenja: samo standardna biblioteka, type hints, obrada grešaka (prazna datoteka,
> neispravni podaci).
> Format odgovora: kod, tri pytest testa i kratko obrazloženje rješenja.

### Uočeni nedostaci generisanog koda i ispravke

1. **Obični umjesto ponderisanog prosjeka.** Lako je izračunati `sum(cijene) / len(cijene)`,
   što nije traženo. Dodat je test `test_razlikuje_se_od_obicnog_prosjeka` koji razlikuje
   ta dva rezultata (60 umjesto 75).
2. **Dijeljenje nulom.** Datoteka sa samo zaglavljem daje zbir noći 0. Funkcija sada baca
   jasan `ValueError` umjesto `ZeroDivisionError`.
3. **Neprovjerene vrijednosti.** Negativan ili nulti broj noći i negativna cijena bi tiho
   pokvarili rezultat. Dodate su provjere i parametrizovani test.
4. **Datoteka se ne zatvara.** Varijanta `open(...)` bez `with` ostavlja otvorenu datoteku;
   korišćen je `with` i eksplicitno `encoding="utf-8"` (zbog imena sa č, ć, š, ž).
5. **Poruke o greškama bez konteksta.** Dodat je broj linije u poruku, da se greška lako
   nađe u CSV-u.
6. **Tri testa nijesu dovoljna.** Upit traži tri testa, ali su dodati i testovi za
   nedostajuću kolonu i nepostojeću datoteku.

## Mini projekat 1: refaktoring obrade rezervacija

Polazni kod je monolitna klasa `UpravljanjeRezervacijama` sa slajda 17 (lekcija 2), sačuvana u
`mp1/original_obrada.py` radi poređenja. Ona je radila četiri posla odjednom (čitanje datoteke,
računanje, snimanje izvještaja, „slanje maila“) i direktno zavisila od diska i `print`-a, pa se
nije mogla testirati bez pravih datoteka.

### Nova struktura

| Datoteka | Odgovornost |
|---|---|
| `modeli.py` | `Rezervacija` i `Izvjestaj` (dataclass, samo podaci) |
| `izvori.py` | `IzvorRezervacija` (Protocol) i `CsvIzvor` |
| `izvjestavaci.py` | `Izvjestavac` (Protocol), `DatotekaIzvjestavac`, `KonzolniIzvjestavac` |
| `servis.py` | `izracunaj_iznos` i `ObracunServis` (poslovna logika) |
| `main.py` | sklapanje konkretnih klasa i pokretanje |

```mermaid
classDiagram
    class IzvorRezervacija { <<Protocol>> +ucitaj() list~Rezervacija~ }
    class Izvjestavac { <<Protocol>> +posalji(Izvjestaj) }
    class ObracunServis { +napravi_izvjestaj() Izvjestaj +obradi() Izvjestaj }
    IzvorRezervacija <|.. CsvIzvor
    Izvjestavac <|.. DatotekaIzvjestavac
    Izvjestavac <|.. KonzolniIzvjestavac
    ObracunServis --> IzvorRezervacija
    ObracunServis --> Izvjestavac
```

- **S (jedna odgovornost):** svaka klasa ima jedan razlog za promjenu. Promjena formata
  izvještaja ne dira čitanje CSV-a i obrnuto.
- **D (inverzija zavisnosti):** `ObracunServis` zavisi od Protocol-a, a konkretne klase dobija
  kroz konstruktor. Zato testovi ubacuju `LazniIzvor` i `LazniIzvjestavac` umjesto datoteka.
- Dodavanje pravog e-maila ili baze ne mijenja servis, samo se doda nova klasa (princip O).

### Testovi (`tests/test_mp1.py`)

Devet testova, od kojih četiri koriste zamjenski izvor podataka: iznosi po gostu, ukupan iznos,
prazan izvor, isti izvještaj za sve izvještavače. Ostali provjeravaju neispravne rezervacije,
`CsvIzvor` i `DatotekaIzvjestavac` preko privremenih datoteka (`tmp_path`).

### Upotrijebljeni upit (AI asistent: Claude)

> Uloga: iskusni softverski arhitekta.
> Zadatak: analizirati priloženi Python kod.
> 1. Navesti narušene SOLID principe, sa brojem linije.
> 2. Objasniti praktičnu posljedicu svakog narušavanja.
> 3. Predložiti refaktoring uz kratak primjer.
> 4. Predložiti tri testa koja potvrđuju da se ponašanje nije promijenilo.
> Ograničenje: ne uvoditi apstrakcije koje problem ne zahtijeva.
> [kod klase UpravljanjeRezervacijama]

### Ispravke generisanog prijedloga

1. **Previše apstrakcija.** Predlog je išao ka posebnim interfejsima za računanje i fabrici
   servisa. Računanje je ostalo obična funkcija `izracunaj_iznos`, jer nema više varijanti.
2. **ABC umjesto Protocol.** Zadatak traži `Protocol`; tako zamjenske klase u testovima ne
   moraju da nasljeđuju ništa.
3. **Format bez zaglavlja.** Original čita CSV bez zaglavlja i po indeksima (`r[1]`, `r[2]`).
   Prešao sam na `csv.DictReader` sa kolonama `gost,noci,cijena_noci`, isto kao u Domaćem 1.
   Ovo je svjesna promjena ulaznog formata.
4. **Datoteke se ne zatvaraju.** Original koristi `open(...)` bez `with`; novi kod koristi
   `Path.open` i `write_text` sa `encoding="utf-8"`.
5. **Neprovjereni podaci.** Dodate su greške za nula/negativne noći i negativnu cijenu, sa
   brojem linije u poruci.
6. **„Slanje maila“ je samo `print`.** Ostavljeno je kao `KonzolniIzvjestavac`, uz napomenu da
   bi pravi e-mail bio nova klasa sa istom metodom `posalji`.
