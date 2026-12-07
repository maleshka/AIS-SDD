# SDD – Moje štúdium extension

Specification-Driven Development balík pre funkcie rozšírenia aplikácie Moje štúdium:

- **R-002 Ticket** – študent vytvorí ticket a sleduje jeho schválenie alebo zamietnutie (specification 0.2.1 – 0.3.0),
- **R-001 Správy, R-003 Témy, R-004 Odovzdanie zadaní, R-005 Rezervácia miestnosti** (specification 0.4.0).

Notifikácie o správach a rezerváciách sú iba v prototype (Q-21). Balík nadväzuje na architektonický model v Sparx EA
(`Moje_studium_extended_2026_11_21_v21.qea`, baseline **B-01**).

Specification **0.4.0 – approved** (Anna-Mariia Malesh, 2026-12-07) · Contracty **API-Tickets, API-Spravy, API-Temy,
API-Odovzdanie, API-Rezervacie 0.1.0 – approved**.

## Stav etáp

| Etapa | Stav | Hlavné súbory |
|---|---|---|
| 1 Problém a motivácia | approved | requirements.yaml, glossary.md, business/scenarios/BSC-002 |
| 2 Business proces a služba | approved | business/actors-processes.yaml |
| 3 Aplikačné služby a komponenty | approved (Q-01, Q-13, Q-24) | application/*.yaml, ADR-001, ADR-002, ADR-005 |
| 4 Správanie, pravidlá, scenáre | approved (Q-03…Q-08, Q-11, Q-19, Q-23…Q-29), 39 scenárov, BR-001…BR-023 | business-rules.yaml, lifecycles.yaml, stories/ |
| 5 Technológia a deployment | approved | technology/*.yaml, ADR-004 |
| 6 Contract | **approved** API-Tickets, API-Spravy, API-Temy, API-Odovzdanie, API-Rezervacie 0.1.0 | contracts/approved/, approval.yaml |
| 7 Implementácia a overenie | candidate code + 70 testov PASS; VERIFY 0.4.0 (7. 12.): 21 PASS, 1 FAIL (chýba PR), 1 UNKNOWN (MF-06), 3 not applicable | src/, tests/, reports/ |


## Priebeh (reporty)

PREPARE_SPEC → DESIGN_CONTRACT → schválenie contractu → IMPLEMENT_CHANGE (plán) → VERIFY_CHANGE – všetko v [reports/](reports/).
Prompty v [spec/prompts/](spec/prompts/).

## Spustenie testov

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -v
```

Výsledky overenia: [R-002](reports/2026-11-23-VERIFY_CHANGE-R-002.md), [0.4.0](reports/2026-12-07-VERIFY_CHANGE-0.4.0.md).

## Ukážka v prehliadači

```bash
.venv/bin/python demo.py
```

Otvor **http://127.0.0.1:8000/** – webová ukážka aplikácie Moje štúdium. Tickety, správy, témy, odovzdanie
a rezervácie volajú živé API brány. UIS a Workzone nahrádzajú testovacie náhrady s ukážkovými dátami (ADR-005),
ktoré sa po reštarte servera vrátia do pôvodného stavu. Vyučujúci v ukážke odpovedá na správu cez to isté API.
Notifikácie o správach a rezerváciách sú iba prototyp. Prevzatie a rozhodnutie posudzovateľa sa robí cez Swagger
nižšie. Stránka `demo_ui/index.html` volá iba operácie schválených contractov.

Swagger: http://127.0.0.1:8000/docs. Pri operácii klikni *Try it out* a do poľa `authorization` napíš
`Bearer t-student-1` (študent), `Bearer t-so-1` (študijné oddelenie), `Bearer t-vyucujuci-1` alebo `Bearer t-pn`
(vyučujúci z ukážky správ).
Prihlásenie a notifikácie sú ukážkové (rovnaké ako v testoch); notifikácie sa vypisujú do terminálu.

## Kontrola balíka

```bash
python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/check_spec.py .
```

Kontroluje syntax YAML, či každé použité ID je definované a či scenáre vo features zodpovedajú acceptance_scenarios
každého approved Requirementu (R-001 až R-005).

## Mimo SDD

FPA, nacenenie a harmonogram sú v projektovej dokumentácii: `../FPA_Moje_studium_extension.xlsx`.
