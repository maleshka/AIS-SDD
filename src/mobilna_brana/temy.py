# SDD: generované z specification 0.4.0 · contract API-Temy 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""AS-Temy – AF-IntegraciaUIS v AC-MobilnaBrana (ADR-005), R-003.

Vynucuje BR-011…BR-013; DO-Tema a prihlásenia vlastní UIS, kapacitu pri zápise overuje UIS atomicky (Q-27).
"""

from datetime import datetime
from typing import Annotated, Callable, Optional

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict

from .identity import Pouzivatel
from .integracie import IntegraciaUIS, KonfliktZapisu, TemaZaznam
from .problem import ProblemAPI, cas_json


class SluzbaTem:
    def __init__(self, uis: IntegraciaUIS, hodiny: Callable[[], datetime]):
        self._uis = uis
        self._teraz = hodiny

    @staticmethod
    def _riesitel(p: Pouzivatel) -> None:
        if not p.je_ziadatel:   # ROLE-RiesitelZadania plní ACT-Student
            raise ProblemAPI(403, "Na tému sa prihlasuje iba študent")

    def otvorena(self, t: TemaZaznam) -> bool:
        return self._teraz() < t.termin_prihlasovania

    def zoznam(self, p: Pouzivatel) -> list[TemaZaznam]:
        self._riesitel(p)
        return self._uis.temy()

    def moja(self, p: Pouzivatel) -> Optional[TemaZaznam]:
        self._riesitel(p)
        tid = self._uis.tema_studenta(p.id)
        return next((t for t in self._uis.temy() if t.id == tid), None) if tid else None

    def zvol(self, p: Pouzivatel, tema_id: str) -> Optional[TemaZaznam]:
        """zvolitTemu – prihlásenie alebo zmena (BR-011, BR-012, BR-013)."""
        self._riesitel(p)
        temy = {t.id: t for t in self._uis.temy()}
        if tema_id not in temy:
            raise ProblemAPI(404, "Téma neexistuje")
        povodna = self._uis.tema_studenta(p.id)
        if povodna == tema_id:
            return temy[tema_id]
        if not self.otvorena(temy[tema_id]) or (povodna and not self.otvorena(temy[povodna])):
            raise ProblemAPI(409, "Prihlasovanie na tému je uzavreté", pravidlo="BR-013")
        try:
            self._uis.prihlas_na_temu(p.id, tema_id)
        except KonfliktZapisu:
            raise ProblemAPI(409, "Téma je obsadená", pravidlo="BR-012")
        return self.moja(p)

    def odhlas(self, p: Pouzivatel) -> None:
        """odhlasitTemu – iba do termínu (BR-013)."""
        moja = self.moja(p)
        if moja is None:
            raise ProblemAPI(404, "Študent nie je prihlásený na žiadnu tému")
        if not self.otvorena(moja):
            raise ProblemAPI(409, "Prihlasovanie na tému je uzavreté", pravidlo="BR-013")
        self._uis.odhlas_z_temy(p.id)


class VolbaTemy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    temaId: str


def router(sluzba: SluzbaTem, prihlaseny) -> APIRouter:
    r = APIRouter(prefix="/api/v1", tags=["Témy"])
    Prihlaseny = Annotated[Pouzivatel, Depends(prihlaseny)]

    def tema_json(t: TemaZaznam) -> dict:
        return {"id": t.id, "nazov": t.nazov, "popis": t.popis, "veduci": t.veduci, "kapacita": t.kapacita,
                "obsadenost": t.obsadenost, "terminPrihlasovania": cas_json(t.termin_prihlasovania),
                "otvorena": sluzba.otvorena(t)}

    @r.get("/temy", operation_id="zoznamTem")
    def zoznam_tem(p: Prihlaseny):
        return {"polozky": [tema_json(t) for t in sluzba.zoznam(p)]}

    @r.get("/temy/moja", operation_id="mojaTema")
    def moja_tema(p: Prihlaseny):
        t = sluzba.moja(p)
        return {"tema": tema_json(t) if t else None}

    @r.put("/temy/moja", operation_id="zvolitTemu")
    def zvolit_temu(telo: VolbaTemy, p: Prihlaseny):
        t = sluzba.zvol(p, telo.temaId)
        return {"tema": tema_json(t) if t else None}

    @r.delete("/temy/moja", operation_id="odhlasitTemu", status_code=204)
    def odhlasit_temu(p: Prihlaseny):
        sluzba.odhlas(p)
        return Response(status_code=204)

    return r
