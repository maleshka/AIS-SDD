# SDD: generované z specification 0.4.0 · contract API-Spravy 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""AS-ManazmentSprav – AF-AgregaciaSpravATerminov v AC-MobilnaBrana (ADR-005), R-001.

Vynucuje BR-008…BR-010; DO-Sprava ukladá UIS (QR-008). Text správy sa nezapisuje do logu.
"""

from datetime import datetime
from typing import Annotated, Callable

from fastapi import APIRouter, Depends, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .identity import Pouzivatel, ROLA_STUDENT, ROLA_VYUCUJUCI
from .integracie import IntegraciaUIS, SpravaZaznam
from .problem import ProblemAPI, cas_json

# BR-009: kto komu smie písať (Účastník komunikácie, Q-25)
PARTNER = {ROLA_STUDENT: ROLA_VYUCUJUCI, ROLA_VYUCUJUCI: ROLA_STUDENT}


class SluzbaSprav:
    def __init__(self, uis: IntegraciaUIS, hodiny: Callable[[], datetime]):
        self._uis = uis
        self._teraz = hodiny

    @staticmethod
    def _ucastnik(p: Pouzivatel) -> None:
        if p.rola not in PARTNER:
            raise ProblemAPI(403, "Správy píše iba študent alebo vyučujúci", pravidlo="BR-009")

    def _over_partnera(self, p: Pouzivatel, ucastnik_id: str) -> None:
        self._ucastnik(p)
        rola = self._uis.rola_osoby(ucastnik_id)
        if rola is None:
            raise ProblemAPI(404, "Účastník neexistuje")
        if rola != PARTNER[p.rola]:
            raise ProblemAPI(403, "Konverzácia je možná iba medzi študentom a vyučujúcim", pravidlo="BR-009")

    def konverzacie(self, p: Pouzivatel) -> dict[str, list[SpravaZaznam]]:
        """zoznamKonverzacii – iba vlastné konverzácie (BR-010)."""
        self._ucastnik(p)
        return self._uis.konverzacie(p.id)

    def spravy(self, p: Pouzivatel, ucastnik_id: str) -> list[SpravaZaznam]:
        """spravyKonverzacie – konverzácia prihláseného s ucastnikId (BR-009, BR-010)."""
        self._over_partnera(p, ucastnik_id)
        return sorted(self._uis.spravy(p.id, ucastnik_id), key=lambda s: s.cas_odoslania)

    def posli(self, p: Pouzivatel, ucastnik_id: str, kluc: str, text: str) -> SpravaZaznam:
        """poslatSpravu – BR-008, BR-009, Q-27."""
        if not text.strip():
            raise ProblemAPI(422, "Správa musí mať text", pravidlo="BR-008", chybajuce_udaje=["text"])
        self._over_partnera(p, ucastnik_id)
        return self._uis.zapis_spravu(kluc, p.id, ucastnik_id, text, self._teraz())


class NovaSprava(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=5000)


def _sprava_json(s: SpravaZaznam) -> dict:
    return {"id": s.id, "odosielatelId": s.odosielatel_id, "prijemcaId": s.prijemca_id, "text": s.text,
            "casOdoslania": cas_json(s.cas_odoslania)}


def router(sluzba: SluzbaSprav, prihlaseny) -> APIRouter:
    r = APIRouter(prefix="/api/v1", tags=["Správy"])
    Prihlaseny = Annotated[Pouzivatel, Depends(prihlaseny)]

    @r.get("/konverzacie", operation_id="zoznamKonverzacii")
    def zoznam_konverzacii(p: Prihlaseny):
        polozky = [{"ucastnikId": druhy, "pocetSprav": len(ss), "poslednaSprava": _sprava_json(max(ss, key=lambda s: s.cas_odoslania))}
                   for druhy, ss in sluzba.konverzacie(p).items()]
        polozky.sort(key=lambda k: k["poslednaSprava"]["casOdoslania"], reverse=True)
        return {"polozky": polozky}

    @r.get("/konverzacie/{ucastnikId}/spravy", operation_id="spravyKonverzacie")
    def spravy_konverzacie(ucastnikId: str, p: Prihlaseny):
        return {"polozky": [_sprava_json(s) for s in sluzba.spravy(p, ucastnikId)]}

    @r.post("/konverzacie/{ucastnikId}/spravy", operation_id="poslatSpravu", status_code=201)
    def poslat_spravu(ucastnikId: str, telo: NovaSprava, p: Prihlaseny,
                      idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=128)]):
        return JSONResponse(_sprava_json(sluzba.posli(p, ucastnikId, idempotency_key, telo.text)), status_code=201)

    return r
