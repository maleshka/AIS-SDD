# language: sk
# Stav: proposed (PREPARE_SPEC 0.4.0, 2026-12-07). Pravidlá: Q-23.

Požiadavka: Odovzdanie zadania
  Ako študent chcem odovzdať riešenie zadania v aplikácii a mať istotu, že bolo prijaté.

  @SC-004-01 @R-004 @BR-017 @BR-018
  Scenár: Študent odovzdá zadanie
    Pokiaľ miesto odovzdania je otvorené
    Keď študent odovzdá povolený súbor
    Potom odovzdanie je prijaté ako aktuálna verzia
    A študent dostane potvrdenie s číslom

  @SC-004-02 @R-004 @BR-015
  Scenár: Nepovolený typ súboru sa neprijme
    Pokiaľ miesto odovzdania povoľuje iba súbory PDF
    Keď študent odovzdá súbor iného typu
    Potom systém odovzdanie neprijme
    A oznámi, ktoré typy sú povolené

  @SC-004-03 @R-004 @BR-015
  Scenár: Príliš veľký súbor sa neprijme
    Pokiaľ miesto odovzdania má maximálnu veľkosť súboru
    Keď študent odovzdá väčší súbor
    Potom systém odovzdanie neprijme

  @SC-004-04 @R-004 @BR-014
  Scenár: Po termíne sa nedá odovzdať
    Pokiaľ termín miesta odovzdania uplynul
    Keď študent odovzdá súbor
    Potom systém odovzdanie neprijme
    A oznámi, že miesto odovzdania je uzavreté

  @SC-004-05 @R-004 @BR-016
  Scenár: Nová verzia nahradí aktuálnu
    Pokiaľ študent už do miesta odovzdania odovzdal
    Keď študent odovzdá ďalší súbor
    Potom nový súbor je aktuálna verzia
    A predchádzajúca verzia ostane zachovaná

  @SC-004-06 @R-004 @QR-009
  Scenár: Opakované odoslanie nevytvorí ďalšiu verziu
    Pokiaľ študent odovzdal súbor a odoslanie sa zopakovalo
    Keď sa rovnaké odovzdanie odošle znovu ako to isté odoslanie
    Potom v mieste odovzdania je iba jedna verzia
    A študent dostane to isté číslo potvrdenia

  @SC-004-07 @R-004 @QR-009
  Scenár: Pri nedostupnom UIS sa nič neodovzdá
    Pokiaľ UIS nie je dostupný
    Keď študent odovzdá súbor
    Potom systém oznámi, že odovzdanie teraz nemožno prijať
    A v mieste odovzdania nová verzia nie je
