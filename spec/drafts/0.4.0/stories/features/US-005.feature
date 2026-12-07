# language: sk
# Stav: proposed (PREPARE_SPEC 0.4.0, 2026-12-07). Pravidlá: Q-23.

Požiadavka: Rezervácia miestnosti
  Ako študent chcem si v aplikácii rezervovať miestnosť vo Workzone a zrušiť svoju rezerváciu.

  @SC-005-01 @R-005 @BR-019 @BR-021
  Scenár: Študent rezervuje voľnú miestnosť
    Pokiaľ miestnosť je v zvolenom čase voľná
    Keď študent rezervuje miestnosť na dve hodiny pre štyri osoby
    Potom rezervácia je potvrdená
    A študent ju vidí medzi svojimi rezerváciami

  @SC-005-02 @R-005 @BR-022
  Scenár: Obsadený čas nemožno rezervovať
    Pokiaľ miestnosť je v zvolenom čase už rezervovaná
    Keď študent rezervuje ten istý čas
    Potom systém rezerváciu neprijme
    A oznámi, že čas je obsadený

  @SC-005-03 @R-005 @BR-021
  Scenár: Viac osôb ako kapacita
    Pokiaľ miestnosť má kapacitu štyri osoby
    Keď študent rezervuje miestnosť pre šesť osôb
    Potom systém rezerváciu neprijme

  @SC-005-04 @R-005 @BR-019
  Scenár: Rezervácia mimo povoleného času alebo dlhšia ako tri hodiny
    Pokiaľ študent je prihlásený v aplikácii
    Keď študent rezervuje miestnosť na štyri hodiny alebo po 20:00
    Potom systém rezerváciu neprijme

  @SC-005-05 @R-005 @BR-020
  Scenár: Rezervácia viac ako päť dní dopredu
    Pokiaľ študent je prihlásený v aplikácii
    Keď študent rezervuje miestnosť o týždeň
    Potom systém rezerváciu neprijme

  @SC-005-06 @R-005 @BR-023
  Scenár: Študent zruší svoju rezerváciu
    Pokiaľ študent má potvrdenú rezerváciu
    Keď ju študent zruší
    Potom rezervácia už nie je medzi jeho rezerváciami
    A čas je opäť voľný

  @SC-005-07 @R-005 @BR-023
  Scenár: Cudziu rezerváciu nemožno zrušiť
    Pokiaľ existuje rezervácia iného študenta
    Keď ju študent chce zrušiť
    Potom systém mu ju nesprístupní
    A rezervácia ostane platná

  @SC-005-08 @R-005 @QR-009
  Scenár: Pri nedostupnom Workzone sa rezervácia nevytvorí
    Pokiaľ Workzone nie je dostupný
    Keď študent rezervuje miestnosť
    Potom systém oznámi, že rezerváciu teraz nemožno vytvoriť
    A rezervácia nevznikne
