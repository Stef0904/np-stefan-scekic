"""Testovi kalkulatora pravila 90/180 (period počinje prvim ulaskom)."""

from datetime import date

import pytest

from asistent.boravak import Boravak, izracunaj


def test_jedan_boravak_od_10_dana() -> None:
    s = izracunaj([Boravak(date(2026, 1, 1), date(2026, 1, 10))], date(2026, 2, 1))
    assert (s.iskorisceno_dana, s.preostalo_dana, s.prekoracenje_dana) == (10, 80, 0)
    assert s.pocetak_perioda == date(2026, 1, 1)
    assert s.kraj_perioda == date(2026, 6, 29)  # 180 dana uključujući prvi dan


def test_vise_boravaka_u_istom_periodu_se_sabira() -> None:
    boravci = [
        Boravak(date(2026, 1, 1), date(2026, 1, 30)),  # 30 dana
        Boravak(date(2026, 3, 1), date(2026, 4, 9)),  # 40 dana
    ]
    s = izracunaj(boravci, date(2026, 4, 20))
    assert (s.iskorisceno_dana, s.preostalo_dana) == (70, 20)


def test_jos_u_zemlji_racuna_do_datuma_provjere() -> None:
    s = izracunaj([Boravak(date(2026, 1, 1))], date(2026, 4, 10))
    assert s.iskorisceno_dana == 100
    assert (s.preostalo_dana, s.prekoracenje_dana) == (0, 10)


def test_novi_period_pocinje_ulaskom_poslije_isteka_starog() -> None:
    boravci = [
        Boravak(date(2026, 1, 1), date(2026, 3, 31)),  # 90 dana, iskorišćeno sve
        Boravak(date(2026, 7, 1), date(2026, 7, 5)),  # poslije 29.6. novi period
    ]
    s = izracunaj(boravci, date(2026, 7, 10))
    assert s.pocetak_perioda == date(2026, 7, 1)
    assert (s.iskorisceno_dana, s.preostalo_dana) == (5, 85)


def test_preklapanja_se_ne_broje_dvaput() -> None:
    boravci = [
        Boravak(date(2026, 1, 1), date(2026, 1, 10)),
        Boravak(date(2026, 1, 5), date(2026, 1, 12)),
    ]
    assert izracunaj(boravci, date(2026, 2, 1)).iskorisceno_dana == 12


@pytest.mark.parametrize(
    "boravci",
    [
        [],
        [Boravak(date(2026, 1, 10), date(2026, 1, 1))],
        [Boravak(date(2026, 5, 1), date(2026, 5, 2))],
    ],
)
def test_neispravan_unos_baca_gresku(boravci: list[Boravak]) -> None:
    with pytest.raises(ValueError):
        izracunaj(boravci, date(2026, 2, 1))
