# SDD: generované z specification 0.4.0 · ADR-005 (Accepted) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""Testovacie náhrady UIS a Workzone (ADR-005, Q-22) – NIE produkčný kód.

Správajú sa podľa dohody adaptéra v mobilna_brana.integracie: idempotentný zápis podľa Idempotency-Key,
atomická kontrola kapacity a obsadenosti, prepínač `nedostupny` pre QR-009. Používajú ich testy a demo.py.
"""

import hashlib
import json
import threading
import uuid
from dataclasses import replace
from datetime import datetime, timedelta

from .integracie import (
    KonfliktKluca, KonfliktZapisu, MiestnostZaznam, MiestoOdovzdaniaZaznam, NedostupnySystem, OdovzdanieZaznam,
    RezervaciaZaznam, SpravaZaznam, TemaZaznam,
)


def _otlacok(*casti) -> str:
    return hashlib.sha256(json.dumps(casti, ensure_ascii=False, default=str).encode()).hexdigest()


class _Idempotencia:
    def __init__(self):
        self._kluce: dict[tuple[str, str], tuple[str, object]] = {}

    def over(self, kto: str, kluc: str, otlacok: str):
        """Vráti pôvodný výsledok pre rovnaký kľúč a obsah; pri inom obsahu KonfliktKluca."""
        zaznam = self._kluce.get((kto, kluc))
        if zaznam is None:
            return None
        if zaznam[0] != otlacok:
            raise KonfliktKluca()
        return zaznam[1]

    def uloz(self, kto: str, kluc: str, otlacok: str, vysledok):
        self._kluce[(kto, kluc)] = (otlacok, vysledok)


class PamatovyUIS:
    """Náhrada UIS: osoby, DO-Sprava, DO-Tema, DO-ZaznamOOdovzdani a DO-Priloha."""

    def __init__(self, osoby: dict[str, str], temy: list[TemaZaznam], miesta: list[MiestoOdovzdaniaZaznam]):
        self.nedostupny = False
        self._lock = threading.Lock()
        self._osoby = dict(osoby)
        self._spravy: list[SpravaZaznam] = []
        self._temy = {t.id: t for t in temy}
        self._prihlasenia: dict[str, str] = {}          # student → téma
        self._miesta = {m.id: m for m in miesta}
        self._odovzdania: list[OdovzdanieZaznam] = []
        self._prilohy: dict[str, bytes] = {}            # Dokumentový server UIS
        self._idem = _Idempotencia()

    def _dostupny(self):
        if self.nedostupny:
            raise NedostupnySystem("UIS")

    # --- osoby ---
    def rola_osoby(self, osoba_id):
        self._dostupny()
        return self._osoby.get(osoba_id)

    # --- správy ---
    def konverzacie(self, ucastnik_id):
        self._dostupny()
        out: dict[str, list[SpravaZaznam]] = {}
        for s in self._spravy:
            if ucastnik_id in (s.odosielatel_id, s.prijemca_id):
                druhy = s.prijemca_id if s.odosielatel_id == ucastnik_id else s.odosielatel_id
                out.setdefault(druhy, []).append(s)
        return out

    def spravy(self, a_id, b_id):
        self._dostupny()
        return [s for s in self._spravy if {s.odosielatel_id, s.prijemca_id} == {a_id, b_id}]

    def zapis_spravu(self, kluc, odosielatel_id, prijemca_id, text, kedy):
        self._dostupny()
        otl = _otlacok(prijemca_id, text)
        with self._lock:
            povodna = self._idem.over(odosielatel_id, kluc, otl)
            if povodna is not None:
                return povodna
            s = SpravaZaznam(str(uuid.uuid4()), odosielatel_id, prijemca_id, text, kedy)
            self._spravy.append(s)
            self._idem.uloz(odosielatel_id, kluc, otl, s)
            return s

    # --- témy ---
    def temy(self):
        self._dostupny()
        obs: dict[str, int] = {}
        for t in self._prihlasenia.values():
            obs[t] = obs.get(t, 0) + 1
        return [replace(t, obsadenost=t.obsadenost + obs.get(t.id, 0)) for t in self._temy.values()]

    def tema_studenta(self, student_id):
        self._dostupny()
        return self._prihlasenia.get(student_id)

    def prihlas_na_temu(self, student_id, tema_id):
        self._dostupny()
        with self._lock:                                  # atomická kontrola kapacity (BR-012) a zmena (BR-011)
            t = self._temy[tema_id]
            obs = t.obsadenost + sum(1 for x in self._prihlasenia.values() if x == tema_id)
            if self._prihlasenia.get(student_id) == tema_id:
                return
            if obs >= t.kapacita:
                raise KonfliktZapisu()
            self._prihlasenia[student_id] = tema_id

    def odhlas_z_temy(self, student_id):
        self._dostupny()
        with self._lock:
            self._prihlasenia.pop(student_id, None)

    # --- odovzdania ---
    def miesta_odovzdania(self, student_id):
        self._dostupny()
        return list(self._miesta.values())

    def odovzdania(self, student_id, miesto_id):
        self._dostupny()
        moje = [o for o in self._odovzdania if o.student_id == student_id and o.miesto_id == miesto_id]
        return sorted(moje, key=lambda o: o.verzia, reverse=True)

    def zapis_odovzdanie(self, kluc, student_id, miesto_id, nazov_suboru, obsah, poznamka, kedy):
        self._dostupny()
        otl = _otlacok(miesto_id, nazov_suboru, hashlib.sha256(obsah).hexdigest(), poznamka)
        with self._lock:
            povodne = self._idem.over(student_id, kluc, otl)
            if povodne is not None:
                return povodne
            verzia = 1 + sum(1 for o in self._odovzdania if o.student_id == student_id and o.miesto_id == miesto_id)
            cislo = f"{kedy:%Y-%m%d}-{len(self._odovzdania) + 1:04d}"
            o = OdovzdanieZaznam(str(uuid.uuid4()), miesto_id, student_id, cislo, verzia, nazov_suboru,
                                 len(obsah), poznamka, kedy)
            self._odovzdania.append(o)
            self._prilohy[o.id] = obsah
            self._idem.uloz(student_id, kluc, otl, o)
            return o


class PamatovyWorkzone:
    """Náhrada Workzone: miestnosti a DO-RezervaciaMiestnosti."""

    def __init__(self, miestnosti: list[MiestnostZaznam]):
        self.nedostupny = False
        self._lock = threading.Lock()
        self._miestnosti = {m.id: m for m in miestnosti}
        self._rezervacie: dict[str, RezervaciaZaznam] = {}
        self._idem = _Idempotencia()

    def _dostupny(self):
        if self.nedostupny:
            raise NedostupnySystem("Workzone")

    def miestnosti(self):
        self._dostupny()
        return list(self._miestnosti.values())

    def obsadene_hodiny(self, miestnost_id, datum):
        self._dostupny()
        return sorted(h for r in self._rezervacie.values() if r.miestnost_id == miestnost_id and r.datum == datum
                      for h in range(r.od, r.do))

    def rezervacie_studenta(self, student_id):
        self._dostupny()
        return sorted((r for r in self._rezervacie.values() if r.student_id == student_id), key=lambda r: (r.datum, r.od))

    def rezervacia(self, rezervacia_id):
        self._dostupny()
        return self._rezervacie.get(rezervacia_id)

    def rezervuj(self, kluc, student_id, miestnost_id, datum, od, do, pocet_osob):
        self._dostupny()
        otl = _otlacok(miestnost_id, datum, od, do, pocet_osob)
        with self._lock:                                  # atomická kontrola prekrytia (BR-022)
            povodna = self._idem.over(student_id, kluc, otl)
            if povodna is not None:
                return povodna
            if any(r.miestnost_id == miestnost_id and r.datum == datum and r.od < do and od < r.do
                   for r in self._rezervacie.values()):
                raise KonfliktZapisu()
            r = RezervaciaZaznam(str(uuid.uuid4()), miestnost_id, student_id, datum, od, do, pocet_osob)
            self._rezervacie[r.id] = r
            self._idem.uloz(student_id, kluc, otl, r)
            return r

    def zrus(self, rezervacia_id):
        self._dostupny()
        with self._lock:
            self._rezervacie.pop(rezervacia_id, None)


# ------------------------------------------------------------------------- ukážkové dáta (demo, testy)
OSOBY = {
    "stu-1": "student", "stu-2": "student",
    "vyu-1": "vyucujuci", "vyu-2": "vyucujuci",
    "so-1": "studijne_oddelenie",
}


def ukazkove_temy(teraz: datetime) -> list[TemaZaznam]:
    otvorene = teraz + timedelta(days=5)
    return [
        TemaZaznam("6f1c3a52-0000-4000-8000-000000000001", "Mobilná aplikácia pre rezervácie", "Návrh a implementácia mobilného klienta.",
                   "Ing. Mária Kováčová", 1, 0, otvorene),
        TemaZaznam("6f1c3a52-0000-4000-8000-000000000002", "Analýza logov pomocou ML", "Detekcia anomálií v aplikačných logoch.",
                   "doc. Ing. Ján Horváth", 2, 2, otvorene),
        TemaZaznam("6f1c3a52-0000-4000-8000-000000000003", "Chatbot pre študijné oddelenie", "Asistent pre časté otázky študentov.",
                   "Ing. Peter Novák", 2, 0, otvorene),
        TemaZaznam("6f1c3a52-0000-4000-8000-000000000004", "Vizualizácia ArchiMate modelov", "Prehliadač modelov zo Sparx EA.",
                   "Ing. Lucia Bieliková", 2, 0, teraz - timedelta(days=1)),
    ]


def ukazkove_miesta(teraz: datetime) -> list[MiestoOdovzdaniaZaznam]:
    return [
        MiestoOdovzdaniaZaznam("8a2d4b63-0000-4000-8000-000000000001", "Zadanie 2 – SDD balík",
                               "Architektúra informačných systémov", teraz + timedelta(days=7), ("pdf", "zip"), 50 * 1024 * 1024),
        MiestoOdovzdaniaZaznam("8a2d4b63-0000-4000-8000-000000000002", "Projekt – fáza 2: fyzický model",
                               "Databázové systémy", teraz + timedelta(days=9), ("pdf", "sql", "zip"), 20 * 1024 * 1024),
        MiestoOdovzdaniaZaznam("8a2d4b63-0000-4000-8000-000000000003", "Zadanie 1 – Layered Viewpoint",
                               "Architektúra informačných systémov", teraz - timedelta(days=28), ("pdf",), 50 * 1024 * 1024),
    ]


UKAZKOVE_MIESTNOSTI = [
    MiestnostZaznam("WZ-2.40", "Workzone 2.40", 6),
    MiestnostZaznam("WZ-1.12", "Workzone 1.12", 4),
    MiestnostZaznam("WZ-3.05", "Workzone 3.05", 10),
]


def ukazkovy_uis(teraz: datetime) -> PamatovyUIS:
    return PamatovyUIS(OSOBY, ukazkove_temy(teraz), ukazkove_miesta(teraz))


def ukazkovy_workzone() -> PamatovyWorkzone:
    return PamatovyWorkzone(UKAZKOVE_MIESTNOSTI)
