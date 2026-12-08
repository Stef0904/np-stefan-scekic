# Rezultati mjerenja

Računar: Windows AMD64, 8 jezgara, Python 3.13.5. Datum: 08.12.2026 15:08.

## Ubrzanje (1,000,000 rezervacija)

| Verzija | Vrijeme [s] | Ubrzanje |
|---|---:|---:|
| Polazna (Python petlja) | 2.0287 | x1.0 |
| Bez uskog grla (Python) | 0.3115 | x6.5 |
| NumPy vektorizacija | 0.0261 | x77.8 |

## Skaliranje sa Daskom (20,000,000 rezervacija, generisanje + obračun)

| Način | Vrijeme [s] | Ubrzanje u odnosu na NumPy |
|---|---:|---:|
| NumPy, sve u memoriji | 1.453 | x1.00 |
| Dask, 1 radnik(a) | 2.504 | x0.58 |
| Dask, 2 radnik(a) | 1.864 | x0.78 |
| Dask, 4 radnik(a) | 1.785 | x0.81 |
| Dask, 8 radnik(a) | 1.865 | x0.78 |

Veliki skup: **100,000,000** rezervacija obrađeno Daskom za **9.45 s**. NumPy bi samo za ulazne kolone trebao oko 3.2 GB memorije; Dask drži u memoriji samo nekoliko blokova istovremeno.

## Profil spore verzije (cProfile, sortirano po tottime)

```
400002 function calls in 0.570 seconds

   Ordered by: internal time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
   200000    0.355    0.000    0.355    0.000 spora.py:14(sezonski_koeficijent)
   200000    0.125    0.000    0.479    0.000 spora.py:20(iznos_rezervacije)
        1    0.091    0.091    0.570    0.570 spora.py:24(prihod_po_mjesecu)
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```
