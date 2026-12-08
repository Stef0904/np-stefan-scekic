# Mini projekat 4: optimizacija i skaliranje

**Predmet:** Napredno programiranje · **Bodovi:** 6 · **Format:** Python, NumPy, Dask

## 1. Zadatak

- Odabrati sporu funkciju ili pipeline (iz vlastitog rada ili zadat)
- Profilisanjem prikazati usko grlo (timeit, cProfile ili py-spy)
- Ubrzati najmanje 5 puta (NumPy, Numba ili multiprocessing) uz isti rezultat
- Skalirati na veći skup podataka pomoću Dask-a i izmjeriti ubrzanje
- U README-u: tabela i grafik ubrzanja, zaključak i upotrijebljeni upiti

## 2. Odabrana spora funkcija

Nastavak teme rezervacija iz MP1 i MP3: **obračun prihoda hotela po mjesecima** za veliki broj
rezervacija. Za svaku rezervaciju iznos je noći × cijena × sezonski koeficijent × (1 − popust),
gdje su jun, jul i avgust skuplji 30 %. Rezultat je prihod i prosječan prihod po noćenju za
svaki od 12 mjeseci.

Podaci su sintetički (`mp4/podaci.py`, fiksno `seme=42`): noći 1–14, cijena 30–300 EUR,
popust 0, 10 ili 20 %, mjesec 1–12.

| Fajl | Sadržaj |
|---|---|
| `spora.py` | polazna verzija (Python petlja) i verzija bez uskog grla |
| `brza.py` | NumPy vektorizacija |
| `skalirano.py` | ista logika nad Dask nizovima, u blokovima |
| `benchmark.py` | profilisanje, mjerenje, tabele i grafik |
| `rezultati/` | `rezultati.md` (sve tabele + profil) i `ubrzanje.png` |

## 3. Profilisanje (cProfile)

`python -m mp4.benchmark` prvo pokreće polaznu verziju pod `cProfile`-om. Izvod
(200 000 rezervacija):

```
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
   200000    0.158    0.000    0.158    0.000 spora.py:14(sezonski_koeficijent)
   200000    0.075    0.000    0.233    0.000 spora.py:20(iznos_rezervacije)
        1    0.060    0.060    0.293    0.293 spora.py:24(prihod_po_mjesecu)
```

**Usko grlo:** `sezonski_koeficijent` troši više od polovine ukupnog vremena, jer pri **svakom**
pozivu iznova pravi rječnik od 12 mjeseci. Drugi trošak je sama Python petlja: 400 000 poziva
funkcija za 200 000 redova.

## 4. Optimizacija u dva koraka

1. **Ukloniti usko grlo iz profila** (`prihod_po_mjesecu_bez_uskog_grla`): tabela se pravi
   jednom, na nivou modula. I dalje je čist Python.
2. **Vektorizacija u NumPy-u** (`brza.py`): nema petlje. Koeficijent se uzima indeksiranjem
   niza (`KOEFICIJENTI[mjesec - 1]`), a sabiranje po mjesecima radi `np.bincount` sa težinama.

**Isti rezultat:** `benchmark.py` prije mjerenja provjerava `np.allclose` za sve tri verzije, a
testovi (`tests/test_mp4.py`) to provjeravaju i na ručno izračunatom primjeru.

## 5. Skaliranje sa Daskom

`skalirano.py` koristi istu formulu, ali nad `dask.array` nizovima podijeljenim u blokove od
2 000 000 rezervacija. Podaci se generišu unutar blokova, pa nikad nijesu svi u memoriji
odjednom. Mjeri se cijeli posao (generisanje + obračun) za NumPy i za Dask sa 1, 2, 4… niti.

## 6. Rezultati

Tabele ispod piše `benchmark.py` automatski (između oznaka), a grafik je u
`rezultati/ubrzanje.png`. Brojevi zavise od računara.

<!-- REZULTATI_POCETAK -->
Računar: Windows AMD64, 8 jezgara, Python 3.13.5. Datum: 08.12.2026 15:08.

### Ubrzanje (1,000,000 rezervacija)

| Verzija | Vrijeme [s] | Ubrzanje |
|---|---:|---:|
| Polazna (Python petlja) | 2.0287 | x1.0 |
| Bez uskog grla (Python) | 0.3115 | x6.5 |
| NumPy vektorizacija | 0.0261 | x77.8 |

### Skaliranje sa Daskom (20,000,000 rezervacija, generisanje + obračun)

| Način | Vrijeme [s] | Ubrzanje u odnosu na NumPy |
|---|---:|---:|
| NumPy, sve u memoriji | 1.453 | x1.00 |
| Dask, 1 radnik(a) | 2.504 | x0.58 |
| Dask, 2 radnik(a) | 1.864 | x0.78 |
| Dask, 4 radnik(a) | 1.785 | x0.81 |
| Dask, 8 radnik(a) | 1.865 | x0.78 |

Veliki skup: **100,000,000** rezervacija obrađeno Daskom za **9.45 s**. NumPy bi samo za ulazne kolone trebao oko 3.2 GB memorije; Dask drži u memoriji samo nekoliko blokova istovremeno.
<!-- REZULTATI_KRAJ -->

![Grafik ubrzanja](rezultati/ubrzanje.png)

## 7. Zaključak

Mjerenja su rađena na dva računara: na mom laptopu (Windows, 8 jezgara, tabele iznad) i na
Linux serveru sa 4 jezgra (radi poređenja).

- **Profilisanje se isplatilo:** jedna izmjena koju je pokazao cProfile (tabela van petlje)
  daje 3,5 do 6,5 puta brži kod, bez novih biblioteka. To je već iznad cilja od 5 puta na
  laptopu, i to u čistom Python-u.
- **NumPy daje daleko najveći dobitak:** 35 do 78 puta na 1 000 000 rezervacija, jer se petlja
  izvršava u kompajliranom C kodu umjesto u Python-u. Cilj od 5 puta je ispunjen sa velikom
  rezervom, pa Numba i multiprocessing nijesu bili potrebni.
- **Dask nije automatski brži.** Na laptopu je Dask bio **sporiji** od NumPy-a za svaki broj
  niti (x0,58 do x0,81), a na Linux serveru sa 4 niti oko 2 puta brži. Razlozi:
  - NumPy već radi u brzom C kodu, pa Dask nema mnogo posla koji bi ubrzao.
  - Dask plaća dodatni trošak: pravi graf zadataka, raspoređuje blokove i spaja rezultate.
  - Ovaj posao je ograničen brzinom memorije, a ne procesorom, pa više niti ne pomaže.
    Na laptopu se poslije 4 niti vrijeme više ne mijenja.
  - Dio posla ostaje serijski (zakon Amdahla iz nedjelje 8).
- **Glavna prednost Daska je memorija, ne brzina:** 100 miliona rezervacija bi u NumPy-u
  tražilo oko 3,2 GB samo za ulazne kolone (plus privremene nizove), dok je Dask obradio
  cijeli skup držeći u memoriji samo nekoliko blokova. Za ovakav obračun na jednom računaru
  NumPy je bolji izbor do desetak miliona redova. Dask ima smisla kad podaci ne staju u
  memoriju ili kad se posao seli na klaster sa više mašina.

## 8. Pokretanje

```powershell
.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m mp4.benchmark --brzo      # proba, oko 10 sekundi
python -m mp4.benchmark             # puno mjerenje, 1 do 3 minuta
pytest tests/test_mp4.py -v
```

## 9. Rad sa AI asistentom

**Alat:** Claude.

**Upit 1, izbor i profilisanje:**

> Python 3.13. Imam funkciju koja u petlji kroz listu rječnika računa prihod hotela po
> mjesecima (noći × cijena × sezonski koeficijent × (1 − popust)). Pokaži kako da je
> profilišem sa cProfile i timeit i objasni kako da pročitam izlaz (tottime, cumtime).

**Upit 2, ubrzanje:**

> Ubrzaj ovu funkciju najmanje 5 puta pomoću NumPy-a. Rezultat mora biti isti kao u polaznoj
> verziji; dodaj provjeru sa np.allclose. Objasni zašto je vektorizovana verzija brža.

**Upit 3, Dask:**

> Prepiši NumPy verziju za dask.array tako da podaci budu podijeljeni u blokove i da se
> generišu unutar blokova. Napiši mjerenje za 1, 2 i 4 niti i grafik ubrzanja u matplotlib-u.

### Ispravke i provjere generisanog koda

<!-- Prilagoditi ovaj dio onome što je AI stvarno predložio u tvom razgovoru. -->

1. **Nepravedno mjerenje.** Pretvaranje NumPy nizova u listu rječnika je izbačeno iz mjerenja
   spore verzije, inače bi ona izgledala još sporije nego što jeste.
2. **Jedno mjerenje nije dovoljno.** Umjesto jednog `time.time()` koristi se
   `timeit.repeat` i uzima najbolje od 3 mjerenja.
3. **Dijeljenje nulom.** Mjesec bez rezervacija bi dao `nan`; koristi se `np.divide(..., where=noci > 0)`
   i postoji test za to.
4. **„Dask je uvijek brži“.** Mjerenje je pokazalo suprotno za 1 radnika; zaključak je napisan
   prema izmjerenim brojevima, a ne prema očekivanju.
5. **`assert` u kodu.** Provjere u `benchmark.py` su prvo bile `assert`; bandit ih prijavljuje
   (B101) i Python ih briše sa `-O`, pa su zamijenjene sa `raise RuntimeError`.
