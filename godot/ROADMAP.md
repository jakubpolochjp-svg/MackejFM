# MAČKEJ F-M 2.0 — vývojový cíl
30. 12. 2026: navazujeme na prototyp 12. Neopakujeme hotové části 06–11.
Cílem je souvislý hratelný Frýdek-Místek a Dobrá, skutečné výšky a návaznosti,
živá doprava, věrohodnější exteriéry a stabilní výkon.

| Etapa | Priorita | Kritérium přijetí |
|---|---|---|
| 13 | Průjezdnost, mosty, podjezdy a zotavení | Regresní jízdy, přechod chůze/auto/vlak, bezpečný návrat, kontrola mapy a kolizí. |
| 14 | Terén, silnice, řeka, železnice a rozsah | Souvislé pokrytí v mapě, kontrolované napojení a výšky; přiznané nedokončené okraje. |
| 15 | Budovy, materiály, odlesky, LOD a vegetace | Ověřené zdrojové hashe a mapová ID, žádné duplikáty, funkční materiály i přepínání detailu a fallback. |
| 16 | Doprava, chodci, MHD a vlaky | Křižovatky, bezpečné odstupy a přechody, funkční stanice, řízené limity zátěže. |
| 17 | Herní systémy | Smysluplné místní úkoly, odměny, uložený postup a regresní zkoušky. |
| 18 | Výkon a hratelné vydání | Čistý Windows ZIP import bez exe, ověřený start a hraní, stejné denní/noční pohledy, měření na cílovém PC min. 30 FPS. |

## Zásady vydávání
- Zdrojové commity pouze na godot-development, hratelný projekt pouze godot-hrat.
  Main a development (HTML) neměnit. Průběžný checkpoint každých 15–20 min práce.
- Godot 4.7.2 Compatibility je deklarovaný cílový engine; ověření provedené jinou verzí
  výslovně označit. Headless ověření není render ani fyzické FPS.
- 21:00 Europe/Prague: zkontrolovat změny zdrojové větve Daisy, ověřit manifesty,
  páry, releaseGate, WGS84, SHA a mapová ID. Přenášet jen ověřené novinky,
  nikdy bez kontroly detailu, textury a kolizí. Modelové pracovní studie nejsou certifikované.
- Před vydáním ověřit čistý ZIP (bez cache a EXE), import, vstup do skutečné scény,
  mapu, jízdu, vlak, fallback, LOD, materiály a snímky v použitém rendereru. Pokud
  část QA chybí, zůstává pracovní změna ve zdrojové větvi; poslední hratelné vydání zachovat.

## První blok 13
Prototyp 12 z godot-hrat 4d939792be56649eef18f70e8085b28dbb15330a:
čistý import v Godot 4.8 na Linuxu, headless `--check` prošel:
2 vlakové stanice, 15 jízdních startů, 9 streamovacích bodů,
jízda z centra a drift; skutečný Windows/GPU render ještě nezměřen.
Původní `test_assets` 152 modelů a 31 na náměstí; `test_neighborhood` 734 modelů,
728 náhrad a LOD. Kontrola Windows názvů souborů prošla.
Oprava zotavení: nevracet vůz na vzdálený zastaralý bod (>30m),
vyžadovat podpěrný povrch a volné místo na výšce návratu; test blokovaného,
zastaralého a prázdného návratu, mapy, vlaku a resetu prošel headless.
Nový `tools/test_model_materials.gd` ověřil dekódovanou geometrii, indexy,
UV, materiály, obrázky, mipmapy a LOD všech 886 modelů:
729 texturovaných modelů, 5 609 ploch (4 723 texturovaných, 886 procedurálních/barevných),
3 004 unikátních mapových klíčů, 401 LOD ploch a 3 405 057 trojúhelníků.
Jde o kontrolu dekódovaných dat, ne vizuální potvrzení odlesků ani render.
