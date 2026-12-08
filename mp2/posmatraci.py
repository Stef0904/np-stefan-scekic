"""OBSERVER: eksperiment objavljuje događaje, a posmatrači odlučuju šta će s njima.

Eksperiment ne zna ko ga prati (ispis, dnevnik, alarm...), kao Keras callbacks.
"""

from __future__ import annotations

from typing import Any, Protocol


class Posmatrac(Protocol):
    def obavijesti(self, dogadjaj: str, podaci: dict[str, Any]) -> None: ...


class IspisPosmatrac:
    """Ispisuje svaki događaj na ekran."""

    def obavijesti(self, dogadjaj: str, podaci: dict[str, Any]) -> None:
        detalji = ", ".join(f"{k}={_formatiraj(v)}" for k, v in podaci.items())
        print(f"[{dogadjaj}] {detalji}")


class DnevnikPosmatrac:
    """Pamti sve događaje u listi (korisno za testove i kasniju analizu)."""

    def __init__(self) -> None:
        self.zapisi: list[tuple[str, dict[str, Any]]] = []

    def obavijesti(self, dogadjaj: str, podaci: dict[str, Any]) -> None:
        self.zapisi.append((dogadjaj, dict(podaci)))

    def dogadjaji(self) -> list[str]:
        return [d for d, _ in self.zapisi]


class AlarmPosmatrac:
    """Upozorava kada je neka metrika ispod zadatog praga."""

    def __init__(self, prag: float = 0.9) -> None:
        self.prag = prag
        self.upozorenja: list[str] = []

    def obavijesti(self, dogadjaj: str, podaci: dict[str, Any]) -> None:
        if dogadjaj == "metrika" and podaci["vrijednost"] < self.prag:
            poruka = f"UPOZORENJE: {podaci['naziv']} = {podaci['vrijednost']:.3f} < {self.prag}"
            self.upozorenja.append(poruka)
            print(poruka)


def _formatiraj(vrijednost: Any) -> str:
    return f"{vrijednost:.4f}" if isinstance(vrijednost, float) else str(vrijednost)
