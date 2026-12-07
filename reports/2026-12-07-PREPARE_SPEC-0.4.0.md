# PREPARE_SPEC – specification 0.4.0 (R-001, R-003, R-004, R-005)

Dátum: 2026-12-07 · Prompt: spec/prompts/prepare-spec.md · Pripravila: AI (Claude), rozhodnutia: Anna-Mariia Malesh
Východisko: specification 0.3.0 (approved) · Architecture baseline B-01

## Pochopenie úlohy
Rozšíriť SDD balík z R-002 Ticket na ďalšie štyri požiadavky z Motivation viewpointu (Q-21).

| Požiadavka | Funkcia | Plateau | Deliverable |
|---|---|---|---|
| R-001 | Písanie a odosielanie správ vyučujúcim | Prechodný stav (MVP) | D-004 Modul správ |
| R-003 | Prihlásenie na tému | Cieľový stav | D-006 Modul prihlasovania na témy |
| R-004 | Odovzdanie zadania | Cieľový stav | D-007 Modul odovzdania zadaní |
| R-005 | Rezervácia miestnosti | Cieľový stav | D-008 Modul rezervácií (zápis do Workzone) |

Notifikácie nemajú vlastnú požiadavku a ostávajú iba v prototype (Q-21).

## Použité vstupy
- **Obrázky B-01:** motivation, service-realization, information-structure, application-structure/cooperation/usage-to-be,
  implementation-migration.
- **Dokumentácia:** AIS.pdf, kap. 2 a 3.2 (Predpoklady).
- **Schválené súbory 0.3.0:** AGENTS.md, contract-design-profile.yaml.

## Kontrola kontextu (AGENTS.md kap. 4)

| Položka | R-001 | R-003 | R-004 | R-005 |
|---|---|---|---|---|
| Goal / Requirement | G-001 / R-001 | G-002 / R-003 | G-002 / R-004 | G-002 / R-005 |
| Rola | ROLE-UcastnikKomunikacie | ROLE-RiesitelZadania | ROLE-RiesitelZadania | ROLE-Ziadatel |
| Proces / služba | BP-VymenaSprav / BS-PosielanieSprav | BP-PrihlasenieNaTemu / BS-PrihlasovanieNaTemy | BP-OdovzdanieZadania / BS-OdovzdanieZadani | BP-RezervaciaMiestnosti / BS-RezervovanieMiestnosti |
| Application Usage | AS-ManazmentSprav → BP | AS-Temy → BP | AS-OdovzdanieZadani → BP | AS-RezervaciaMiestnosti → BP |
| Poskytujúci komponent | **MF-04 → Q-24** | **MF-04 → Q-24** | **MF-04 → Q-24** | **MF-04, MF-05 → Q-24** |
| Data Object / master | DO-Sprava / UIS | DO-Tema / UIS | DO-ZaznamOOdovzdani, DO-Priloha / UIS | DO-RezervaciaMiestnosti / Workzone |
| Integrácia | **MF-06 → Q-22** (AIF-APIUIS) | **MF-06 → Q-22** | **MF-06 → Q-22** | **MF-06 → Q-22** (Workzone) |
| Pravidlá a scenáre | chýbali → **Q-23** | chýbali → **Q-23** | chýbali → **Q-23** | chýbali → **Q-23** |
| Technológia | bez zmeny (ADR-004); brána nepotrebuje nové úložisko | rovnako | rovnako | rovnako |

## Rozhodnutia a otázky
- **Rozhodla Anna-Mariia Malesh (2026-12-07):**
  - Q-21 rozsah,
  - Q-22 adaptér a testovacia náhrada,
  - Q-23 pravidlá podľa prototypu.
- **Na potvrdenie pri schválení 0.4.0:** Q-24 až Q-29 (spec/drafts/open-questions.md) a ADR-005 (Proposed).

## Navrhovaný výstup (spec/drafts/0.4.0/)
- architecture-context-additions.yaml: 50 nových prvkov, väzby a zistenia MF-04 až MF-06.
- requirements-rules-additions.yaml:
  - R-001, R-003, R-004, R-005,
  - BR-008 až BR-023,
  - QR-007 až QR-009.
- business-application-additions.yaml:
  - roly, udalosti a procesy,
  - service realization a komponenty,
  - dátové objekty,
  - INT-004 až INT-009,
  - lifecycle rezervácie a verzie odovzdania.
- stories/: US-001, US-003, US-004 a US-005 a 28 scenárov SC-001-01 až SC-005-08.

## Traceability
Každá požiadavka má reťaz: Goal → Outcome → Requirement → Business Service → Process → Application Service →
Contract → scenáre. Kód a testy doplní IMPLEMENT_CHANGE.
