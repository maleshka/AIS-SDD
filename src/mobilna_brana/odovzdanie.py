# SDD: generované z specification 0.4.0 · contract API-Odovzdanie 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""AS-OdovzdanieZadani – AF-IntegraciaUIS v AC-MobilnaBrana (ADR-005), R-004.

Vynucuje BR-014…BR-018. DO-ZaznamOOdovzdani a DO-Priloha ukladá UIS; obsah súboru sa nezapisuje do logu (QR-008).
"""

import base64
import binascii
from datetime import datetime
from typing import Annotated, Callable, Optional

from fastapi import APIRouter, Depends, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .identity import Pouzivatel
from .integracie import IntegraciaUIS, MiestoOdovzdaniaZaznam, OdovzdanieZaznam
from .problem import ProblemAPI, cas_json


class SluzbaOdovzdania:
    def __init__(self, uis: IntegraciaUIS, hodiny: Callable[[], datetime]):
        self._uis = uis
        self._teraz = hodiny

    @staticmethod
    def _riesitel(p: Pouzivatel) -> None:
        if not p.je_ziadatel:   # ROLE-RiesitelZadania plní ACT-Student
            raise ProblemAPI(403, "Zadanie odovzdáva iba študent")

    def otvorene(self, m: MiestoOdovzdaniaZaznam) -> bool:
        return self._teraz() < m.termin

    def miesta(self, p: Pouzivatel) -> list[tuple[MiestoOdovzdaniaZaznam, list[OdovzdanieZaznam]]]:
        """zoznamMiestOdovzdania – iba vlastné odovzdania (BR-018)."""
        self._riesitel(p)
        return [(m, self._uis.odovzdania(p.id, m.id)) for m in self._uis.miesta_odovzdania(p.id)]

    def miesto(self, p: Pouzivatel, miesto_id: str) -> tuple[MiestoOdovzdaniaZaznam, list[OdovzdanieZaznam]]:
        self._riesitel(p)
        m = next((m for m in self._uis.miesta_odovzdania(p.id) if m.id == miesto_id), None)
        if m is None:
            raise ProblemAPI(404, "Miesto odovzdania neexistuje")
        return m, self._uis.odovzdania(p.id, m.id)

    def odovzdaj(self, p: Pouzivatel, miesto_id: str, kluc: str, nazov: str, obsah_b64: str,
                 poznamka: Optional[str]) -> OdovzdanieZaznam:
        """odovzdatZadanie – BR-014, BR-015, BR-016, BR-017, Q-27, Q-28."""
        m, _ = self.miesto(p, miesto_id)
        if not self.otvorene(m):
            raise ProblemAPI(409, "Miesto odovzdania je uzavreté", pravidlo="BR-014")
        try:
            obsah = base64.b64decode(obsah_b64, validate=True)
        except (binascii.Error, ValueError):
            raise ProblemAPI(422, "Obsah súboru nie je platný base64", pravidlo="BR-015", chybajuce_udaje=["obsahBase64"])
        if not obsah:
            raise ProblemAPI(422, "Súbor je povinný", pravidlo="BR-015", chybajuce_udaje=["obsahBase64"])
        pripona = nazov.rsplit(".", 1)[-1].lower() if "." in nazov else ""
        if pripona not in m.povolene_typy:
            raise ProblemAPI(422, "Nepovolený typ súboru", pravidlo="BR-015", chybajuce_udaje=["nazovSuboru"],
                             detail="Povolené typy: " + ", ".join(t.upper() for t in m.povolene_typy))
        if len(obsah) > m.max_velkost_bajtov:
            raise ProblemAPI(422, "Súbor je väčší ako povolené maximum", pravidlo="BR-015", chybajuce_udaje=["obsahBase64"],
                             detail=f"Maximum: {m.max_velkost_bajtov} bajtov")
        return self._uis.zapis_odovzdanie(kluc, p.id, m.id, nazov, obsah, poznamka, self._teraz())


class NoveOdovzdanie(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nazovSuboru: str = Field(min_length=1, max_length=255)
    obsahBase64: str = Field(min_length=1)
    poznamka: Optional[str] = Field(default=None, max_length=1000)


def router(sluzba: SluzbaOdovzdania, prihlaseny) -> APIRouter:
    r = APIRouter(prefix="/api/v1", tags=["Odovzdanie"])
    Prihlaseny = Annotated[Pouzivatel, Depends(prihlaseny)]

    def odovzdanie_json(o: OdovzdanieZaznam, aktualna: bool) -> dict:
        return {"id": o.id, "cisloPotvrdenia": o.cislo_potvrdenia, "verzia": o.verzia, "aktualna": aktualna,
                "nazovSuboru": o.nazov_suboru, "velkostBajtov": o.velkost_bajtov, "poznamka": o.poznamka,
                "casOdovzdania": cas_json(o.cas_odovzdania)}

    def miesto_json(m: MiestoOdovzdaniaZaznam, verzie: list[OdovzdanieZaznam]) -> dict:
        return {"id": m.id, "nazov": m.nazov, "predmet": m.predmet, "termin": cas_json(m.termin),
                "povoleneTypy": list(m.povolene_typy), "maxVelkostBajtov": m.max_velkost_bajtov,
                "otvorene": sluzba.otvorene(m),
                "aktualneOdovzdanie": odovzdanie_json(verzie[0], True) if verzie else None}

    @r.get("/miesta-odovzdania", operation_id="zoznamMiestOdovzdania")
    def zoznam_miest(p: Prihlaseny):
        return {"polozky": [miesto_json(m, v) for m, v in sluzba.miesta(p)]}

    @r.get("/miesta-odovzdania/{miestoId}", operation_id="detailMiestaOdovzdania")
    def detail_miesta(miestoId: str, p: Prihlaseny):
        m, verzie = sluzba.miesto(p, miestoId)
        return {**miesto_json(m, verzie), "verzie": [odovzdanie_json(o, i == 0) for i, o in enumerate(verzie)]}

    @r.post("/miesta-odovzdania/{miestoId}/odovzdania", operation_id="odovzdatZadanie", status_code=201)
    def odovzdat(miestoId: str, telo: NoveOdovzdanie, p: Prihlaseny,
                 idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=128)]):
        o = sluzba.odovzdaj(p, miestoId, idempotency_key, telo.nazovSuboru, telo.obsahBase64, telo.poznamka)
        _, verzie = sluzba.miesto(p, miestoId)
        return JSONResponse(odovzdanie_json(o, bool(verzie) and verzie[0].id == o.id), status_code=201)

    return r
