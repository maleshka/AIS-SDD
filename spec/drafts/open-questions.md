# Otvorené otázky a rozhodnutia – R-002 Ticket a specification 0.4.0 (R-001, R-003, R-004, R-005)

Specification baseline: 0.3.0 (approved) · Architecture baseline: B-01

Rozhodnutia urobil človek (odpovede na otázky AI v konverzácii). AI ich iba zapísala na miesta uvedené v stĺpci „Zapísané v“.
Stĺpec „Podklad“ uvádza prvok modelu (B-01), dokumentáciu alebo pravidlo projektu, z ktorého rozhodnutie vychádza, prípadne že ho model neurčuje.
Stav súborov (`draft` → `approved`) a ADR (`Proposed` → `Accepted`) mení človek pri review.

## Rozhodnuté

| ID | Otázka | Podklad | Rozhodnutie | Rozhodol/a, dátum | Zapísané v |
|---|---|---|---|---|---|
| Q-01 | Kto poskytuje AS-SpravaTicketov a vlastní DO-Ticket | Model: Application structure TO BE (Manažment ticketov v Moje štúdium, Mobilná brána s funkciou Evidencia ticketov) a Information structure (Ticket ← Databáza mobilnej brány); MF-01 | **Mobilná brána** (cez AF-EvidenciaTicketov a AIF-APIBrany); AC-ManazmentTicketov je klientský modul Moje štúdium | Anna-Mariia Malesh, 2026-11-21 | ADR-001, components.yaml, data-objects.yaml, service-realization.yaml |
| Q-02 | Kde rozhoduje posudzovateľ | Model neurčuje; rozhranie pre zamestnancov nie je v rozsahu rozšírenia (dokumentácia) | Cez API mobilnej brány; klient pre zamestnancov je mimo rozsahu | Anna-Mariia Malesh, 2026-11-21 | interactions.yaml INT-002, BR-002 |
| Q-03 | Kto posudzuje a vidí konkrétny ticket | R-002 (žiadosť na vyučujúceho alebo študijné oddelenie); kto ticket vidí, model neurčuje | **Adresát zvolený študentom** (konkrétny vyučujúci alebo študijné oddelenie – vtedy ktorýkoľvek zamestnanec ŠO) | Anna-Mariia Malesh, 2026-11-21 | BR-002, BR-003, glossary |
| Q-04a | Stavy ticketu | Model: proces Vytvorenie ticketu → Posúdenie ticketu → Oznámenie výsledku; stavy ticketu model neurčuje | Podaný → V posudzovaní → Schválený / Zamietnutý; rozhodnutý ticket je konečný | Anna-Mariia Malesh, 2026-11-21 | lifecycles.yaml, BR-001 |
| Q-04b | Prechod Podaný → V posudzovaní | Model neurčuje | **Posudzovateľ ticket prevezme**; rozhodnúť možno iba ticket V posudzovaní | Anna-Mariia Malesh, 2026-11-21 | lifecycles.yaml, BR-004 |
| Q-05 | Povinné údaje ticketu | Model neurčuje | **Predmet, popis, adresát**; bez príloh | Anna-Mariia Malesh, 2026-11-21 | BR-005, data-objects.yaml, SC-002-02 |
| Q-06 | Odôvodnenie rozhodnutia | Model neurčuje | **Povinné pri zamietnutí**, voliteľné pri schválení | Anna-Mariia Malesh, 2026-11-21 | BR-006, SC-002-06, SC-002-09 |
| Q-07 | Notifikácie a výpadok notifikačnej služby | Model: Notifikácia o stave ticketu, funkcia Odosielanie notifikácií; správanie pri výpadku model neurčuje | **Iba pri rozhodnutí**; rozhodnutie sa uloží vždy, zlyhanie notifikácie sa zaznamená | Anna-Mariia Malesh, 2026-11-21 | ADR-003, BR-007, QR-003, INT-003, SC-002-11 |
| Q-08 | Prístup a audit (GDPR) | Model: Constraint GDPR (spracovanie osobných údajov); konkrétny prístup a audit model neurčuje | Ticket vidí **iba žiadateľ a adresát**; každá zmena stavu sa **auditne zaznamená** | Anna-Mariia Malesh, 2026-11-21 | BR-003, QR-002, SC-002-04 |
| Q-10a | Autentifikácia | Model neurčuje; existujúce prihlásenie aplikácie Moje štúdium | Existujúce prihlásenie aplikácie, bearer token | Anna-Mariia Malesh, 2026-11-21 | contract-design-profile.yaml, QR-001 |
| Q-10b | Odkiaľ brána pozná rolu | Model neurčuje | Identitu a rolu dodá existujúce prihlásenie; v testoch testovací token | Anna-Mariia Malesh, 2026-11-21 | contract-design-profile.yaml, QR-001 |
| Q-11 | Opakované odoslanie a súbeh | Model neurčuje | **Ochrana proti duplicite** (`Idempotency-Key` pri vytvorení); pri súbehu rozhodnutí platí prvé (BR-001) | Anna-Mariia Malesh, 2026-11-21 | contract-design-profile.yaml, BR-001, SC-002-10 |
| Q-19 | Kto rozhoduje prevzatý ticket (najmä pri adresátovi ŠO) | Model neurčuje | **Iba posudzovateľ, ktorý ticket prevzal**; iný ho už prevziať ani rozhodnúť nemôže | Anna-Mariia Malesh, 2026-11-21 | BR-004 (0.2.1), API-Tickets rozhodnutTicket |
| Q-09 | Väzba Backend mobilnej brány → Mobilná brána v modeli | Model: Technology Usage Viewpoint TO BE (chýbajúca väzba, MF-02) | **Doplnená v EA** (Technology Usage Viewpoint TO BE) | Anna-Mariia Malesh, 2026-11-22 | deployment.yaml, architecture-context.yaml |
| Q-13 | Komunikačný štýl klient ↔ brána | Model: väzba Serving Mobilná brána → Moje štúdium; komunikačný štýl model neurčuje | **Synchrónne REST / HTTPS + JSON** | Anna-Mariia Malesh, 2026-11-21 | ADR-002, interactions.yaml |
| Q-14a | Technológia candidate code | Model: Technology viewpoint TO BE (Server mobilnej brány, Databázový server); konkrétny produkt model neurčuje | Python + FastAPI, relačná DB (SQLite v testoch) | Anna-Mariia Malesh, 2026-11-21 | ADR-004 |
| Q-15 | Výkon a dostupnosť | Model neurčuje | Čísla sa neurčujú – **nie je predmetom tohto výrezu** | Anna-Mariia Malesh, 2026-11-22 | QR-005 (not applicable) |
| Q-16 | Stav GAP Analysis | Model: Gap Analysis viewpoint | **Spracovaná v modeli a schválená tímom** | Anna-Mariia Malesh, 2026-11-22 | gap-analysis.md |
| Q-17 | Enterprise Continuum – vlastník, verzia, zrelosť | Model: Enterprise Continuum viewpoint (ABB/SBB); vlastníka, verziu a zrelosť model neurčuje | Mobilná brána, Moje štúdium, UIS: **FIIT STU / STU**, aktuálna produkčná, v prevádzke; Firebase: **Google**, v prevádzke | Anna-Mariia Malesh, 2026-11-22 | reuse-catalog.yaml |
| Q-18 | Vlastníci | Model neurčuje | C-001, BR-003, QR-001, QR-004, QR-006: **Študijné oddelenie** (ACT-ZamestnanecSO); QR-002, QR-003, QR-005: **Solution Architect** | Anna-Mariia Malesh, 2026-11-22 | requirements.yaml, business-rules.yaml, quality-requirements.yaml |
| Q-20 | Doba uchovávania ticketov | Model: Constraint GDPR; dobu uchovávania model neurčuje | **Do konca štúdia študenta**, potom sa ticket vymaže | Anna-Mariia Malesh, 2026-11-22 | QR-006 (nové, spec 0.3.0) |

Všetky otázky sú uzavreté.

## Specification 0.4.0 – R-001 Správy, R-003 Témy, R-004 Odovzdanie zadaní, R-005 Rezervácia miestnosti

### Rozhodnuté

| ID | Otázka | Podklad | Rozhodnutie | Rozhodol/a, dátum | Zapísané v |
|---|---|---|---|---|---|
| Q-21 | Pre ktoré funkcie urobiť plné SDD | Model: Motivation viewpoint (R-001 až R-005) a Implementation and Migration; rozsah SDD je rozhodnutie tímu | **R-001, R-003, R-004, R-005**; notifikácie (D-003, D-009) ostávajú iba v prototype | Anna-Mariia Malesh, 2026-12-07 | manifest (0.4.0), requirements |
| Q-22 | Ako riešiť zápisové rozhranie UIS a Workzone, ktoré model neopisuje (MF-06) | Model zápisové rozhranie UIS a Workzone neopisuje (MF-06); predpoklady v ocenení | **Adaptér + testovacia náhrada**; produkčný adaptér po overení rozhraní | Anna-Mariia Malesh, 2026-12-07 | ADR-005 |
| Q-23 | Biznis pravidlá nových funkcií | Model pravidlá neurčuje; podkladom je prototyp aplikácie | **Podľa prototypu** (demo_ui/index.html) ako návrh: BR-008 až BR-023 | Anna-Mariia Malesh, 2026-12-07 | business-rules (0.4.0) |
| Q-24 | Kto poskytuje AS-ManazmentSprav, AS-Temy, AS-OdovzdanieZadani, AS-RezervaciaMiestnosti (MF-04, MF-05) | Model: Application structure TO BE (moduly v Moje štúdium), Application cooperation TO BE (UIS a Workzone → Mobilná brána); Solution concept v dokumentácii; MF-04, MF-05 | **Mobilná brána** cez AIF-APIBrany; moduly v Moje štúdium sú klienti (analógia ADR-001) (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | ADR-005, components, service-realization |
| Q-25 | Môže v konverzácii písať aj vyučujúci | Model: Service realization viewpoint (Účastník komunikácie je študent aj Pedagogický zbor) | **Áno** – Účastník komunikácie je študent aj Pedagogický zbor (Service realization viewpoint); vyučujúci píše iba študentovi (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | BR-009, SC-001-03 |
| Q-26 | Správanie pri nedostupnom UIS / Workzone | Model neurčuje | **503**, nič sa nezmení, brána automaticky neopakuje; klient môže zopakovať (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | QR-009, ADR-005 |
| Q-27 | Opakované odoslanie a súbeh pri zápise do UIS / Workzone | Model neurčuje | **Idempotency-Key** pri správe, odovzdaní a rezervácii; deduplikáciu a atomickú kontrolu kapacity a obsadenosti robí master pri zápise; pri súbehu platí prvý zápis (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | ADR-005, BR-012, BR-022 |
| Q-28 | Prenos súboru pri odovzdaní | Model neurčuje; pravidlo projektu contract-design-profile (REST / HTTPS + JSON) | **JSON s obsahom v base64** (profil REST / HTTPS + JSON, bez novej závislosti) (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | API-Odovzdanie |
| Q-29 | Uchovávanie a audit správ, tém, odovzdaní a rezervácií | Model: Information structure (master dát je UIS a Workzone); dobu uchovávania model neurčuje | **Riadi sa pravidlami UIS a Workzone** (master); brána dáta neukladá a nezapisuje ich obsah do logu (návrh AI, potvrdené) | Anna-Mariia Malesh, 2026-12-07 | QR-008 |

Všetky otázky specification 0.4.0 sú uzavreté.
