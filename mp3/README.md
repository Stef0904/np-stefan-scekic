# Mini projekat 3: testiran i obezbijeđen API

**Predmet:** Napredno programiranje · **Bodovi:** 6 · **Format:** FastAPI, pytest, GitHub Actions

## 1. Zadatak

- Koristiti API iz nedjelje 5 ili kreirati novi sa dva endpointa
- Najmanje osam pytest testova (uključujući neispravne unose i granične slučajeve)
- GitHub Actions workflow: ruff, mypy, pytest
- Pokrenuti bandit i pip-audit, ispraviti ili obrazložiti nalaze
- U README-u opisati najmanje tri rizika i mjere njihovog smanjenja

## 2. API

Polazna tačka je servis za obračun cijene sa slajda 14 (nedjelja 5). Proširen je tako da
koristi tarife i obračun iz Mini projekta 1 (`mp1.tarife`, `mp1.obracun`), umjesto da se
ista formula piše dva puta.

| Endpoint | Metod | Zaštita | Opis |
|---|---|---|---|
| `/health` | GET | javno | Vraća `{"status": "ok"}`. Služi za provjeru da servis radi. |
| `/cijena` | POST | `X-API-Key` | Računa iznos rezervacije: noći × cijena po tarifi × (1 − popust). |

Primjer zahtjeva i odgovora za `/cijena`:

```json
{"noci": 3, "cijena_noci": 80, "popust": 0.1, "tarifa": "standardna"}
```
```json
{"iznos": 216.0, "cijena_po_tarifi": 80.0, "tarifa": "standardna"}
```

Pravila za ulaz (`mp3/modeli.py`, Pydantic): `noci` od 1 do 30, `cijena_noci` veća od 0 i
najviše 10 000, `popust` od 0 do 1, `tarifa` je `standardna` ili `sezonska`. Nepoznata
polja se odbijaju. Svaki prekršaj vraća **422** sa opisom greške.

| Fajl | Sadržaj |
|---|---|
| `mp3/main.py` | FastAPI aplikacija i dva endpointa |
| `mp3/modeli.py` | Pydantic modeli ulaza i izlaza (validacija) |
| `mp3/bezbjednost.py` | provjera API ključa iz varijable okruženja |
| `tests/test_mp3.py` | testovi |
| `.github/workflows/ci.yml` | CI: ruff, mypy, pytest, bandit, pip-audit |

## 3. Pokretanje na svom računaru (Windows, PowerShell)

```powershell
.venv\Scripts\activate
pip install -r requirements-dev.txt
$env:NP_API_KLJUC = "moj-tajni-kljuc"     # ključ važi samo u ovom terminalu
uvicorn mp3.main:app --reload
```

Zatim u pretraživaču otvoriti **http://127.0.0.1:8000/docs** (Swagger):
1. Kliknuti **Authorize** (gore desno), upisati `moj-tajni-kljuc` i kliknuti **Authorize** → **Close**.
2. Otvoriti `POST /cijena` → **Try it out** → izmijeniti JSON → **Execute**.
3. Bez ključa isti zahtjev vraća **401**.

Server se zaustavlja sa **Ctrl+C** u terminalu.

## 4. Testovi (`tests/test_mp3.py`)

10 test funkcija, **24 slučaja** sa `parametrize`. Koriste `TestClient` (API se testira bez
pokretanja servera), fixture `klijent` i `monkeypatch` za API ključ.

| Grupa | Slučajevi |
|---|---|
| Ispravni zahtjevi | `/health` bez ključa; 4 kombinacije popusta i tarife (240, 216, 390, 130); sva polja odgovora |
| Granični slučajevi | 1 i 30 noći prolaze; popust 0 i 1 (besplatno) |
| Neispravni unosi → 422 | 0 i 31 noć; cijena 0 i negativna; popust 1.5 i −0.1; nepoznata tarifa; tekst umjesto broja; nedostaje polje; nepoznato polje `admin`; tijelo nije JSON |
| Bezbjednost | bez ključa → 401; pogrešan ključ → 401 i odgovor ne otkriva pravi ključ; server bez podešenog ključa → 503 |

## 5. CI (GitHub Actions)

Workflow `.github/workflows/ci.yml` se pokreće pri svakom `push`-u i pull request-u, na
Ubuntu-u sa Python-om 3.12. Koraci: `ruff check` i `ruff format --check`, `mypy`, `pytest`,
`bandit`, `pip-audit`. Ako bilo koji korak padne, cijeli job je crven.

Verzije paketa su fiksirane u `requirements-dev.txt`, tako da CI i lokalni računar koriste
iste verzije, a `pip-audit` provjerava tačno te verzije. Workflow ima samo dozvolu
`contents: read`.

## 6. Bezbjednosni pregled

### bandit

```
bandit -r dz1 mp1 mp2 mp3
```

| Nalaz | Gdje | Odluka |
|---|---|---|
| B101 `assert_used` (Low) | `mp1/original_skripta.py:59` | **Obrazloženo i izuzeto.** To je originalni Colab skript iz MP1, sačuvan neizmijenjen samo radi poređenja i nigdje se ne uvozi. U CI-u se izuzima sa `-x mp1/original_skripta.py`. |

Na novom kodu (`dz1`, `mp1`, `mp2`, `mp3`) bandit ne prijavljuje nijedan nalaz. Testovi se
ne skeniraju, jer pytest namjerno koristi `assert`.

### pip-audit

```
pip-audit -r requirements-dev.txt
```

Rezultat 8.12.2026: **No known vulnerabilities found**. Nove ranjivosti se objavljuju
stalno, pa CI ponavlja provjeru pri svakom push-u.

Usput je uočeno upozorenje `StarletteDeprecationWarning`: FastAPI `TestClient` više ne
preporučuje paket `httpx`. U `requirements-dev.txt` je zamijenjen sa `httpx2`.

## 7. Rizici i mjere

| # | Rizik (OWASP) | Šta bi se moglo desiti | Mjera u ovom projektu |
|---|---|---|---|
| 1 | **Neovlašćen pristup** (Broken Authentication) | Bilo ko na internetu koristi `/cijena`, troši resurse ili zloupotrebljava servis | `/cijena` traži `X-API-Key`; ključ se poredi sa `secrets.compare_digest` (otporno na timing napad); ako ključ nije podešen, server odbija sve (503), umjesto da pusti sve |
| 2 | **Tajne u kodu** (Sensitive Data Exposure) | API ključ završi u Git historiji i javnom repozitorijumu | Ključ se čita samo iz varijable okruženja `NP_API_KLJUC`; `.env` je u `.gitignore`; testovi koriste lažni ključ preko `monkeypatch`; odgovor na grešku ne sadrži ključ (test) |
| 3 | **Nepouzdan unos** (Injection / Improper Input Validation) | Negativne cijene, ogromni brojevi, nepoznata polja (`"admin": true`) ili pogrešni tipovi daju pogrešan obračun ili rušenje | Pydantic sa granicama za svako polje, `Literal` za tarifu, `extra="forbid"`; 11 testova za neispravan unos |
| 4 | **Ranjive zavisnosti** (Vulnerable Components) | Poznat propust u FastAPI-ju ili drugom paketu | Fiksirane verzije i `pip-audit` u CI-u pri svakom push-u |
| 5 | **Nesigurna deserijalizacija** | `pickle` nad tuđim podacima izvršava tuđi kod | API prima samo JSON; `pickle` se ne koristi nigdje u projektu |

Šta **nije** pokriveno (za produkciju): HTTPS (rješava ga platforma, npr. Cloud Run), ograničenje
broja zahtjeva (rate limiting) i rotacija ključeva preko secret manager-a.

## 8. Rad sa AI asistentom

**Alat:** Claude.

**Upit 1, API:**

> Python 3.12, FastAPI, Pydantic v2. Proširi servis za obračun cijene sa predavanja
> (`/cijena`, `/health`) tako da koristi tarife iz mog modula `mp1.tarife`. `/cijena` zaštiti
> API ključem iz varijable okruženja. Bez tajni u kodu. Type hints.

**Upit 2, testovi:**

> Napiši pytest testove za ovaj API sa TestClient-om: ispravni zahtjevi, granični slučajevi,
> neispravni unosi (422) i autentikacija (401). Koristi fixture i parametrize, a ključ postavi
> preko monkeypatch-a.

**Upit 3, CI i bezbjednost:**

> Napravi GitHub Actions workflow koji pokreće ruff, mypy, pytest, bandit i pip-audit.
> Objasni svaki nalaz bandit-a i predloži da li ga ispraviti ili obrazložiti.

### Ispravke i provjere generisanog koda

<!-- Prilagoditi ovaj dio onome što je AI stvarno predložio u tvom razgovoru. -->

1. **Poređenje ključa sa `==`.** Zamijenjeno sa `secrets.compare_digest`.
2. **Ključ nije podešen.** Prvi prijedlog bi pustio sve zahtjeve ako `NP_API_KLJUC` ne postoji.
   Sada server vraća 503 i postoji test za to.
3. **Nepoznata polja.** Pydantic ih podrazumijevano tiho ignoriše; dodat je `extra="forbid"`.
4. **Zastarjele verzije akcija.** Slajd 12 koristi `actions/checkout@v4` i `setup-python@v5`
   uz napomenu da se verzije mijenjaju. Provjereno je i korišćeno `@v7`.
5. **`httpx` upozorenje.** Prepoznato pokretanjem testova i zamijenjeno sa `httpx2`.
6. **bandit nad testovima.** Prijavio bi desetine `assert` nalaza; testovi su izostavljeni iz
   skeniranja, a jedini nalaz u kodu je obrazložen gore.
