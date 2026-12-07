# language: sk
# Stav: proposed (PREPARE_SPEC 0.4.0, 2026-12-07). Pravidlá: Q-23.

Požiadavka: Prihlásenie na tému
  Ako študent chcem sa prihlásiť na tému bakalárskeho projektu priamo v aplikácii.

  @SC-003-01 @R-003 @BR-011
  Scenár: Študent sa prihlási na voľnú tému
    Pokiaľ téma má voľné miesto a termín prihlasovania neuplynul
    Keď sa študent na tému prihlási
    Potom študent je prihlásený na túto tému
    A obsadenosť témy sa zvýši o jedno miesto

  @SC-003-02 @R-003 @BR-012
  Scenár: Na obsadenú tému sa nemožno prihlásiť
    Pokiaľ téma má obsadené všetky miesta
    Keď sa študent na tému prihlási
    Potom systém prihlásenie neprijme
    A oznámi, že téma je obsadená

  @SC-003-03 @R-003 @BR-011
  Scenár: Študent zmení tému
    Pokiaľ študent je prihlásený na jednu tému
    Keď sa študent prihlási na inú voľnú tému
    Potom študent je prihlásený iba na novú tému
    A miesto na pôvodnej téme sa uvoľní

  @SC-003-04 @R-003 @BR-013
  Scenár: Po termíne sa nemožno prihlásiť
    Pokiaľ termín prihlasovania témy uplynul
    Keď sa študent na tému prihlási
    Potom systém prihlásenie neprijme
    A oznámi, že prihlasovanie je uzavreté

  @SC-003-05 @R-003 @BR-013
  Scenár: Študent sa odhlási z témy
    Pokiaľ študent je prihlásený na tému a termín neuplynul
    Keď sa študent z témy odhlási
    Potom študent nie je prihlásený na žiadnu tému
    A miesto na téme sa uvoľní

  @SC-003-06 @R-003 @BR-012
  Scenár: O posledné miesto rozhodne prvé prihlásenie
    Pokiaľ téma má posledné voľné miesto
    Keď sa na ňu naraz prihlásia dvaja študenti
    Potom prihlásený je iba jeden z nich
    A druhý dostane oznámenie, že téma je obsadená
