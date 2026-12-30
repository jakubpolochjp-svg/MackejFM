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

## Blok 13 / kontrola průjezdnosti a materiálů
- Test 57 mostních kontrolních bodů: žádná chybějící vozovka. Dvě
  fyzikálně projeté nájezdové trasy 487 postupových metrů, největší
  boční odchylka 0,506 m, čtyři kroky bez podlahy na první trase;
  nejde o úplné ověření mostů ani všech silnic.
- Převod dříve zahazoval výslovný režim chování průhlednosti ze zdrojového
  `extraMaterials`. Nový `tools/material_alpha.py` prochází 886 modelů
  a 5 609 jejich povrchů, kontroluje počty a pořadí indexů, identitu
  cíle a SHA buněk. Zapisuje pouze doložená nastavení do
  `world/material_alpha.fm`, bez změny geometrie nebo obrazových textur.
- 16 modelů, 22 povrchů BLEND (11 bez textury, 11 s texturou) má vlastní
  materiál s doloženou opacitou. Neovlivňuje sdílený neprůhledný materiál.
  `tools/test_alpha_materials.gd` ověřuje skutečně nastavené ArrayMesh
  materiály. Zde se nedoplňuje chybějící drsnost, metalicita nebo normálové
  mapy odhadem. Nutná následná vizuální kontrola transparentního skla.

### Původní diagnostika živého provozu (headless, Godot 4.8)

Původní příkaz nastavoval pevné FPS; skutečný fyzikální krok nebyl
explicitně ověřen. Nový test vypisuje PHYSICS_HZ a nastavuje ho sám.
- Nový přepínač `--live-traffic` zapne skutečné pohyby NPC a vlaku
  během fyzikální trasy a testovací řidič reaguje na auto před sebou.
  Dva původní nájezdy `--approaches --live-traffic` prošly 487 m,
  nejvýše 3 NPC auta, 0 kontaktů; na této trase nebylo nutné ustupovat.
- `--traffic-short --live-traffic` je diagnostika tří 250m úseků,
  po pravé straně od původní střednice (1,22 m). Dva úseky dokončeny,
  třetí stojí na bodě 110 před křižovatkou v lokálních souřadnicích
  cca (-90, 9.5, -690). Celkem 602 postupových metrů, až 14 NPC,
  3 308 kroků s omezením rychlosti, **0 kontaktů s NPC**, ale jeden
  nedokončený úsek (test exit 1). Diagnostika ukazuje kolonu vozů,
  které se navzájem blokují. Neoznačovat za průjezdný úsek.
  Cíl dalšího bloku: skutečná přednost na křižovatce a bezpečné
  uvolňování blokace bez přeskakování hráče a bez průjezdu přes vozidla.

### Blok 13 / rezervace průjezdu a skutečný obrys vozidla
- Blokace dvou protijedoucích zatáčejících NPC vznikala na společné
  části jejich budoucích drah. Nyní se po 0,12 s porovnávají vzorkované
  orientované obrysy vozidel po jejich skutečně zakřivené trase, i u
  protisměrných příjezdů. Přednost má bližší konflikt, při shodě pořadí
  vytvoření vozidla (herní pravidlo, nikoli dopravní předpis).
  Stávající kontrola překryvu před pohybem zůstává.
- Vůz hráče je překážkou podle skutečné orientace, ne podle původního
  5,2m kruhu, který zastavoval provoz i ve vedlejším jízdním pruhu.
  Test vedlejšího pruhu projel bez překryvu, stejný pruh zůstal stát
  zhruba 6,68 m před vozidlem. Zvláštní test dvou kolmých tras ověřil
  jejich průjezd křižovatkou bez vzájemného překryvu, 29 vzorků přednosti.
- Diagnostika tří krátkých úseků, která dříve uvázla na bodě 110,
  nyní dokončila všechny tři (738 postupových metrů, až 14 NPC,
  žádný kontakt s NPC). Nový parametr testu `--physics-hz=30` explicitně
  nastavuje fyziku na 30 Hz a výsledek tiskne, aby nebyla pevná FPS
  zaměňována za fyzikální kroky. Test na 30 Hz: 700 kroků omezení
  rychlosti, maximální odchylka 1,16 m, dva kroky mimo podlahu.
  Není to doklad plynulosti rendereru ani průjezdnosti všech tras.
- Provozní kontrola čtyř lokalit a 2 200 kroků: bez překryvu NPC,
  14 aut/13 chodců v plném režimu, 24 typů chodců. Stávající testy
  ovládání, 57 mostních bodů, 886 modelů a jejich materiálů prošly.
- Opakování při výslovně nastavených 60 Hz: také 738 m, 1 349 kroků
  omezení, nula kontaktů, odchylka nejvýše 1,18 m a čtyři kroky
  mimo podlahu. Není zaručena přednost na všech skutečných křižovatkách.
