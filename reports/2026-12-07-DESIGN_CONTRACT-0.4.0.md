# DESIGN_CONTRACT – API-Spravy, API-Temy, API-Odovzdanie, API-Rezervacie 0.1.0

Dátum: 2026-12-07 · Prompt: spec/prompts/design-contract.md · Pripravila: AI (Claude)
Specification 0.4.0 (proposed) · Architecture baseline B-01 · Policy: contract-design-profile.yaml (approved)

## Výsledok
Štyri proposed contracty sú v spec/contracts/proposed/. Mapping je v contract-mapping-0.4.0.yaml a pri každej
operácii v `x-sdd`.

| Contract | Requirement | Operácie |
|---|---|---|
| API-Spravy | R-001 | zoznamKonverzacii, spravyKonverzacie, poslatSpravu |
| API-Temy | R-003 | zoznamTem, mojaTema, zvolitTemu, odhlasitTemu |
| API-Odovzdanie | R-004 | zoznamMiestOdovzdania, detailMiestaOdovzdania, odovzdatZadanie |
| API-Rezervacie | R-005 | zoznamMiestnosti, obsadenostMiestnosti, mojeRezervacie, rezervovatMiestnost, zrusitRezervaciu |

## Kontroly
- Syntax: všetky štyri súbory sú platné OpenAPI 3.1 (openapi-spec-validator).
- Každá z 15 operácií má Requirement, rolu, pravidlá, scenáre a business proces (`x-sdd`).
- Každý scenár SC-001-01 až SC-005-08 je pokrytý aspoň jednou operáciou.

## Technické voľby (podľa approved profilu, na schválenie)
1. Base path `/api/v1`, cesty v tvare kebab-case plural (`/konverzacie`, `/miesta-odovzdania`, `/rezervacie`).
2. `Idempotency-Key` pri poslatSpravu, odovzdatZadanie a rezervovatMiestnost (Q-27). zvolitTemu (PUT) je
   idempotentná sama osebe.
3. Chyby v tvare problem+json s poľom `pravidlo`:
   - 401 a 403 pri prihlásení a role,
   - 404 pri cudzom alebo neexistujúcom zázname,
   - 409 pri konflikte pravidla alebo stavu,
   - 422 pri neplatných údajoch,
   - 503 pri nedostupnom UIS alebo Workzone (Q-26).
4. Súbor sa pri odovzdaní prenáša ako base64 v JSON (Q-28).
5. Rezervácia v celých hodinách: `od` je začiatok, `do` je koniec (8–20).

## Approval checklist (AGENTS.md kap. 9)

| Podmienka | Stav |
|---|---|
| Operácie majú business dôvod a Requirement ID | splnené |
| Mapping na Application Service a Component | splnené (poskytovateľ podľa Q-24, čaká na potvrdenie) |
| Glossary | splnené (pojmy doplnené pri schválení) |
| Pozitívne aj negatívne scenáre | splnené (28 scenárov) |
| Pravidlá vynútiteľné | splnené (BR-008 až BR-023) |
| Autentifikácia, autorizácia, citlivé údaje | splnené (QR-007, QR-008, BR-009, BR-010, BR-018, BR-023) |
| Error behavior, retry a idempotency | splnené (Q-26, Q-27) |
| Otvorené DECISION REQUIRED | Q-24 až Q-29 na potvrdenie |

Contracty ostávajú **proposed**, kým ich človek neschváli.
