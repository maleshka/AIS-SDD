# SDD: generované z specification 0.4.0 · contract API-Rezervacie 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""AS-RezervaciaMiestnosti – AC-MobilnaBrana so zápisom do Workzone (ADR-005, MF-05), R-005.

Vynucuje BR-019…BR-023; DO-RezervaciaMiestnosti vlastní Workzone, obsadenosť pri zápise overuje atomicky (Q-27).
"""

from datetime import date, datetime, timedelta
from typing import Annotated, Callable
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Header, Query, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .identity import Pouzivatel
from .integracie import IntegraciaWorkzone, KonfliktZapisu, MiestnostZaznam, RezervaciaZaznam
from .problem import ProblemAPI

ZACIATOK, KONIEC, MAX_HODIN, DNI_DOPREDU = 8, 20, 3, 4      # BR-019, BR-020
ZONA = ZoneInfo("Europe/Bratislava")


class SluzbaRezervacii:
    def __init__(self, workzone: IntegraciaWorkzone, hodiny: Callable[[], datetime]):
        self._wz = workzone
        self._teraz = hodiny

    @staticmethod
    def _ziadatel(p: Pouzivatel) -> None:
        if not p.je_ziadatel:
            raise ProblemAPI(403, "Miestnosť rezervuje iba študent")

    def _miestnost(self, miestnost_id: str) -> MiestnostZaznam:
        m = next((m for m in self._wz.miestnosti() if m.id == miestnost_id), None)
        if m is None:
            raise ProblemAPI(404, "Miestnosť neexistuje")
        return m

    def miestnosti(self, p: Pouzivatel) -> list[MiestnostZaznam]:
        self._ziadatel(p)
        return self._wz.miestnosti()

    def obsadenost(self, p: Pouzivatel, miestnost_id: str, datum: date) -> list[int]:
        self._ziadatel(p)
        self._miestnost(miestnost_id)
        return self._wz.obsadene_hodiny(miestnost_id, datum)

    def moje(self, p: Pouzivatel) -> list[RezervaciaZaznam]:
        self._ziadatel(p)
        return self._wz.rezervacie_studenta(p.id)

    def rezervuj(self, p: Pouzivatel, kluc: str, miestnost_id: str, datum: date, od: int, do: int,
                 pocet_osob: int) -> RezervaciaZaznam:
        """rezervovatMiestnost – BR-019, BR-020, BR-021, BR-022, Q-27."""
        self._ziadatel(p)
        if not (ZACIATOK <= od < do <= KONIEC and do - od <= MAX_HODIN):
            raise ProblemAPI(422, "Rezervácia trvá 1 až 3 celé hodiny v čase 8:00 – 20:00", pravidlo="BR-019",
                             chybajuce_udaje=["od", "do"])
        dnes = self._teraz().astimezone(ZONA).date()
        if not (dnes <= datum <= dnes + timedelta(days=DNI_DOPREDU)):
            raise ProblemAPI(422, "Rezervovať možno dnes a najbližšie 4 dni", pravidlo="BR-020", chybajuce_udaje=["datum"])
        m = self._miestnost(miestnost_id)
        if pocet_osob > m.kapacita:
            raise ProblemAPI(422, f"Miestnosť má kapacitu {m.kapacita} osôb", pravidlo="BR-021", chybajuce_udaje=["pocetOsob"])
        try:
            return self._wz.rezervuj(kluc, p.id, miestnost_id, datum, od, do, pocet_osob)
        except KonfliktZapisu:
            raise ProblemAPI(409, "Zvolený čas je už obsadený", pravidlo="BR-022")

    def zrus(self, p: Pouzivatel, rezervacia_id: str) -> None:
        """zrusitRezervaciu – iba vlastná (BR-023); cudzia sa správa ako neexistujúca."""
        self._ziadatel(p)
        r = self._wz.rezervacia(rezervacia_id)
        if r is None or r.student_id != p.id:
            raise ProblemAPI(404, "Rezervácia neexistuje", pravidlo="BR-023")
        self._wz.zrus(rezervacia_id)


class NovaRezervacia(BaseModel):
    model_config = ConfigDict(extra="forbid")
    miestnostId: str = Field(min_length=1)
    datum: date
    od: int = Field(ge=ZACIATOK, le=KONIEC)
    do: int = Field(ge=ZACIATOK, le=KONIEC)
    pocetOsob: int = Field(ge=1)


def _rezervacia_json(r: RezervaciaZaznam) -> dict:
    return {"id": r.id, "miestnostId": r.miestnost_id, "datum": r.datum.isoformat(), "od": r.od, "do": r.do,
            "pocetOsob": r.pocet_osob, "stav": "potvrdena"}


def router(sluzba: SluzbaRezervacii, prihlaseny) -> APIRouter:
    r = APIRouter(prefix="/api/v1", tags=["Rezervácie"])
    Prihlaseny = Annotated[Pouzivatel, Depends(prihlaseny)]

    @r.get("/miestnosti", operation_id="zoznamMiestnosti")
    def zoznam_miestnosti(p: Prihlaseny):
        return {"polozky": [{"id": m.id, "nazov": m.nazov, "kapacita": m.kapacita} for m in sluzba.miestnosti(p)]}

    @r.get("/miestnosti/{miestnostId}/obsadenost", operation_id="obsadenostMiestnosti")
    def obsadenost(miestnostId: str, p: Prihlaseny, datum: Annotated[date, Query()]):
        return {"miestnostId": miestnostId, "datum": datum.isoformat(),
                "obsadeneHodiny": sluzba.obsadenost(p, miestnostId, datum)}

    @r.get("/rezervacie", operation_id="mojeRezervacie")
    def moje_rezervacie(p: Prihlaseny):
        return {"polozky": [_rezervacia_json(x) for x in sluzba.moje(p)]}

    @r.post("/rezervacie", operation_id="rezervovatMiestnost", status_code=201)
    def rezervovat(telo: NovaRezervacia, p: Prihlaseny,
                   idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=128)]):
        x = sluzba.rezervuj(p, idempotency_key, telo.miestnostId, telo.datum, telo.od, telo.do, telo.pocetOsob)
        return JSONResponse(_rezervacia_json(x), status_code=201)

    @r.delete("/rezervacie/{rezervaciaId}", operation_id="zrusitRezervaciu", status_code=204)
    def zrusit(rezervaciaId: str, p: Prihlaseny):
        sluzba.zrus(p, rezervaciaId)
        return Response(status_code=204)

    return r
