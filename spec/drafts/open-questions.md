# Otvorené otázky a rozhodnutia – R-002 Ticket a specification 0.4.0 (R-001, R-003, R-004, R-005)

Specification baseline: 0.3.0 (approved) · Architecture baseline: B-01

Rozhodnutia urobil človek (odpovede na otázky AI v konverzácii). AI ich iba zapísala na miesta uvedené v stĺpci „Zapísané v“.
Stav súborov (`draft` → `approved`) a ADR (`Proposed` → `Accepted`) mení človek pri review.

## Rozhodnuté

| ID | Otázka | Rozhodnutie | Rozhodol/a, dátum | Zapísané v |
|---|---|---|---|---|
| Q-01 | Kto poskytuje AS-SpravaTicketov a vlastní DO-Ticket | **Mobilná brána** (cez AF-EvidenciaTicketov a AIF-APIBrany); AC-ManazmentTicketov je klientský modul Moje štúdium | Anna-Mariia Malesh, 2026-11-21 | ADR-001, components.yaml, data-objects.yaml, service-realization.yaml |
| Q-02 | Kde rozhoduje posudzovateľ | Cez API mobilnej brány; klient pre zamestnancov je mimo rozsahu | Anna-Mariia Malesh, 2026-11-21 | interactions.yaml INT-002, BR-002 |
| Q-03 | Kto posudzuje a vidí konkrétny ticket | **Adresát zvolený študentom** (konkrétny vyučujúci alebo študijné oddelenie – vtedy ktorýkoľvek zamestnanec ŠO) | Anna-Mariia Malesh, 2026-11-21 | BR-002, BR-003, glossary |
| Q-04a | Stavy ticketu | Podaný → V posudzovaní → Schválený / Zamietnutý; rozhodnutý ticket je konečný | Anna-Mariia Malesh, 2026-11-21 | lifecycles.yaml, BR-001 |
| Q-04b | Prechod Podaný → V posudzovaní | **Posudzovateľ ticket prevezme**; rozhodnúť možno iba ticket V posudzovaní | Anna-Mariia Malesh, 2026-11-21 | lifecycles.yaml, BR-004 |
| Q-05 | Povinné údaje ticketu | **Predmet, popis, adresát**; bez príloh | Anna-Mariia Malesh, 2026-11-21 | BR-005, data-objects.yaml, SC-002-02 |
| Q-06 | Odôvodnenie rozhodnutia | **Povinné pri zamietnutí**, voliteľné pri schválení | Anna-Mariia Malesh, 2026-11-21 | BR-006, SC-002-06, SC-002-09 |
| Q-07 | Notifikácie a výpadok notifikačnej služby | **Iba pri rozhodnutí**; rozhodnutie sa uloží vždy, zlyhanie notifikácie sa zaznamená | Anna-Mariia Malesh, 2026-11-21 | ADR-003, BR-007, QR-003, INT-003, SC-002-11 |
| Q-08 | Prístup a audit (GDPR) | Ticket vidí **iba žiadateľ a adresát**; každá zmena stavu sa **auditne zaznamená** | Anna-Mariia Malesh, 2026-11-21 | BR-003, QR-002, SC-002-04 |
| Q-10a | Autentifikácia | Existujúce prihlásenie aplikácie, bearer token | Anna-Mariia Malesh, 2026-11-21 | contract-design-profile.yaml, QR-001 |
| Q-10b | Odkiaľ brána pozná rolu | Identitu a rolu dodá existujúce prihlásenie; v testoch testovací token | Anna-Mariia Malesh, 2026-11-21 | contract-design-profile.yaml, QR-001 |
| Q-11 | Opakované odoslanie a súbeh | **Ochrana proti duplicite** (`Idempotency-Key` pri vytvorení); pri súbehu rozhodnutí platí prvé (BR-001) | Anna-Mariia Malesh, 2026-11-21 | contract-design-profile.yaml, BR-001, SC-002-10 |
| Q-19 | Kto rozhoduje prevzatý ticket (najmä pri adresátovi ŠO) | **Iba posudzovateľ, ktorý ticket prevzal**; iný ho už prevziať ani rozhodnúť nemôže | Anna-Mariia Malesh, 2026-11-21 | BR-004 (0.2.1), API-Tickets rozhodnutTicket |
| Q-09 | Väzba Backend mobilnej brány → Mobilná brána v modeli | **Doplnená v EA** (Technology Usage Viewpoint TO BE) | Anna-Mariia Malesh, 2026-11-22 | deployment.yaml, architecture-context.yaml |
| Q-13 | Komunikačný štýl klient ↔ brána | **Synchrónne REST / HTTPS + JSON** | Anna-Mariia Malesh, 2026-11-21 | ADR-002, interactions.yaml |
| Q-14a | Technológia candidate code | Python + FastAPI, relačná DB (SQLite v testoch) | Anna-Mariia Malesh, 2026-11-21 | ADR-004 |
| Q-15 | Výkon a dostupnosť | Čísla sa neurčujú – **nie je predmetom tohto výrezu** | Anna-Mariia Malesh, 2026-11-22 | QR-005 (not applicable) |
| Q-16 | Stav GAP Analysis | **Spracovaná v modeli a schválená tímom** | Anna-Mariia Malesh, 2026-11-22 | gap-analysis.md |
| Q-17 | Enterprise Continuum – vlastník, verzia, zrelosť | Mobilná brána, Moje štúdium, UIS: **FIIT STU / STU**, aktuálna produkčná, v prevádzke; Firebase: **Google**, v prevádzke | Anna-Mariia Malesh, 2026-11-22 | reuse-catalog.yaml |
| Q-18 | Vlastníci | C-001, BR-003, QR-001, QR-004, QR-006: **Študijné oddelenie** (ACT-ZamestnanecSO); QR-002, QR-003, QR-005: **Solution Architect** | Anna-Mariia Malesh, 2026-11-22 | requirements.yaml, business-rules.yaml, quality-requirements.yaml |
| Q-20 | Doba uchovávania ticketov | **Do konca štúdia študenta**, potom sa ticket vymaže | Anna-Mariia Malesh, 2026-11-22 | QR-006 (nové, spec 0.3.0) |

Všetky otázky sú uzavreté.

## Specification 0.4.0 – R-001 Správy, R-003 Témy, R-004 Odovzdanie zadaní, R-005 Rezervácia miestnosti

### Rozhodnuté

| ID | Otázka | Rozhodnutie | Rozhodol/a, dátum | Zapísané v |
|---|---|---|---|---|
| Q-21 | Pre ktoré funkcie urobiť plné SDD | **R-001, R-003, R-004, R-005**; notifikácie (D-003, D-009) ostávajú iba v prototype | Anna-Mariia Malesh, 2026-12-07 | manifest (0.4.0), requirements |
| Q-22 | Ako riešiť zápisové rozhranie UIS a Workzone, ktoré model neopisuje (MF-06) | **Adaptér + testovacia náhrada**; produkčný adaptér po overení rozhraní | Anna-Mariia Malesh, 2026-12-07 | ADR-005 |
| Q-23 | Biznis pravidlá nových funkcií | **Podľa prototypu** (demo_ui/index.html) ako návrh: BR-008 až BR-023 | Anna-Mariia Malesh, 2026-12-07 | business-rules (0.4.0) |
| Q-24 | Kto poskytuje AS-ManazmentSprav, AS-Temy, AS-OdovzdanieZadani, AS-RezervaciaMiestnosti (MF-04, MF-05) | **Mobilná brána** cez AIF-APIBrany; moduly v Moje štúdium sú klienti (analógia ADR-001) (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | ADR-005, components, service-realization |
| Q-25 | Môže v konverzácii písať aj vyučujúci | **Áno** – Účastník komunikácie je študent aj Pedagogický zbor (Service realization viewpoint); vyučujúci píše iba študentovi (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | BR-009, SC-001-03 |
| Q-26 | Správanie pri nedostupnom UIS / Workzone | **503**, nič sa nezmení, brána automaticky neopakuje; klient môže zopakovať (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | QR-009, ADR-005 |
| Q-27 | Opakované odoslanie a súbeh pri zápise do UIS / Workzone | **Idempotency-Key** pri správe, odovzdaní a rezervácii; deduplikáciu a atomickú kontrolu kapacity a obsadenosti robí master pri zápise; pri súbehu platí prvý zápis (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | ADR-005, BR-012, BR-022 |
| Q-28 | Prenos súboru pri odovzdaní | **JSON s obsahom v base64** (profil REST / HTTPS + JSON, bez novej závislosti) (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | API-Odovzdanie |
| Q-29 | Uchovávanie a audit správ, tém, odovzdaní a rezervácií | **Riadi sa pravidlami UIS a Workzone** (master); brána dáta neukladá a nezapisuje ich obsah do logu (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | QR-008 |

Všetky otázky specification 0.4.0 sú uzavreté.
