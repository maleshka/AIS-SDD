# VERIFY_CHANGE – validation report specification 0.4.0

Dátum: 2026-12-07 · Prompt: spec/prompts/verify-change.md v1.1 · Pripravila: AI (Claude), rozhodnutia: Anna-Mariia Malesh
Specification **0.4.0** (approved 2026-12-07) · Architecture baseline B-01
Approved contracty: **API-Spravy**, **API-Temy**, **API-Odovzdanie**, **API-Rezervacie** 0.1.0 (nové) a **API-Tickets** 0.1.0 (bez zmeny)
Rozsah: R-001 Správy, R-003 Témy, R-004 Odovzdanie zadaní, R-005 Rezervácia miestnosti (Q-21). R-002 Ticket bol overený
v reports/2026-11-23-VERIFY_CHANGE-R-002.md. Jeho testy sa spustili znova a prešli.

V tomto režime sa nemenila specification, contract, code, tests ani rozhodnutia. Report iba zaznamenáva výsledky kontrol.

## Výsledky kontrol

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax YAML všetkých súborov spec/ | **PASS** | `tools/check_spec.py .` → RESULT: PASS |
| 2 | Štyri nové contracty sú platné OpenAPI 3.1 a majú `x-status: approved` | **PASS** | test_vsetky_approved_contracty_su_platne_a_schvalene; approval.yaml `approvals_0_4_0` |
| 3 | Existencia všetkých použitých IDs | **PASS** | check_spec: všetky IDs definované (275) |
| 4 | Traceability R → US → SC → test a contract → code | **PASS** | traceability.yaml (+82 väzieb); check_spec: scenáre vo feature = acceptance_scenarios pre R-001 (7), R-003 (6), R-004 (7), R-005 (8) |
| 5 | Service Realization a Application Usage | **PASS** | service-realization.yaml: BP-* ← AS-ManazmentSprav, AS-Temy, AS-OdovzdanieZadani, AS-RezervaciaMiestnosti ← AC-MobilnaBrana (Q-24, ADR-005); klientské moduly používajú služby cez AIF-APIBrany (components.yaml) |
| 6 | Component boundaries (ADR-005, PRI-002) | **PASS** | nový kód iba v src/mobilna_brana (AC-MobilnaBrana); klientské moduly sa negenerujú; ukážka demo_ui volá iba API brány |
| 7 | Allowed dependencies | **PASS** | UIS a Workzone iba cez adaptéry `IntegraciaUIS` a `IntegraciaWorkzone` (integracie.py, INT-008, INT-009); žiadna nová knižnica (iba štandardná knižnica, fastapi, pydantic) |
| 8 | Zhoda kódu s contractmi – operácie | **PASS** | test_brana_ma_presne_operacie_vsetkych_contractov: operácie brány = únia 5 contractov (cesty, metódy, operationId) |
| 9 | Zhoda kódu s contractmi – odpovede | **PASS** | každá odpoveď v testoch je overená voči status kódom a JSON schéme svojho contractu (tests/conftest.py, KlientSKontrolouContractu) |
| 10 | Mapping operácií na SDD | **PASS** | test_kazda_operacia_0_4_0_ma_mapping_na_sdd; contract-mapping-0.4.0.yaml |
| 11 | Pokrytie scenárov | **PASS** | SC-001-01…07, SC-003-01…06, SC-004-01…07, SC-005-01…08: 28/28 má automatizovaný test |
| 12 | Pokrytie pravidiel BR-008…BR-023 | **PASS** | každé pravidlo má aspoň jeden scenár s testom (tagy vo features). BR-009, BR-011, BR-013, BR-015 a BR-018 majú aj priamy test |
| 13 | Súbeh a idempotencia (Q-27) | **PASS** | SC-003-06 (o posledné miesto rozhodne prvé prihlásenie), SC-001-05, SC-004-06, test_Q_27_opakovana_rezervacia_s_rovnakym_klucom |
| 14 | QR-007 prístup podľa roly | **PASS** | test_QR_007_* v test_spravy, test_temy, test_odovzdanie, test_rezervacie (401 bez prihlásenia, 403 pre nesprávnu rolu) |
| 15 | QR-008 brána neukladá dáta, obsah nie je v logu | **PASS** | test_QR_008_text_spravy_nie_je_v_logu, test_QR_008_obsah_suboru_nie_je_v_logu; služby nemajú vlastné úložisko |
| 16 | QR-009 nedostupný UIS / Workzone → 503 bez zmeny | **PASS** | SC-001-06, SC-004-07, SC-005-08, test_QR_009_pri_nedostupnom_uis_503 |
| 17 | Stav ADR | **PASS** | ADR-001…ADR-005 Accepted |
| 18 | Otvorené DECISION REQUIRED | **PASS** | open-questions.md: Q-21…Q-29 rozhodnuté 2026-12-07 |
| 19 | Vlastníci nových pravidiel a QR | **PASS** | owner vyplnený pri BR-008…BR-023 a QR-007…QR-009 |
| 20 | MF-04, MF-05 (kto poskytuje nové služby) | **PASS** | rozhodnuté Q-24 a ADR-005: model sa nemení, väzba Realization sa iba spresňuje (rovnako ako ADR-001 pri MF-01) |
| 21 | MF-06: idempotentný a atomický zápis do skutočného UIS a Workzone | **UNKNOWN** | zápisové rozhrania model neopisuje. ADR-005 to vedie ako predpoklad na overenie pri analýze rozhraní (CP-01, CP-07). Overené je iba voči testovacej náhrade |
| 22 | Produkčné adaptéry UIS a Workzone | **not applicable** | ADR-005 (Accepted): produkčné adaptéry nie sú súčasťou výrezu; v testoch a ukážke testovacie náhrady (nahrady.py) |
| 23 | Notifikácie o správach a rezerváciách (D-003, D-009) | **not applicable** | Q-21: mimo SDD, iba prototyp v demo_ui |
| 24 | Deployable Artifact | **not applicable** | deployment.yaml: `deployable_artifact_required: false` (bez zmeny) |
| 25 | Regresia R-002 Ticket | **PASS** | pôvodné testy API-Tickets prešli v rovnakom behu (70 passed) |
| 26 | Jeden konzistentný pull request | **not applicable** | 7. 12.: FAIL (PR neexistoval). Rozhodnutie Anna-Mariia Malesh, 2026-12-21: projekt sa odovzdáva ako zip z `main`, preto sa vetva `sdd/0.4.0-studijne-ukony` zlúčila priamo do `main` bez PR. Specification, contracty, kód, testy a reporty sú v jednom zlúčení s tagom `spec-v0.4.0` |

**Súhrn:** 21× PASS · 0× FAIL · 1× UNKNOWN · 4× not applicable (stav po doplnení 2026-12-21; 7. 12. bolo 1× FAIL pri kontrole 26).
Funkčná zmena je overená (kontroly 1–16 a 25). UNKNOWN je
predpoklad o skutočných systémoch UIS a Workzone, ktorý ADR-005 výslovne ponecháva na analýzu rozhraní.

## Testy

`70 passed` (pytest, Python 3.14). Spustenie: `.venv/bin/python -m pytest -v`

| Súbor | Testy | Pokrýva |
|---|---|---|
| tests/test_spravy.py | 10 | SC-001-01…07, BR-008…BR-010, QR-007, QR-008 |
| tests/test_temy.py | 10 | SC-003-01…06, BR-011…BR-013, QR-007, QR-009 |
| tests/test_odovzdanie.py | 11 | SC-004-01…07, BR-014…BR-018, QR-007, QR-008 |
| tests/test_rezervacie.py | 10 | SC-005-01…08, BR-019…BR-023, Q-27, QR-007 |
| tests/test_contract.py | 6 | platnosť a schválenie contractov, operácie, mapping (3 z nich pre API-Tickets) |
| tests/test_akceptacia.py | 23 | R-002 API-Tickets 0.1.0 – regresia |

## Ukážka

Webová ukážka (`demo.py`, `demo_ui/index.html`) volá operácie všetkých piatich contractov proti testovacím náhradám
UIS a Workzone. Nie je candidate code ani dôkazom v tejto kontrole. Overená bola ručne headless prehliadačom
2026-12-07: odoslanie správy a odpoveď vyučujúceho, prihlásenie na tému, BR-012, odovzdanie, BR-015, rezervácia,
BR-021, zrušenie rezervácie.

## Gate 7

Doplnené 2026-12-21: vetva `sdd/0.4.0-studijne-ukony` je zlúčená do `main` a baseline je označený tagom `spec-v0.4.0`
(rozhodnutie Anna-Mariia Malesh). Kontrola 21 ostáva UNKNOWN: správanie skutočných systémov UIS a Workzone pri zápise
nie je súčasťou výrezu, v riešení ich nahrádza testovacia náhrada (ADR-005).
