# SDD: generované z specification 0.2.1 · contract API-Tickets 0.1.0 (approved) · baseline B-01 · prompt implement-change v1.0 · 2026-11-21
# SDD: rozšírené pre specification 0.4.0 · contracty API-Spravy, API-Temy, API-Odovzdanie, API-Rezervacie 0.1.0 (approved) · 2026-12-07
"""AIF-APIBrany – HTTP rozhranie mobilnej brány (spec/contracts/approved/*.openapi.yaml).

API-Tickets 0.1.0 sa nemení. Služby 0.4.0 sa pripoja, ak brána dostane adaptéry UIS a Workzone (ADR-005).
Všetky cesty, operationId, status kódy a tvary odpovedí zodpovedajú approved verziám.
"""

from datetime import datetime, timezone
from typing import Annotated, Callable, Literal, Optional

from fastapi import Depends, FastAPI, Header, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import odovzdanie, rezervacie, spravy, temy
from .identity import OverovacIdentity, Pouzivatel
from .integracie import IntegraciaUIS, IntegraciaWorkzone, KonfliktKluca, NedostupnySystem
from .notifikacie import OdosielatelNotifikacii
from .problem import ProblemAPI
from .tickety.sluzba import ProblemTicketu, SluzbaTicketov
from .tickety.uloziste import TicketZaznam, Uloziste

PROBLEM = "application/problem+json"
StavTicketu = Literal["podany", "v_posudzovani", "schvaleny", "zamietnuty"]


# --- schémy podľa components.schemas ----------------------------------------------------------
class Adresat(BaseModel):
    model_config = ConfigDict(extra="forbid")
    typ: Literal["vyucujuci", "studijne_oddelenie"]
    vyucujuciId: Optional[str] = None

    @model_validator(mode="after")
    def _kontrola(self) -> "Adresat":
        if self.typ == "vyucujuci" and not self.vyucujuciId:
            raise ValueError("vyucujuciId je povinné pre adresáta typu vyucujuci")
        if self.typ == "studijne_oddelenie" and self.vyucujuciId is not None:
            raise ValueError("vyucujuciId sa pri adresátovi studijne_oddelenie neuvádza")
        return self


class NovyTicket(BaseModel):
    model_config = ConfigDict(extra="forbid")
    predmet: str = Field(min_length=1, max_length=200)
    popis: str = Field(min_length=1, max_length=5000)
    adresat: Adresat


class Rozhodnutie(BaseModel):
    model_config = ConfigDict(extra="forbid")
    vysledok: Literal["schvaleny", "zamietnuty"]
    odovodnenie: Optional[str] = Field(default=None, min_length=1, max_length=2000)


def _ticket_json(t: TicketZaznam) -> dict:
    adresat = {"typ": t.adresat_typ}
    if t.vyucujuci_id is not None:
        adresat["vyucujuciId"] = t.vyucujuci_id
    return {
        "id": t.id, "predmet": t.predmet, "popis": t.popis, "adresat": adresat, "stav": t.stav,
        "ziadatelId": t.ziadatel_id, "posudzovatelId": t.posudzovatel_id, "odovodnenie": t.odovodnenie,
        "casPodania": t.cas_podania, "casZmenyStavu": t.cas_zmeny_stavu,
    }


def _problem(status: int, titulok: str, pravidlo: Optional[str] = None, detail: Optional[str] = None,
             chybajuce: Optional[list[str]] = None) -> JSONResponse:
    telo: dict = {"type": "about:blank", "title": titulok, "status": status}
    if detail:
        telo["detail"] = detail
    if pravidlo:
        telo["pravidlo"] = pravidlo
    if chybajuce:
        telo["chybajuceUdaje"] = chybajuce
    return JSONResponse(telo, status_code=status, media_type=PROBLEM)


class _Neprihlaseny(Exception):
    pass


# Pravidlo pri 422 z validácie tela podľa služby (BR-005/006 tickety, BR-008 správy, BR-015 odovzdanie, BR-019/021 rezervácie)
def _pravidlo_validacie(cesta: str, chybajuce: list[str]) -> Optional[str]:
    if cesta.startswith("/api/v1/tickets"):
        return "BR-006" if any("odovodnenie" in c for c in chybajuce) else "BR-005"
    if cesta.startswith("/api/v1/konverzacie"):
        return "BR-008"
    if cesta.startswith("/api/v1/miesta-odovzdania"):
        return "BR-015"
    if cesta.startswith("/api/v1/rezervacie"):
        return "BR-021" if any("pocetOsob" in c for c in chybajuce) else "BR-020" if any("datum" in c for c in chybajuce) else "BR-019"
    return None


def _teraz() -> datetime:
    return datetime.now(timezone.utc)


def create_app(uloziste: Uloziste, overovac: OverovacIdentity, odosielatel: OdosielatelNotifikacii,
               uis: Optional[IntegraciaUIS] = None, workzone: Optional[IntegraciaWorkzone] = None,
               hodiny: Callable[[], datetime] = _teraz) -> FastAPI:
    app = FastAPI(title="Mobilná brána – API brány (AIF-APIBrany)", version="0.1.0")
    sluzba = SluzbaTicketov(uloziste, odosielatel)

    # --- korelačný identifikátor ---------------------------------------------------------------
    @app.middleware("http")
    async def _korelacia(request: Request, call_next):
        odpoved = await call_next(request)
        cid = request.headers.get("X-Correlation-ID")
        if cid:
            odpoved.headers["X-Correlation-ID"] = cid
        return odpoved

    # --- chyby → problem+json --------------------------------------------------------------------
    @app.exception_handler(ProblemTicketu)
    async def _problem_ticketu(_: Request, e: ProblemTicketu):
        return _problem(e.status, e.titulok, e.pravidlo, e.detail, e.chybajuce_udaje)

    @app.exception_handler(ProblemAPI)
    async def _problem_api(_: Request, e: ProblemAPI):
        return _problem(e.status, e.titulok, e.pravidlo, e.detail, e.chybajuce_udaje)

    @app.exception_handler(NedostupnySystem)
    async def _nedostupny(_: Request, e: NedostupnySystem):
        # Q-26, QR-009: nič sa nezmenilo, brána automaticky neopakuje
        return _problem(503, f"{e.system} nie je dostupný", detail="Operácia sa nevykonala; skúste ju zopakovať neskôr.")

    @app.exception_handler(KonfliktKluca)
    async def _konflikt_kluca(_: Request, __: KonfliktKluca):
        return _problem(409, "Idempotency-Key bol použitý s iným obsahom", detail="Q-27")

    @app.exception_handler(_Neprihlaseny)
    async def _neprihlaseny(_: Request, __: _Neprihlaseny):
        return _problem(401, "Chýba alebo je neplatné prihlásenie")

    @app.exception_handler(RequestValidationError)
    async def _validacia(request: Request, e: RequestValidationError):
        chybajuce = sorted({".".join(str(x) for x in err["loc"][1:]) or str(err["loc"][0]) for err in e.errors()})
        pravidlo = _pravidlo_validacie(request.url.path, chybajuce)
        return _problem(422, "Chýbajúce alebo neplatné údaje", pravidlo=pravidlo, chybajuce=chybajuce)

    # --- autentifikácia (QR-001) ---------------------------------------------------------------
    def pouzivatel(authorization: Annotated[Optional[str], Header()] = None) -> Pouzivatel:
        if not authorization or not authorization.lower().startswith("bearer "):
            raise _Neprihlaseny()
        p = overovac.over(authorization[7:].strip())
        if p is None:
            raise _Neprihlaseny()
        return p

    Prihlaseny = Annotated[Pouzivatel, Depends(pouzivatel)]

    # --- operácie ------------------------------------------------------------------------------
    @app.post("/api/v1/tickets", operation_id="podatTicket", status_code=201)
    def podat_ticket(
        telo: NovyTicket, p: Prihlaseny,
        idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=128)],
    ):
        t, _ = sluzba.podaj(p, idempotency_key, telo.predmet, telo.popis, telo.adresat.typ, telo.adresat.vyucujuciId)
        return JSONResponse(_ticket_json(t), status_code=201, headers={"Location": f"/api/v1/tickets/{t.id}"})

    @app.get("/api/v1/tickets", operation_id="zoznamTicketov")
    def zoznam_ticketov(p: Prihlaseny, stav: Annotated[Optional[StavTicketu], Query()] = None):
        return {"polozky": [_ticket_json(t) for t in sluzba.zoznam(p, stav)]}

    @app.get("/api/v1/tickets/{ticketId}", operation_id="detailTicketu")
    def detail_ticketu(ticketId: str, p: Prihlaseny):
        return _ticket_json(sluzba.detail(p, ticketId))

    @app.post("/api/v1/tickets/{ticketId}/prevzatie", operation_id="prevziatTicket")
    def prevziat_ticket(ticketId: str, p: Prihlaseny):
        return _ticket_json(sluzba.prevezmi(p, ticketId))

    @app.post("/api/v1/tickets/{ticketId}/rozhodnutie", operation_id="rozhodnutTicket")
    def rozhodnut_ticket(ticketId: str, telo: Rozhodnutie, p: Prihlaseny):
        return _ticket_json(sluzba.rozhodni(p, ticketId, telo.vysledok, telo.odovodnenie))

    # --- specification 0.4.0: AS-ManazmentSprav, AS-Temy, AS-OdovzdanieZadani, AS-RezervaciaMiestnosti (ADR-005) ---
    if uis is not None:
        app.include_router(spravy.router(spravy.SluzbaSprav(uis, hodiny), pouzivatel))
        app.include_router(temy.router(temy.SluzbaTem(uis, hodiny), pouzivatel))
        app.include_router(odovzdanie.router(odovzdanie.SluzbaOdovzdania(uis, hodiny), pouzivatel))
    if workzone is not None:
        app.include_router(rezervacie.router(rezervacie.SluzbaRezervacii(workzone, hodiny), pouzivatel))

    return app
