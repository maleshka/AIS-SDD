# language: sk
# Stav: approved (Anna-Mariia Malesh, 2026-12-07). Pravidlá: Q-23.

Požiadavka: Písanie a odosielanie správ vyučujúcim
  Ako študent chcem písať správy vyučujúcim a čítať ich odpovede priamo v aplikácii.

  @SC-001-01 @R-001 @BR-008
  Scenár: Študent pošle správu vyučujúcemu
    Pokiaľ študent je prihlásený v aplikácii
    Keď študent pošle vyučujúcemu správu s textom
    Potom správa je uložená v konverzácii s týmto vyučujúcim
    A študent ju vidí medzi správami konverzácie

  @SC-001-02 @R-001 @BR-008
  Scenár: Prázdna správa sa neodošle
    Pokiaľ študent je prihlásený v aplikácii
    Keď študent pošle vyučujúcemu správu bez textu
    Potom systém správu neprijme
    A oznámi, že chýba text

  @SC-001-03 @R-001 @BR-009
  Scenár: Vyučujúci odpovie študentovi
    Pokiaľ študent poslal vyučujúcemu správu
    Keď vyučujúci odpovie v tej istej konverzácii
    Potom študent vidí odpoveď vyučujúceho v konverzácii

  @SC-001-04 @R-001 @BR-009
  Scenár: Študent nemôže písať inému študentovi
    Pokiaľ študent je prihlásený v aplikácii
    Keď študent pošle správu inému študentovi
    Potom systém správu neprijme

  @SC-001-05 @R-001 @QR-009
  Scenár: Opakované odoslanie nevytvorí druhú správu
    Pokiaľ študent poslal správu a odoslanie sa zopakovalo
    Keď sa rovnaká správa odošle znovu ako to isté odoslanie
    Potom v konverzácii je správa iba raz

  @SC-001-06 @R-001 @QR-009
  Scenár: Pri nedostupnom UIS sa správa neodošle
    Pokiaľ UIS nie je dostupný
    Keď študent pošle vyučujúcemu správu
    Potom systém oznámi, že správu teraz nemožno odoslať
    A v konverzácii nová správa nie je

  @SC-001-07 @R-001 @BR-010 @C-001
  Scenár: Vyučujúci nevidí cudziu konverzáciu
    Pokiaľ študent si píše s jedným vyučujúcim
    Keď si iný vyučujúci zobrazí svoje konverzácie
    Potom túto konverzáciu medzi nimi nevidí
