# SDD: demo spúšťač k specification 0.4.0 · contracty API-Tickets, API-Spravy, API-Temy, API-Odovzdanie, API-Rezervacie · baseline B-01
"""Ukážka API brány (AIF-APIBrany) v prehliadači – iba na predvedenie, nie produkčné nasadenie.

Spustenie:  .venv/bin/python demo.py   →  otvor http://127.0.0.1:8000/  (webová ukážka)
                                       alebo http://127.0.0.1:8000/docs (Swagger)

Webová ukážka (demo_ui/index.html) volá iba operácie schválených contractov. Cesty / a /demo/notifikacie
pridáva len tento spúšťač, nie sú súčasťou contractov ani candidate code v src/.

Prihlásenie, notifikačná služba, UIS a Workzone sú nahradené ukážkovými verziami (ADR-005, ako v testoch).
Notifikácie o správach a rezerváciách ostávajú iba v prototype (Q-21).
do poľa "authorization" pri operácii napíš napr.  Bearer t-student-1
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))

from datetime import datetime, timedelta, timezone  # noqa: E402

import uvicorn  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402

from mobilna_brana.api import create_app
from mobilna_brana.identity import Pouzivatel, ROLA_STUDENT, ROLA_STUDIJNE_ODDELENIE, ROLA_VYUCUJUCI
from mobilna_brana.nahrady import OSOBY, PamatovyUIS, ukazkove_miesta, ukazkove_temy, ukazkovy_workzone
from mobilna_brana.tickety.uloziste import Uloziste

# vyučujúci z webovej ukážky (UIS náhrada ich pozná ako osoby s rolou vyučujúci)
VYUCUJUCI_UKAZKY = ["pn", "mk", "jh", "lb", "tv"]

POUZIVATELIA = {
    "t-student-1": Pouzivatel("stu-1", ROLA_STUDENT),
    "t-student-2": Pouzivatel("stu-2", ROLA_STUDENT),
    "t-vyucujuci-1": Pouzivatel("vyu-1", ROLA_VYUCUJUCI),
    "t-so-1": Pouzivatel("so-1", ROLA_STUDIJNE_ODDELENIE),
    "t-so-2": Pouzivatel("so-2", ROLA_STUDIJNE_ODDELENIE),
    **{f"t-{v}": Pouzivatel(v, ROLA_VYUCUJUCI) for v in VYUCUJUCI_UKAZKY},
}


class DemoOverovac:
    def over(self, token):
        return POUZIVATELIA.get(token)


ODOSLANE_NOTIFIKACIE: list[dict] = []


class DemoNotifikacie:
    def odosli(self, prijemca_id, ticket_id, stav):
        print(f"📱 NOTIFIKÁCIA pre {prijemca_id}: ticket {ticket_id} je teraz '{stav}'")
        t = uloziste.nacitaj(ticket_id)
        ODOSLANE_NOTIFIKACIE.append(
            {"prijemca": prijemca_id, "ticketId": ticket_id, "stav": stav, "predmet": t.predmet if t else ticket_id}
        )


def ukazkove_data():
    """Počiatočný stav UIS a Workzone pre predvedenie (iba ukážka)."""
    teraz = datetime.now(timezone.utc)
    uis = PamatovyUIS({**OSOBY, **{v: "vyucujuci" for v in VYUCUJUCI_UKAZKY}}, ukazkove_temy(teraz), ukazkove_miesta(teraz))
    for i, (od, komu, text, pred_h) in enumerate([
        ("stu-1", "pn", "Dobrý deň, môžeme v zadaní použiť aj Technology Usage viewpoint?", 50),
        ("pn", "stu-1", "Dobrý deň, áno. Uveďte ho v prílohe dokumentácie.", 49),
        ("stu-1", "pn", "Ďakujem. Konzultácia vo štvrtok o 14:00 platí?", 3),
        ("pn", "stu-1", "Platí, miestnosť 3.15.", 2),
        ("mk", "stu-1", "Pošlite mi prosím osnovu práce do piatku.", 20),
        ("stu-1", "jh", "Ďakujem za vysvetlenie normalizácie.", 300),
    ]):
        uis.zapis_spravu(f"demo-sprava-{i}", od, komu, text, teraz - timedelta(hours=pred_h))
    uzavrete = ukazkove_miesta(teraz)[2]
    uis.zapis_odovzdanie("demo-odovzdanie-1", "stu-1", uzavrete.id, "zadanie1.pdf", b"%PDF-1.4 ukazka" * 1000, None,
                         uzavrete.termin - timedelta(days=5))
    wz = ukazkovy_workzone()
    dnes = datetime.now(timezone.utc).date()
    for i, (m, den, od, do, kto) in enumerate([
        ("WZ-1.12", 1, 15, 17, "stu-1"), ("WZ-2.40", 1, 9, 11, "stu-2"), ("WZ-2.40", 1, 14, 15, "stu-2"),
        ("WZ-1.12", 2, 12, 14, "stu-2"), ("WZ-3.05", 1, 10, 12, "stu-2"), ("WZ-3.05", 3, 16, 18, "stu-2"),
    ]):
        wz.rezervuj(f"demo-rezervacia-{i}", kto, m, dnes + timedelta(days=den), od, do, 2)
    return uis, wz


uloziste = Uloziste()
uis, workzone = ukazkove_data()
app = create_app(uloziste, DemoOverovac(), DemoNotifikacie(), uis=uis, workzone=workzone)
UI = pathlib.Path(__file__).resolve().parent / "demo_ui" / "index.html"


@app.get("/", include_in_schema=False)
def ukazka():
    return FileResponse(UI)


@app.get("/demo/notifikacie", include_in_schema=False)
def notifikacie():
    return ODOSLANE_NOTIFIKACIE

if __name__ == "__main__":
    print("\nWebová ukážka → http://127.0.0.1:8000/")
    print("Swagger       → http://127.0.0.1:8000/docs")
    print("Tokeny: " + ", ".join(f"Bearer {t}" for t in POUZIVATELIA) + "\n")
    uvicorn.run(app, host="127.0.0.1", port=8000)
