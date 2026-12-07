# ADR-005 Poskytovateľ služieb správ, tém, odovzdania a rezervácií a integrácia s UIS a Workzone

## Status
Accepted

> Návrh pripravila AI (Claude) v PREPARE_SPEC 0.4.0. Stav Accepted zapísaný na pokyn Anna-Mariia Malesh, 2026-12-07 (schválenie specification 0.4.0).

## Context
Specification 0.4.0 rozširuje SDD z R-002 na R-001 Správy, R-003 Témy, R-004 Odovzdanie zadaní a R-005 Rezervácia
miestnosti (rozhodnutie Q-21).

- **Kto službu poskytuje (MF-04).** Aplikačné služby AS-ManazmentSprav, AS-Temy, AS-OdovzdanieZadani
  a AS-RezervaciaMiestnosti v modeli B-01 realizujú iba klientské moduly vnorené v AC-MojeStudium. Dokumentácia
  (kap. 2.2.1 a 2.4.2) však uvádza, že biznis logika a zápis do UIS a Workzone sú v mobilnej bráne a moduly
  nekomunikujú priamo s UIS ani Workzone (PRI-002).
- **Kde sú dáta.** Master dát je UIS (DO-Sprava, DO-Tema, DO-ZaznamOOdovzdani, DO-Priloha) a Workzone
  (DO-RezervaciaMiestnosti), Information structure viewpoint. Databáza mobilnej brány je iba pre tickety.
- **Zápisové rozhrania (MF-06).** Zápisové rozhranie UIS ani Workzone model neopisuje. Dokumentácia
  (kap. 3.2 Predpoklady) uvádza, že UIS rozhranie na zápis poskytuje a zápisové rozhranie Workzone treba overiť
  v analýze.
- **Zápis do Workzone (MF-05).** Nemá v bráne pomenovanú aplikačnú funkciu.

## Options
1. **Brána poskytuje služby cez AIF-APIBrany a volá UIS / Workzone cez adaptér.**
   - Moduly v Moje štúdium sú iba klienti, rovnako ako pri tickete (ADR-001).
   - Brána vynucuje pravidlá a dáta neukladá.
   - Adaptér je rozhranie v kóde brány. V testoch a ukážke ho nahrádza testovacia náhrada, produkčný adaptér
     sa doplní po overení rozhraní UIS a Workzone.
2. **Brána dáta drží sama.** Je to jednoduchšie, ale odporuje modelu: vznikla by druhá kópia dát mimo mastera.
3. **Moduly volajú UIS a Workzone priamo.** Odporuje PRI-002 a dokumentácii (kap. 2.4.2).

## Decision
**Možnosť 1.** Rozhodla Anna-Mariia Malesh 2026-12-07 (Q-22: „Adaptér + testovacia náhrada“). Hranicu služieb
(Q-24) a správanie pri chybe (Q-26, Q-27) navrhla AI a potvrdila ich Anna-Mariia Malesh 2026-12-07 pri schválení
specification 0.4.0.

- **Hranica (Q-24).** AC-MobilnaBrana poskytuje AS-ManazmentSprav, AS-Temy, AS-OdovzdanieZadani a
  AS-RezervaciaMiestnosti cez AIF-APIBrany. Klientské moduly ich iba používajú. Analogicky ADR-001 sa nemení model,
  iba sa spresňuje význam väzby Realization.
- **Dáta (QR-008).** Brána neukladá správy, témy, odovzdania ani rezervácie. Číta ich a zapisuje cez adaptéry
  `IntegraciaUIS` (AIF-APIUIS) a `IntegraciaWorkzone`.
- **Nedostupnosť (Q-26, QR-009).** Ak UIS alebo Workzone neodpovie, brána vráti `503` (problem+json), nič
  nezmení a operáciu automaticky neopakuje. Klient môže požiadavku zopakovať.
- **Opakovanie a súbeh (Q-27).**
  - `Idempotency-Key` pri odoslaní správy, odovzdaní a rezervácii brána odovzdá adaptéru. Zápis do mastera je
    idempotentný: rovnaký kľúč s rovnakým obsahom vráti pôvodný záznam, rovnaký kľúč s iným obsahom vráti `409`.
  - Kapacitu témy (BR-012) a obsadenosť miestnosti (BR-022) overuje pri zápise master systém atomicky. Pri súbehu
    platí prvý zápis.

## Consequences
- Contracty API-Spravy, API-Temy, API-Odovzdanie a API-Rezervacie 0.1.0 sú na AIF-APIBrany, rovnako ako API-Tickets.
- Candidate code obsahuje rozhrania adaptérov a testovacie náhrady UIS a Workzone. Produkčné adaptéry nie sú
  súčasťou výrezu.
- **Predpoklad:** idempotentný a atomický zápis do UIS a Workzone treba overiť pri analýze rozhraní (CP-01, CP-07).
  Ak ho master neposkytne, deduplikácia sa presunie do brány a vyžiada si nové ADR.
- Notifikácie o nových správach a o stave rezervácií (D-003, D-009) ostávajú mimo SDD. Sú iba v prototype (Q-21).
