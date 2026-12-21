# np-stefan-scekic

![CI](https://github.com/Stef0904/np-stefan-scekic/actions/workflows/ci.yml/badge.svg)

Repozitorijum za predmet **Napredno programiranje**. Isti repozitorijum se koristi za sve
domaće zadatke, mini projekte i završni projekat.

## Sadržaj

| Folder | Zadatak |
|---|---|
| `dz1/` | Domaći 1: priprema okruženja, funkcija `prosjecna_cijena` i testovi |
| `mp1/` | Mini projekat 1: refaktoring obrade rezervacija (SOLID: S i D) |
| `mp2/` | Mini projekat 2: mini okvir za ML eksperimente (projektni šabloni) |
| `mp3/` | Mini projekat 3: testiran i obezbijeđen API (FastAPI, CI, bezbjednost) |
| `mp4/` | Mini projekat 4: optimizacija i skaliranje (cProfile, NumPy, Dask) |
| `asistent/` | **Završni projekat: RAG asistent za građane i strance u Crnoj Gori** ([opis](asistent/README.md)) |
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
python -m mp1.main
python -m mp1.main data/rezervacije.csv sezonska
python -m mp2.main
python -m mp4.benchmark
python -m asistent "Koliko dugo mogu boraviti bez vize?"
uvicorn asistent.api:app --reload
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

Detaljan opis, dijagram, testovi i rad sa AI alatom su u [mp1/README.md](mp1/README.md).

## Mini projekat 2: mini okvir za ML eksperimente

Factory, Strategy, Observer, Template Method i Decorator na skupu iris. Detalji, dijagram
klasa, testovi i rad sa AI alatom su u [mp2/README.md](mp2/README.md).

## Mini projekat 3: testiran i obezbijeđen API

FastAPI sa dva endpointa, 24 testa, GitHub Actions (ruff, mypy, pytest, bandit, pip-audit) i
pregled rizika. Detalji su u [mp3/README.md](mp3/README.md).

## Mini projekat 4: optimizacija i skaliranje

Profilisanje obračuna prihoda po mjesecima, ubrzanje NumPy-em (više od 5 puta, isti rezultat) i
skaliranje Daskom, sa tabelom i grafikom. Detalji su u [mp4/README.md](mp4/README.md).
