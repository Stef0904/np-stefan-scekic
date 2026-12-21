"""API ključ za administratorske rute (isti princip kao u Mini projektu 3).

Ključ se čita iz varijable okruženja NP_API_KLJUC, nikad iz koda.
"""

from __future__ import annotations

import os
import secrets

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

NAZIV_VARIJABLE = "NP_API_KLJUC"

_zaglavlje = APIKeyHeader(name="X-API-Key", auto_error=False)


def provjeri_kljuc(kljuc: str | None = Security(_zaglavlje)) -> None:
    ocekivani = os.environ.get(NAZIV_VARIJABLE)
    if not ocekivani:
        # Server nije podešen: bolje odbiti sve nego pustiti sve.
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "API ključ nije podešen")
    # compare_digest poredi u konstantnom vremenu (otporno na timing napad)
    if kljuc is None or not secrets.compare_digest(kljuc, ocekivani):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Neispravan ili nedostaje API ključ")
