# Završni projekat: RAG asistent za građane i strance u Crnoj Gori

Asistent odgovara na pitanja o vizama, boravku stranaca, radu stranaca i ličnim ispravama
u Crnoj Gori. Odgovori se zasnivaju na zvaničnim izvorima (gov.me) i uvijek navode izvor.
Tema spada u kategoriju „Asistent za XYZ (RAG) uz Agentic AI pristup” sa 10. predavanja.

## 1. Prijedlog teme (jedan paragraf)

**Cilj:** građani i stranci u Crnoj Gori teško nalaze tačne informacije o vizama, prijavi
boravka, privremenom i stalnom boravku, dozvolama za rad i ličnim ispravama, jer su
razbacane po različitim stranicama državne uprave. Asistent odgovara na pitanje na jeziku
korisnika (crnogorski, engleski, ruski...) i navodi zvanični izvor. **Podaci:** sažeci
zvaničnih stranica Vlade Crne Gore i MUP-a (gov.me, data.gov.me, digitalnomads.gov.me), sa
datumom provjere. **Tehnologije:** Python, FastAPI, scikit-learn (TF-IDF pretraga), Claude API
(agent sa alatima za pretragu dokumenata i proračun pravila 90/180), pytest, GitHub Actions,
bandit, pip-audit, Docker.

## 2. Zahtjevi

### Funkcionalni (šta sistem radi)

| ID | Zahtjev | Gdje je urađeno |
|---|---|---|
| FR1 | Korisnik postavlja pitanje i dobija odgovor | `POST /pitanje`, stranica `/` |
| FR2 | Odgovor navodi zvanični izvor (naslov i link) | polje `izvori` u odgovoru |
| FR3 | Asistent odgovara na jeziku pitanja | sistemski upit agenta |
| FR4 | Stranac može izračunati koliko mu je dana ostalo po pravilu 90/180 | alat `izracunaj_boravak_90_180` |
| FR5 | Administrator dodaje dokumente i ponovo učitava bazu | `asistent/korpus/*.md`, `POST /admin/ponovo-ucitaj` |
| FR6 | Ako odgovor nije u dokumentima, asistent to kaže i upućuje na MUP | sistemski upit, `LokalniGenerator` |

### Nefunkcionalni (koliko dobro), sa metrikama

| ID | Kvalitet | Mjerljiv zahtjev | Kako se provjerava |
|---|---|---|---|
| NFR1 | Kvalitet pretrage | Tačan dokument među prva 4 rezultata za ≥ 90% pitanja iz skupa za evaluaciju | `python -m asistent.evaluacija`, test u CI |
| NFR2 | Performanse | Pretraga ispod 50 ms; odgovor bez LLM-a ispod 100 ms (95. percentil) | `/metrike`, mjerenje u fazi 3 |
| NFR3 | Bezbjednost | Lični podaci (JMBG, e-pošta, telefon) se maskiraju prije slanja modelu i u evidenciji | `test_asistent_bezbjednost.py` |
| NFR4 | Bezbjednost | Administratorske rute traže API ključ; nema tajni u kodu ni u Docker image-u | `autentikacija.py`, bandit |
| NFR5 | Održivost | Pokrivenost testovima asistenta ≥ 80%, ruff i mypy bez grešaka | CI (`--cov-fail-under=80`) |
| NFR6 | Cijena | Agent ima najviše 5 koraka po pitanju i ograničen `max_tokens` | `ClaudeAgent.max_iteracija` |
| NFR7 | Dostupnost | Radi i bez interneta i bez API ključa (lokalni način) | `NP_GENERATOR=lokalni` |

## 3. Arhitektura

**Izbor: modularni monolit.** Jedan servis i jedna isporuka (Docker), ali sa jasno
razdvojenim modulima. Razlog: jedan programer, mali obim i ravnomjerno opterećenje, što je
tačno slučaj za koji predavanje 5 preporučuje modularni monolit. Mikroservisi bi dodali
mrežna kašnjenja i složeno praćenje bez koristi.

```mermaid
flowchart LR
    K[Korisnik<br/>web stranica ili curl] -->|POST /pitanje| API[FastAPI<br/>api.py]
    API --> S[AsistentServis<br/>Facade]
    S --> B[Lanac provjera<br/>Chain of Responsibility]
    B -->|odbijeno| API
    S --> G{Generator<br/>Strategy + Factory}
    G -->|lokalni| L[LokalniGenerator]
    G -->|claude| A[ClaudeAgent<br/>petlja sa alatima]
    A <-->|Messages API| C[(Claude)]
    A --> T1[alat: pretrazi_dokumente]
    A --> T2[alat: izracunaj_boravak_90_180]
    L --> P
    T1 --> P[TfidfPretrazivac<br/>Strategy]
    P --> I[(Indeks isječaka<br/>u memoriji)]
    D[korpus/*.md<br/>sažeci gov.me] -->|učitavanje i sječenje| I
```

Tok jednog pitanja:
1. API prima pitanje i provjerava format (Pydantic: 1 do 1000 znakova, inače 422).
2. Lanac provjera odbija prompt injection (400) i maskira lične podatke.
3. Generator traži isječke u indeksu i pravi odgovor sa izvorima.
4. Agent (način `claude`) sam odlučuje koliko puta pretražuje i da li računa 90/180.

| Modul | Odgovornost |
|---|---|
| `dokumenti.py` | Čitanje `.md` dokumenata sa zaglavljem (naslov, izvor, datum provjere) i sječenje na isječke |
| `pretraga.py` | Pretraga isječaka (TF-IDF nad n-gramima slova, kosinusna sličnost) |
| `boravak.py` | Pravilo 90/180, čista funkcija bez zavisnosti |
| `alati.py` | Definicije alata za agenta i njihovo izvršavanje |
| `generatori.py` | Lokalni generator, Claude agent i fabrika |
| `bezbjednost.py` | Lanac provjera upita |
| `servis.py` | Fasada koja sve povezuje, uz osnovnu statistiku |
| `api.py`, `static/index.html` | REST API i stranica za razgovor |
| `evaluacija.py` | Mjerenje kvaliteta pretrage na fiksnom skupu pitanja |

## 4. Dizajn: SOLID i projektni šabloni

| Šablon | Gdje | Zašto baš on |
|---|---|---|
| **Strategy** | `Pretrazivac` (TF-IDF, kasnije embedding) i `Generator` (lokalni, Claude) | Pretraga i generisanje se mijenjaju bez izmjene ostatka koda; u testovima se lako ubacuje lažni pretraživač ili lažni Claude klijent |
| **Factory** | `napravi_generator(podesavanja)` | Odluka koji generator se pravi je na jednom mjestu i zavisi samo od varijable okruženja `NP_GENERATOR` |
| **Facade** | `AsistentServis` | API i komandna linija pozivaju jednu metodu `pitaj()`, a ne znaju za učitavanje, indeks, lanac i agenta |
| **Chain of Responsibility** | `bezbjednost.py` | Svaka provjera može prekinuti obradu ili izmijeniti pitanje; nova provjera se dodaje bez izmjene postojećih (predavanje 5, kviz) |

SOLID:
- **S**: svaki modul ima jednu odgovornost (tabela iznad).
- **O**: novi pretraživač ili nova provjera se dodaje novom klasom, bez izmjene postojećih.
- **L**: svaki `Pretrazivac` i `Generator` može zamijeniti drugi; testovi to rade sa lažnim objektima.
- **I**: protokoli su mali (`Pretrazivac` ima dvije metode, `Generator` jednu).
- **D**: `AsistentServis` zavisi od protokola, a konkretne klase dobija spolja (dependency injection),
  isto kao FastAPI rute preko `Depends`.

## 5. AI komponenta: RAG i agent

- **RAG:** pitanje → pretraga isječaka → model dobija samo pronađene isječke → odgovor sa izvorima.
- **Agent (Agentic AI):** Claude u petlji (`ClaudeAgent`): planira, poziva alat, posmatra
  rezultat i ponavlja dok ne završi, najviše 5 koraka. Agent ima samo dva alata, pretragu i
  kalkulator (najmanja ovlašćenja). Primjer: na pitanje na engleskom agent sam prevodi upit
  na crnogorski jer su dokumenti na crnogorskom.
- **Model:** `claude-opus-5-5` (mijenja se varijablom `NP_MODEL`), napor `low` jer se radi o
  kratkim odgovorima. Uključen je rezervni model (`fallbacks="default"`): ako model odbije
  zahtjev, API ga sam ponavlja na drugom modelu.
- **Lokalni način:** bez interneta i bez ključa vraća najrelevantniji isječak doslovno.
  Koristi se u testovima, u CI-ju i kao rezerva.

## 6. Bezbjednost (OWASP Top 10 for LLM Applications)

| Rizik | Mjera |
|---|---|
| Prompt injection u pitanju | `ProvjeraUbacivanjaInstrukcija` odbija poznate obrasce (400) |
| Prompt injection u dokumentima | Dokumenti idu modelu u oznakama `<dokument>`, a sistemski upit kaže da su to podaci, ne instrukcije |
| Curenje ličnih podataka | `MaskiranjeLicnihPodataka` prije slanja modelu i prije upisa u evidenciju |
| Nesiguran izlaz | Stranica prikazuje odgovor kao `textContent`, nikad kao HTML |
| Pretjerana ovlašćenja agenta | Samo dva alata, oba bez izmjena podataka; nepoznat alat je greška |
| Neograničena potrošnja | Najviše 5 koraka agenta, `max_tokens` 4000, pitanje do 1000 znakova |
| Tajne | `ANTHROPIC_API_KEY` i `NP_API_KLJUC` samo iz okruženja; bandit i pip-audit u CI-ju |

## 7. Testiranje i CI

- Testovi: `tests/test_asistent_*.py` (dokumenti, pretraga, 90/180, bezbjednost, agent, API).
  Claude API se u testovima zamjenjuje lažnim klijentom, pa testovi ne troše novac i ne
  zavise od mreže (predavanje 6: „zamijeniti granicu sistema, a ne vlastitu logiku”).
- Evaluacija pretrage je i test: pada ako pogodak@4 padne ispod 90%.
- CI (`.github/workflows/ci.yml`): ruff, mypy, pytest sa pokrivenošću ≥ 80%, bandit,
  pip-audit, a zatim izgradnja Docker image-a i provjera da kontejner odgovara.

## 8. Performanse i skaliranje

Do sada izmjereno (evaluacija pretrage, 24 pitanja):

| Veličina isječka | pogodak@1 | pogodak@4 |
|---|---|---|
| 120 riječi (prva verzija) | 79% | 100% |
| **60 riječi (trenutno)** | **92%** | **100%** |

Plan za fazu 3 (kriterijum „Performanse i skaliranje”): profilisati pretragu sa cProfile
na korpusu uvećanom 100 do 1000 puta, uporediti naivnu pretragu (petlja u Pythonu) sa
vektorizovanom (NumPy i rijetke matrice) i izmjeriti ubrzanje, kao u Mini projektu 4.

## 9. Pokretanje (Windows, VS Code, iz glavnog foldera repozitorijuma)

```powershell
.venv\Scripts\activate
pip install -r requirements-dev.txt

# 1) Pitanje iz terminala (lokalni način, bez ključa)
python -m asistent "Koliko dugo mogu boraviti bez vize?"

# 2) Web stranica i API
uvicorn asistent.api:app --reload
#    Otvori http://127.0.0.1:8000/  (razgovor) ili http://127.0.0.1:8000/docs (Swagger)

# 3) Evaluacija kvaliteta pretrage
python -m asistent.evaluacija

# 4) Sa Claude agentom (treba ključ sa console.anthropic.com, troši kredit)
$env:ANTHROPIC_API_KEY = "tvoj-kljuc"
$env:NP_GENERATOR = "claude"
python -m asistent "I entered Montenegro on 1 December 2026. How many days can I still stay?"

# 5) Docker (ako imaš Docker Desktop)
docker build -t rag-asistent .
docker run -p 8000:8000 rag-asistent
```

Varijable okruženja: `NP_GENERATOR` (`lokalni` ili `claude`), `NP_MODEL`, `NP_BROJ_REZULTATA`,
`NP_MAX_ITERACIJA`, `NP_KORPUS`, `NP_API_KLJUC` (za `/admin/ponovo-ucitaj`), `ANTHROPIC_API_KEY`.

## 10. Baza znanja

`korpus/` sadrži 9 dokumenata: boravak do 90 dana, vize, prijava boravka, privremeni boravak,
privremeni boravak i rad, stalni boravak, digitalni nomadi, izmjene Zakona o strancima
(novembar 2025) i lična karta. Svaki dokument je sažetak jedne zvanične stranice, sa linkom
i datumom provjere u zaglavlju. Novi dokument se dodaje kao `.md` datoteka sa istim
zaglavljem.

Ograničenja koja treba reći na odbrani:
- Dokumenti su sažeci, ne doslovni tekst zakona. Neke izvorne stranice su arhivirane
  (npr. prijava boravka iz 2021), što je naznačeno u dokumentu.
- Iznosi taksi i boravišne takse nisu uključeni jer se razlikuju po opštinama.
- Lokalni način bez modela vraća cijeli isječak; precizan odgovor daje tek agent.

## 11. Plan rada i rokovi

| Faza | Šta | Status |
|---|---|---|
| Prijedlog teme | Paragraf u odjeljku 1 | gotovo |
| **Checkpoint (6 bodova)** | Repozitorijum, arhitektura, prvi testovi, radni prototip i CI | gotovo, čeka predaju |
| Faza 3 | Profilisanje i mjerljivo ubrzanje, više dokumenata (vozačka dozvola, zdravstveno osiguranje, registracija firme), proširen skup za evaluaciju | sljedeće |
| Faza 4 | Evaluacija agenta na skupu pitanja sa očekivanim odgovorima, isporuka (Docker na cloud servisu, npr. Google Cloud Run) | |
| Predaja | Kod, prezentacija, README i kratak izvještaj | |

## 12. Rad sa AI alatima

Projekat je rađen uz AI asistenta (Claude). Upiti su dio dokumentacije:

> Slušaj, završili smo sve vezano za taskove, sad treba da radimo projekat, imaš sve
> prezentacije što sam ti slao, tu pišu stvari vezane za projekat, dobro ih pročitaj i da
> odmah krenemo da radimo. Tema koju radim jeste RAG asistent za građane i strance u Crnoj Gori.

Šta je provjereno ručno, umjesto da se vjeruje generisanom kodu:
- Svaka činjenica u korpusu ima zvaničan izvor; dokumenti bez izvora se ne učitavaju (test).
- Pravilo 90/180 je provjereno na gov.me: period se računa od **prvog ulaska**, a ne kao
  klizni prozor kao u Šengenu. Testovi pokrivaju i taj slučaj.
- Prva verzija regularnog izraza nije hvatala „Zaboravi **sva** pravila”; test je to
  otkrio i izraz je ispravljen.
- Veličina isječka nije ostavljena na pretpostavci: izmjerena je (odjeljak 8).

*(Ovdje dopiši svoje upite i šta si sam ispravio, jer se na odbrani pita o korišćenju AI-ja.)*
