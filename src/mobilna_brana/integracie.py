# SDD: generované z specification 0.4.0 · ADR-005 (Accepted) · baseline B-01 · prompt implement-change v1.0 · 2026-12-07
"""Adaptéry mobilnej brány na UIS (AIF-APIUIS, INT-008) a Workzone (INT-009) – ADR-005.

Master dát je UIS, resp. Workzone; brána ich neukladá (QR-008). Produkčné adaptéry nie sú súčasťou výrezu
(MF-06). V testoch a ukážke ich nahrádza mobilna_brana.nahrady.

Dohoda adaptéra (Q-27):
- zápis s Idempotency-Key je idempotentný: rovnaký kľúč a obsah vráti pôvodný záznam, iný obsah → KonfliktKluca,
- kapacitu témy (BR-012) a obsadenosť miestnosti (BR-022) overuje master pri zápise atomicky → KonfliktZapisu,
- nedostupný systém → NedostupnySystem (Q-26).
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional, Protocol


class NedostupnySystem(Exception):
    """UIS alebo Workzone neodpovedá (Q-26, QR-009)."""

    def __init__(self, system: str):
        super().__init__(system)
        self.system = system


class KonfliktKluca(Exception):
    """Idempotency-Key bol použitý s iným obsahom (Q-27)."""


class KonfliktZapisu(Exception):
    """Master odmietol zápis pre stav dát – obsadená téma (BR-012) alebo čas (BR-022)."""


# ------------------------------------------------------------------------------------------- UIS
@dataclass(frozen=True)
class SpravaZaznam:          # DO-Sprava
    id: str
    odosielatel_id: str
    prijemca_id: str
    text: str
    cas_odoslania: datetime


@dataclass(frozen=True)
class TemaZaznam:            # DO-Tema
    id: str
    nazov: str
    popis: str
    veduci: str
    kapacita: int
    obsadenost: int
    termin_prihlasovania: datetime


@dataclass(frozen=True)
class MiestoOdovzdaniaZaznam:
    id: str
    nazov: str
    predmet: str
    termin: datetime
    povolene_typy: tuple[str, ...]
    max_velkost_bajtov: int


@dataclass(frozen=True)
class OdovzdanieZaznam:      # DO-ZaznamOOdovzdani + údaje o DO-Priloha
    id: str
    miesto_id: str
    student_id: str
    cislo_potvrdenia: str
    verzia: int
    nazov_suboru: str
    velkost_bajtov: int
    poznamka: Optional[str]
    cas_odovzdania: datetime


class IntegraciaUIS(Protocol):
    # osoby (existujúca služba UIS – rola účastníka konverzácie, BR-009)
    def rola_osoby(self, osoba_id: str) -> Optional[str]: ...

    # DO-Sprava
    def konverzacie(self, ucastnik_id: str) -> dict[str, list[SpravaZaznam]]: ...
    def spravy(self, a_id: str, b_id: str) -> list[SpravaZaznam]: ...
    def zapis_spravu(self, kluc: str, odosielatel_id: str, prijemca_id: str, text: str, kedy: datetime) -> SpravaZaznam: ...

    # DO-Tema
    def temy(self) -> list[TemaZaznam]: ...
    def tema_studenta(self, student_id: str) -> Optional[str]: ...
    def prihlas_na_temu(self, student_id: str, tema_id: str) -> None: ...
    def odhlas_z_temy(self, student_id: str) -> None: ...

    # DO-OdovzdanySubor
    def miesta_odovzdania(self, student_id: str) -> list[MiestoOdovzdaniaZaznam]: ...
    def odovzdania(self, student_id: str, miesto_id: str) -> list[OdovzdanieZaznam]: ...
    def zapis_odovzdanie(self, kluc: str, student_id: str, miesto_id: str, nazov_suboru: str, obsah: bytes,
                         poznamka: Optional[str], kedy: datetime) -> OdovzdanieZaznam: ...


# -------------------------------------------------------------------------------------- Workzone
@dataclass(frozen=True)
class MiestnostZaznam:
    id: str
    nazov: str
    kapacita: int


@dataclass(frozen=True)
class RezervaciaZaznam:      # DO-RezervaciaMiestnosti
    id: str
    miestnost_id: str
    student_id: str
    datum: date
    od: int
    do: int
    pocet_osob: int


class IntegraciaWorkzone(Protocol):
    def miestnosti(self) -> list[MiestnostZaznam]: ...
    def obsadene_hodiny(self, miestnost_id: str, datum: date) -> list[int]: ...
    def rezervacie_studenta(self, student_id: str) -> list[RezervaciaZaznam]: ...
    def rezervacia(self, rezervacia_id: str) -> Optional[RezervaciaZaznam]: ...
    def rezervuj(self, kluc: str, student_id: str, miestnost_id: str, datum: date, od: int, do: int,
                 pocet_osob: int) -> RezervaciaZaznam: ...
    def zrus(self, rezervacia_id: str) -> None: ...
