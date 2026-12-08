"""Mjerenje: profilisanje, ubrzanje i skaliranje. Pravi tabele i grafik u mp4/rezultati/.

Pokretanje iz glavnog foldera:
    python -m mp4.benchmark            (puno mjerenje, 1 do 3 minuta)
    python -m mp4.benchmark --brzo     (manji skupovi, za probu)
"""

from __future__ import annotations

import argparse
import cProfile
import io
import os
import platform
import pstats
import time
import timeit
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # crta u fajl, bez otvaranja prozora
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from mp4 import brza, skalirano, spora  # noqa: E402
from mp4.podaci import generisi  # noqa: E402

FOLDER = Path(__file__).parent / "rezultati"
README = Path(__file__).parent / "README.md"
POCETAK, KRAJ = "<!-- REZULTATI_POCETAK -->", "<!-- REZULTATI_KRAJ -->"


def najbolje_vrijeme(fn: Callable[[], Any], ponavljanja: int = 3) -> float:
    """Najkraće od nekoliko mjerenja (najmanje zavisi od drugih programa na računaru)."""
    return min(timeit.repeat(fn, number=1, repeat=ponavljanja))


def korak_profil(n: int) -> str:
    print(f"\n[1/3] Profilisanje spore verzije (cProfile, {n:,} rezervacija)...")
    lista = generisi(n).kao_lista()
    profiler = cProfile.Profile()
    profiler.enable()
    spora.prihod_po_mjesecu(lista)
    profiler.disable()
    tok = io.StringIO()
    pstats.Stats(profiler, stream=tok).strip_dirs().sort_stats("tottime").print_stats(6)
    izvjestaj = tok.getvalue()
    print(izvjestaj)
    return izvjestaj


def korak_ubrzanje(n: int) -> list[tuple[str, float]]:
    print(f"[2/3] Ubrzanje na {n:,} rezervacija (timeit, najbolje od 3)...")
    rez = generisi(n)
    lista = rez.kao_lista()  # pretvaranje nije dio mjerenja

    p_spora, pr_spora = spora.prihod_po_mjesecu(lista)
    p_pop, pr_pop = spora.prihod_po_mjesecu_bez_uskog_grla(lista)
    p_brza, pr_brza = brza.prihod_po_mjesecu(rez)
    if not (np.allclose(p_spora, p_pop) and np.allclose(pr_spora, pr_pop)):
        raise RuntimeError("Verzija bez uskog grla ne daje isti rezultat!")
    if not (np.allclose(p_spora, p_brza) and np.allclose(pr_spora, pr_brza)):
        raise RuntimeError("NumPy verzija ne daje isti rezultat!")
    print("  Provjera: sve tri verzije daju isti rezultat. OK")

    vremena = [
        ("Polazna (Python petlja)", najbolje_vrijeme(lambda: spora.prihod_po_mjesecu(lista))),
        (
            "Bez uskog grla (Python)",
            najbolje_vrijeme(lambda: spora.prihod_po_mjesecu_bez_uskog_grla(lista)),
        ),
        ("NumPy vektorizacija", najbolje_vrijeme(lambda: brza.prihod_po_mjesecu(rez))),
    ]
    for naziv, t in vremena:
        print(f"  {naziv:<26} {t:8.4f} s   ubrzanje x{vremena[0][1] / t:6.1f}")
    return vremena


def korak_dask(n: int, n_veliki: int) -> tuple[float, list[tuple[int, float]], float]:
    print(f"\n[3/3] Skaliranje: {n:,} rezervacija, generisanje + obračun...")
    rez = generisi(1_000_000)
    p_numpy, _ = brza.prihod_po_mjesecu(rez)
    p_dask, _ = skalirano.prihod_iz_numpy(rez, velicina_bloka=200_000)
    if not np.allclose(p_numpy, p_dask):
        raise RuntimeError("Dask ne daje isti rezultat kao NumPy!")
    print("  Provjera: Dask i NumPy daju isti rezultat. OK")

    t_numpy = najbolje_vrijeme(lambda: brza.prihod_po_mjesecu(generisi(n)), ponavljanja=2)
    print(f"  NumPy (jedan blok u memoriji)    {t_numpy:7.3f} s")

    jezgra = os.cpu_count() or 1
    radnici = sorted({1, 2, 4, jezgra} & set(range(1, jezgra + 1)))
    dask_vremena = []
    for r in radnici:
        t = najbolje_vrijeme(partial(skalirano.prihod_generisano, n, radnici=r), 2)
        dask_vremena.append((r, t))
        print(f"  Dask, {r} radnik(a)               {t:7.3f} s   ubrzanje x{t_numpy / t:5.2f}")

    print(f"  Veliki skup: {n_veliki:,} rezervacija samo sa Daskom...")
    t_veliki = najbolje_vrijeme(lambda: skalirano.prihod_generisano(n_veliki), ponavljanja=1)
    print(f"  Dask, {jezgra} radnika, {n_veliki:,}: {t_veliki:7.3f} s")
    return t_numpy, dask_vremena, t_veliki


def sacuvaj(
    profil: str,
    ubrzanje: list[tuple[str, float]],
    n_ubrzanje: int,
    dask_rez: tuple[float, list[tuple[int, float]], float],
    n_dask: int,
    n_veliki: int,
) -> None:
    FOLDER.mkdir(exist_ok=True)
    t_numpy, dask_vremena, t_veliki = dask_rez
    racunar = f"{platform.system()} {platform.machine()}, {os.cpu_count()} jezgara, " + (
        f"Python {platform.python_version()}"
    )
    gb = n_veliki * 4 * 8 / 1e9

    redovi = [
        "# Rezultati mjerenja",
        "",
        f"Računar: {racunar}. Datum: {time.strftime('%d.%m.%Y %H:%M')}.",
        "",
        f"## Ubrzanje ({n_ubrzanje:,} rezervacija)",
        "",
        "| Verzija | Vrijeme [s] | Ubrzanje |",
        "|---|---:|---:|",
    ]
    redovi += [f"| {n} | {t:.4f} | x{ubrzanje[0][1] / t:.1f} |" for n, t in ubrzanje]
    redovi += [
        "",
        f"## Skaliranje sa Daskom ({n_dask:,} rezervacija, generisanje + obračun)",
        "",
        "| Način | Vrijeme [s] | Ubrzanje u odnosu na NumPy |",
        "|---|---:|---:|",
        f"| NumPy, sve u memoriji | {t_numpy:.3f} | x1.00 |",
    ]
    redovi += [f"| Dask, {r} radnik(a) | {t:.3f} | x{t_numpy / t:.2f} |" for r, t in dask_vremena]
    redovi += [
        "",
        f"Veliki skup: **{n_veliki:,}** rezervacija obrađeno Daskom za **{t_veliki:.2f} s**. "
        f"NumPy bi samo za ulazne kolone trebao oko {gb:.1f} GB memorije; "
        "Dask drži u memoriji samo nekoliko blokova istovremeno.",
        "",
        "## Profil spore verzije (cProfile, sortirano po tottime)",
        "",
        "```",
        profil.strip(),
        "```",
    ]
    (FOLDER / "rezultati.md").write_text("\n".join(redovi) + "\n", encoding="utf-8")
    upisi_u_readme("\n".join(redovi[2:]).split("## Profil")[0].strip())

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
    nazivi = [n.replace(" (", "\n(") for n, _ in ubrzanje]
    faktori = [ubrzanje[0][1] / t for _, t in ubrzanje]
    stubovi = a1.bar(nazivi, faktori, color=["#9aa5b1", "#5b8def", "#1f4fb4"])
    a1.bar_label(stubovi, labels=[f"x{f:.1f}" for f in faktori])
    a1.axhline(5, color="#c0392b", linestyle="--", linewidth=1, label="cilj: x5")
    a1.set_ylabel("ubrzanje (puta)")
    a1.set_title(f"Ubrzanje obračuna, {n_ubrzanje:,} rezervacija")
    a1.legend()

    x = [r for r, _ in dask_vremena]
    a2.plot(x, [t_numpy / t for _, t in dask_vremena], "o-", color="#1f4fb4", label="Dask")
    a2.axhline(1, color="#9aa5b1", linestyle="--", linewidth=1, label="NumPy (osnova)")
    a2.set_xticks(x)
    a2.set_xlabel("broj radnika (niti)")
    a2.set_ylabel("ubrzanje u odnosu na NumPy")
    a2.set_title(f"Skaliranje sa Daskom, {n_dask:,} rezervacija")
    a2.legend()
    fig.tight_layout()
    fig.savefig(FOLDER / "ubrzanje.png", dpi=120)
    print(f"\nSačuvano: {FOLDER / 'rezultati.md'} i {FOLDER / 'ubrzanje.png'}")


def upisi_u_readme(tabele: str) -> None:
    """Zamjenjuje dio README-a između oznaka novim tabelama (ako oznake postoje)."""
    if not README.exists():
        return
    tekst = README.read_text(encoding="utf-8")
    if POCETAK not in tekst or KRAJ not in tekst:
        return
    prije, ostatak = tekst.split(POCETAK, 1)
    _, poslije = ostatak.split(KRAJ, 1)
    tabele = tabele.replace("## ", "### ")
    README.write_text(f"{prije}{POCETAK}\n{tabele}\n{KRAJ}{poslije}", encoding="utf-8")
    print(f"Ažuriran: {README}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brzo", action="store_true", help="manji skupovi podataka")
    args = parser.parse_args()
    n_profil, n_ubrzanje, n_dask, n_veliki = (
        (50_000, 200_000, 2_000_000, 10_000_000)
        if args.brzo
        else (200_000, 1_000_000, 20_000_000, 100_000_000)
    )
    profil = korak_profil(n_profil)
    ubrzanje = korak_ubrzanje(n_ubrzanje)
    dask_rez = korak_dask(n_dask, n_veliki)
    sacuvaj(profil, ubrzanje, n_ubrzanje, dask_rez, n_dask, n_veliki)


if __name__ == "__main__":
    main()
