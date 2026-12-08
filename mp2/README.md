# Mini projekat 2: mini okvir za ML eksperimente

**Predmet:** Napredno programiranje · **Bodovi:** 6 · **Format:** Python, pytest, scikit-learn

## 1. Zadatak

- **Factory** za modele (linearni, stablo odlučivanja, kNN iz scikit-learn-a)
- **Strategy** za metrike i **Observer** za praćenje treninga
- **Template Method** za tok eksperimenta i **Decorator** za mjerenje vremena
- Demonstracija na skupu **iris**, najmanje pet pytest testova
- README sa **Mermaid dijagramom klasa** i opisom upotrebe AI alata

> Pretpostavka: iris je problem klasifikacije, pa je „linearni“ model
> `LogisticRegression` (linearni klasifikator), a ne `LinearRegression`.

## 2. Gdje je koji šablon

| Šablon | Fajl | Šta rješava |
|---|---|---|
| Factory | `fabrika.py` → `napravi_model("knn")` | Ostatak koda ne uvozi scikit-learn klase. Novi model se dodaje jednim redom u registar. |
| Strategy | `metrike.py` → `METRIKE`, `dohvati_metriku` | Metrike su zamjenjive funkcije istog potpisa, bez lanca `if/elif` (kao na slajdu 6). |
| Observer | `posmatraci.py` → `IspisPosmatrac`, `DnevnikPosmatrac`, `AlarmPosmatrac` | Eksperiment objavljuje događaje i ne zna ko ih prati (kao Keras callbacks). |
| Template Method | `eksperiment.py` → `Eksperiment.pokreni` | Redoslijed `ucitaj → pripremi → treniraj → evaluiraj` je fiksan; `IrisEksperiment` mijenja samo `ucitaj`. |
| Decorator | `dekoratori.py` → `@mjeri_vrijeme` | Mjeri trajanje koraka bez izmjene njihovog koda; vremena idu u `Rezultat.vremena`. |

Događaji koje eksperiment objavljuje, redom: `pocetak`, `podaci_spremni`, `trening_zavrsen`,
`metrika` (jednom za svaku metriku), `kraj`.

## 3. Dijagram klasa

```mermaid
classDiagram
    class Eksperiment {
        <<abstract>>
        +naziv_modela: str
        +metrike: dict
        +posmatraci: list
        +vremena: dict
        +pokreni() Rezultat
        +pretplati(posmatrac)
        +ucitaj()* Podaci
        +pripremi(podaci) Podaci
        +treniraj(podaci) model
        +evaluiraj(model, podaci) dict
    }
    class IrisEksperiment {
        +test_udio: float
        +seme: int
        +ucitaj() Podaci
    }
    class Posmatrac {
        <<Protocol>>
        +obavijesti(dogadjaj, podaci)
    }
    class IspisPosmatrac
    class DnevnikPosmatrac
    class AlarmPosmatrac
    class Fabrika {
        <<modul>>
        +napravi_model(naziv) ClassifierMixin
    }
    class Metrike {
        <<modul>>
        +tacnost(y, p) float
        +f1_makro(y, p) float
        +dohvati_metriku(naziv) Metrika
    }
    class mjeri_vrijeme {
        <<decorator>>
    }
    class Rezultat {
        +naziv_modela: str
        +metrike: dict
        +vremena: dict
    }

    Eksperiment <|-- IrisEksperiment : Template Method
    Posmatrac <|.. IspisPosmatrac
    Posmatrac <|.. DnevnikPosmatrac
    Posmatrac <|.. AlarmPosmatrac
    Eksperiment o-- Posmatrac : Observer
    Eksperiment ..> Fabrika : Factory
    Eksperiment ..> Metrike : Strategy
    Eksperiment ..> mjeri_vrijeme : Decorator
    Eksperiment ..> Rezultat
```

## 4. Pokretanje

Iz glavnog foldera repozitorijuma, sa aktiviranim `.venv`:

```powershell
pip install -r requirements-dev.txt     # sada instalira i scikit-learn
python -m mp2.main                      # tri modela na iris skupu
pytest tests/test_mp2.py -v             # testovi
```

Na kraju ispisa je tabela (vremena se razlikuju od računara do računara):

```
model          tacnost          f1  preciznost       odziv  trening [ms]
------------------------------------------------------------------------
knn              0.978       0.978       0.979       0.978          1.43
linearni         0.933       0.933       0.935       0.933         21.35
stablo           0.933       0.933       0.944       0.933          1.29
```

Podjela je 70 % trening / 30 % test (105 / 45 cvjetova), stratifikovana i sa fiksnim
`seme=42`, pa su metrike iste pri svakom pokretanju.

## 5. Testovi (`tests/test_mp2.py`)

15 test funkcija (19 slučajeva sa `parametrize`), bar dvije za svaki šablon:

| Šablon | Testovi |
|---|---|
| Factory | pravi ispravnu klasu za sva tri naziva; prosljeđuje parametre; nepoznat naziv → `ValueError`; svaki poziv vraća novi objekat |
| Strategy | poznate vrijednosti tačnosti i F1 izračunate ručno; izbor po nazivu i greška za nepoznatu metriku |
| Observer | događaji stižu tačnim redom; dva posmatrača dobijaju iste događaje; alarm reaguje samo ispod praga |
| Template Method | `LazniEksperiment` sa 4 ručno zadate tačke potvrđuje redoslijed koraka; apstraktna klasa se ne može instancirati |
| Decorator | vremena se upisuju za `ucitaj`, `treniraj`, `evaluiraj`; dekorator čuva ime i rezultat funkcije |
| Iris | svaki model ima tačnost > 0.85; isto `seme` daje iste rezultate |

## 6. Rad sa AI asistentom

**Alat:** Claude.

**Upit 1, dizajn:**

> Uloga: iskusni softverski inženjer. Python 3.12, scikit-learn.
> Napravi mali okvir za ML eksperimente na skupu iris koji koristi: Factory za modele
> (linearni, stablo, kNN), Strategy za metrike, Observer za praćenje treninga, Template Method
> za tok eksperimenta i Decorator za mjerenje vremena. Type hints, imena na našem jeziku.
> Ograničenje: ne uvoditi apstrakcije koje problem ne zahtijeva.

**Upit 2, testovi:**

> Napiši pytest testove tako da svaki šablon ima bar dva testa. Za Template Method koristi
> mali ručno zadat skup podataka umjesto iris-a. Testovi moraju biti ponovljivi.

**Upit 3, poređenje alternativa (šablon sa slajda 15):**

> Za metrike predloži dva pristupa: (a) klase koje implementiraju Strategy, (b) rječnik
> funkcija. Uporedi ih po čitljivosti, testiranju i dužini koda i preporuči jedan.

### Odluke i ispravke generisanog koda

<!-- Prilagoditi ovaj dio onome što je AI stvarno predložio u tvom razgovoru. -->

1. **Metrike kao funkcije, ne klase.** Na slajdu 15 se upozorava da AI predlaže klase gdje je
   dovoljna funkcija. Izabran je rječnik funkcija (`METRIKE`), isti pristup kao na slajdu 6.
2. **„Linearni“ model.** `LinearRegression` nije klasifikator i na iris skupu daje decimalne
   brojeve umjesto klasa. Zamijenjen je sa `LogisticRegression(max_iter=1000)`, jer sa
   podrazumijevanih 100 iteracija može da javi upozorenje da nije konvergirao.
3. **Neponovljivi rezultati.** Stablo odlučivanja bez `random_state` može dati različite
   rezultate pri svakom pokretanju. Fabrika postavlja `random_state=42`, a podjela podataka
   koristi `seme` i `stratify=y`.
4. **Dekorator bez `functools.wraps`.** Bez njega metoda gubi ime, pa se vremena ne bi upisala
   pod `treniraj`, `ucitaj`... Dodat je `wraps` i test koji to provjerava.
5. **Makro prosjek.** Iris ima tri klase, pa F1, preciznost i odziv traže `average="macro"`;
   bez toga scikit-learn baca grešku.
6. **Provjera alatima.** `ruff check` i `mypy` prolaze bez grešaka.
