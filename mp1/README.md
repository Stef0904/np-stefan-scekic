# Mini projekat 1: refaktoring obrade rezervacija

**Predmet:** Napredno programiranje · **Bodovi:** 4 · **Format:** Python, pytest

## 1. Zadatak

- Preuzeti monolitni skript za obradu rezervacija.
- Refaktorisati ga u klase i funkcije primjenom principa **S** (jedna odgovornost) i
  **D** (inverzija zavisnosti).
- Uvesti `Protocol` za izvor podataka i za izvještavanje.
- Napisati najmanje tri pytest testa sa zamjenskim izvorom podataka.
- U README-u navesti upotrijebljene upite i ispravke generisanog koda.

## 2. Polazni skript i njegovi problemi

Polazni kod je Colab notebook sa časa, prepisan neizmijenjen u
[`original_skripta.py`](original_skripta.py). On u jednom fajlu, na nivou modula, radi sve:
drži podatke kao listu rječnika, računa ukupan iznos dva puta (petljom i izrazom), računa
iznos sa popustom, čita CSV i računa prosječnu cijenu, testira sam sebe i obračunava tarife.

| # | Problem u originalu | Posljedica |
|---|---|---|
| 1 | Sve je u jednom fajlu i izvršava se pri učitavanju (print-ovi na nivou modula) | Ne može se uvesti (`import`) bez sporednih efekata; teško se mijenja |
| 2 | **S** narušen: `prosjecna_cijena` istovremeno čita datoteku i računa | Za test računanja mora se pisati prava datoteka |
| 3 | **D** narušen: logika direktno zavisi od CSV-a i `print`-a | Nema načina da se ubaci drugi izvor (baza, API) ili drugi izlaz |
| 4 | Rezervacije su rječnici (`dict`) | Nema provjere tipova; greška u ključu (`"noći"`) se vidi tek pri izvršavanju; mypy prijavljuje 2 greške |
| 5 | Validacija samo za popust | Negativan broj noći ili cijena tiho daju pogrešan rezultat |
| 6 | Test piše u `/content/r.csv` | Radi samo u Colabu; na Windowsu pada |
| 7 | Komentar `# ['Marko']` je netačan | Prag `>= 240` vraća sva tri gosta (240, 325, 240) |
| 8 | Komentar `# 390.0` kod `Standardna()` je netačan | Vraća `int` 300, ne `float` |
| 9 | Popust i tarifa su odvojene funkcije koje se nigdje ne kombinuju | Pravi iznos rezervacije sa sezonskom tarifom i popustom nije moguće dobiti |

## 3. Nova struktura

| Fajl | Odgovornost | Princip |
|---|---|---|
| `modeli.py` | `Rezervacija` (dataclass sa provjerom podataka) i `Izvjestaj` | S |
| `tarife.py` | `Tarifa` (Protocol), `Standardna`, `Sezonska` | O, L |
| `obracun.py` | čista pravila: `iznos` (tarifa + popust) i `prosjecna_cijena` | S |
| `izvori.py` | `IzvorRezervacija` (Protocol), `MemorijskiIzvor`, `CsvIzvor` | S, D |
| `izvjestavaci.py` | `Izvjestavac` (Protocol), `KonzolniIzvjestavac`, `DatotekaIzvjestavac` | S, D |
| `servis.py` | `ObracunServis`: spaja izvor, tarifu i izvještavače | D |
| `main.py` | jedino mjesto gdje se biraju konkretne klase | D |

```mermaid
classDiagram
    class Rezervacija {
        +gost: str
        +noci: int
        +cijena_noci: float
        +popust: float
    }
    class IzvorRezervacija {
        <<Protocol>>
        +ucitaj() list~Rezervacija~
    }
    class Izvjestavac {
        <<Protocol>>
        +posalji(izvjestaj)
    }
    class Tarifa {
        <<Protocol>>
        +cijena(osnovna) float
    }
    class ObracunServis {
        +napravi_izvjestaj() Izvjestaj
        +obradi() Izvjestaj
    }
    IzvorRezervacija <|.. MemorijskiIzvor
    IzvorRezervacija <|.. CsvIzvor
    Izvjestavac <|.. KonzolniIzvjestavac
    Izvjestavac <|.. DatotekaIzvjestavac
    Tarifa <|.. Standardna
    Tarifa <|.. Sezonska
    ObracunServis --> IzvorRezervacija
    ObracunServis --> Izvjestavac
    ObracunServis --> Tarifa
    ObracunServis ..> Izvjestaj
    IzvorRezervacija ..> Rezervacija
```

### Kako su primijenjeni S i D

- **S:** čitanje (`izvori.py`), računanje (`obracun.py`) i ispis (`izvjestavaci.py`) su
  razdvojeni. Promjena formata izvještaja ne dira CSV i obrnuto.
- **D:** `ObracunServis` zavisi samo od tri `Protocol`-a i dobija ih kroz konstruktor. Ne zna
  da li podaci dolaze iz liste, CSV-a ili baze. Zato testovi ubacuju `LazniIzvor` i
  `LazniIzvjestavac`, bez ijedne datoteke.
- Usput: nova tarifa (npr. vikend) ili novi izlaz (e-mail) je nova klasa sa istom metodom,
  bez izmjene servisa (**O**). `ABC` iz originala je zamijenjen `Protocol`-om, kako zadatak traži.

## 4. Pokretanje

Iz glavnog foldera repozitorijuma, sa aktiviranim `.venv`:

```powershell
python -m mp1.main                                   # podaci iz originalnog skripta
python -m mp1.main data/rezervacije.csv              # podaci iz CSV-a
python -m mp1.main data/rezervacije.csv sezonska     # sa sezonskom tarifom (x1.3)
pytest tests/test_mp1.py -v                          # testovi
ruff check .
mypy mp1
```

Prvi red ispisuje isto što i original (ukupno **805.00 EUR**) i pravi `izvjestaj.txt`:

```
Ana: 240.00 EUR
Marko: 325.00 EUR
Ivana: 240.00 EUR
UKUPNO: 805.00 EUR
Prosječna cijena noćenja: 80.50 EUR
Skupa noćenja: Ana, Marko, Ivana
```

## 5. Testovi

`tests/test_mp1.py` ima 13 test funkcija (18 slučajeva sa `parametrize`).

| Grupa | Testovi |
|---|---|
| Servis sa **zamjenskim izvorom** (`LazniIzvor`) | ukupno 805 kao u originalu; iznosi po gostu; skupa noćenja po pragu; sezonska tarifa; svi izvještavači dobijaju isti izvještaj; prazan izvor javlja grešku |
| Pravila obračuna | popust 0 %, 10 %, 100 %; tarife vraćaju `float`; ponderisani prosjek 75 (isti slučaj kao `test_prosjek` iz originala); neispravne rezervacije |
| Konkretne klase | `CsvIzvor` i `DatotekaIzvjestavac` preko privremenog foldera `tmp_path` (radi i na Windowsu) |

## 6. Rad sa AI asistentom

**Alat:** Claude.

**Upit 1, analiza (šablon sa slajda 16):**

> Uloga: iskusni softverski arhitekta.
> Zadatak: analizirati priloženi Python kod.
> 1. Navesti narušene SOLID principe, sa brojem linije.
> 2. Objasniti praktičnu posljedicu svakog narušavanja.
> 3. Predložiti refaktoring uz kratak primjer.
> 4. Predložiti tri testa koja potvrđuju da se ponašanje nije promijenilo.
> Ograničenje: ne uvoditi apstrakcije koje problem ne zahtijeva.
> [kod iz notebook-a]

**Upit 2, refaktoring:**

> Refaktoriši kod po principima S i D. Uvedi Protocol za izvor podataka i za izvještavanje.
> Python 3.12, type hints, samo standardna biblioteka. Napiši pytest testove sa zamjenskim
> izvorom podataka. Rezultat za početne podatke mora ostati 805.

### Ispravke i provjere generisanog koda

<!-- Prilagoditi ovaj dio onome što je AI stvarno predložio u tvom razgovoru. -->

1. **Netačni komentari u originalu.** Pokretanjem je utvrđeno da `skupa_nocenja` vraća sva
   tri gosta, a ne `['Marko']`, i da `Standardna` vraća `300`, a ne `390.0`. Ponašanje je
   zadržano (prag `>= 240`), a prag je sada parametar `prag_skupo`. Dodati su testovi za oba slučaja.
2. **`int` umjesto `float`.** `Standardna.cijena` sada vraća `float(osnovna)`.
3. **Previše apstrakcija.** Računanje (`iznos`, `prosjecna_cijena`) je ostalo u običnim
   funkcijama, bez posebnih klasa i interfejsa, jer ima samo jednu varijantu.
4. **Validacija.** `Rezervacija.__post_init__` odbija prazno ime, noći ≤ 0, negativnu cijenu
   i popust van [0, 1]. U originalu se provjeravao samo popust.
5. **Colab putanja u testu.** Zamijenjena je pytest fixture-om `tmp_path`.
6. **Provjera alatima.** `ruff check` i `mypy` prolaze bez grešaka na novom kodu (original
   je izuzet iz provjere jer se čuva neizmijenjen).
