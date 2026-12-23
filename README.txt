MAČKEJ F-M · Windows bez Codespaces

Stáhni ZIP z větve main a zvol Extrahovat vše. V rozbalené složce
otevři Frydek-Mistek.html v aktuálním Chrome nebo Edge. Složka
fm-data musí zůstat vedle hry. Dvojklik na SPUSTIT_HRU.cmd navíc
zkontroluje přítomnost základních souborů.
Kopie v počítači zůstává na stažené verzi. Pro novou verzi rozbal
nový ZIP do vlastní složky. Automatické aktualizace fungují v Codespaces.

MAČKEJ F-M · GitHub Codespaces

Otevři port 8173 (Spustit MAČKEJ F-M) a ulož si jeho soukromou adresu.
Při každém otevření nebo F5 načte spouštěč poslední verzi z main.
V menu vidíš krátký identifikátor sestavení. Pokud aktualizace selže,
zobrazí se upozornění. Bez přístupu k GitHubu může být verze starší.
Rozehranou hru spouštěč sám nerestartuje. Obnov stránku až po uložení.

Nový Codespace spouští server automaticky. V existujícím Codespace
po prvním stažení této verze použij Codespaces: Rebuild Container,
aby spouštěč nabíhal i po restartu. Pro okamžité spuštění stačí
bash dev/play.sh. Lokální změny v pracovním adresáři se nepublikují.
Pro práci na místních souborech používej zvlášť offline verzi níže.

FRÝDEK-MÍSTEK 3D – přenosná offline verze (v6.2)

Spuštění: rozbal celou složku, dvojklik na SPUSTIT_HRU.cmd nebo Frydek-Mistek.html (Chrome / Edge).
První start trvá ~1 minutu (generuje se město). Hra nic nestahuje, vše je v lokálních souborech.
Složku fm-data nepřesouvej od Frydek-Mistek.html.
Výchozí kvalita je „Střední“ (přepínač Grafika v horní liště).
Ovládání: W A S D, E nastoupit/vystoupit, P vzhled zbraně, O optika/tlumič, klávesy 1–4 garáž (Žhavka Primus, Větrovoz Průvan, Bourák Hrom ’69, Motorka).
Architektura a datové soubory: viz ARCHITECTURE.md ve zdrojích (project\Frydek_Mistek_v6\reference).

Změny v6.1: odstraněna stará auta (Basic, Sport, Offroad) a mini pack (sedan, pickup, van); zůstává Škoda Superb, VW Passat, Chevrolet Camaro SS 1969 a policejní Octavia/Kodiaq. Smazána zastávka na Zámeckém náměstí.
Změny v6.2: nové postavy s kostrou a animacemi – Quaternius Universal Base Characters + Universal Animation Library (CC0, quaternius.com). Hráč: klid, chůze, klus, sprint, míření (nahoru/dolů), výstřel, přebíjení, úder pálkou; zbraň drží kost pravé ruky. Chodci: do 55 m plně animovaní, dál předpočítané snímky chůze; oblečení podle barev z polLook. Data: fm-data/people.js (nahrazuje chars.js), generátor: tools/build_people.mjs.

=== v6.3 ===
- Zbylé postavy převedeny na nový kostrový model s animacemi:
  protivníci (kšiltovka / kapuce / bunda), policisté (modrá uniforma, reflexní vesta, policejní čepice),
  hasiči (zásahový oblek s reflexními pruhy, helma), chodci/řidiči po vystoupení z auta (civilní oblečení).
- Oblečení je "domalované" shaderem (volná sada Quaternius má jen holá těla), čepice/helma/kapuce jsou jednoduché doplňky.
- Opraveno: barva kšiltovek protivníků.

=== v6.4 ===
- Ceny v obchodech snížené o 50 %.
- Cheat na peníze: napiš +částka** (např. +20000**).
- Nové zbraně (klávesy 1–9): 3 Revolver, 7 Odstřelovačka (puškohled na PTM, modely AWP / Hunting Rifle),
  8 Raketomet (raketa, výbuch ničí auta a budovy), 9 Granáty (hod obloukem, odraz, výbuch po 2,4 s).
- Zbrojnice (B): vylepšení zbraní ve 3 úrovních (poškození, zásobník, přesnost, rychlé nabíjení),
  doplňky na koupi (Red Dot, EOTech, 2× optika = přiblížení; tlumiče = tichá střelba, méně paniky a policie).
  Klávesa O přepíná jen koupené doplňky. Vylepšení a doplňky se ukládají.
- Animace: vytažení zbraně, přebíjení podle typu (zásobník / revolver / brokovnice po nábojích / raketomet),
  pumpování brokovnice, závěr odstřelovačky, hod granátem; postava přebíjí rychlostí odpovídající zbrani.

=== v6.5 ===
- Skiny zbraní (zdarma, vše odemčeno, klávesa K): Tovární, Lesní maskáč, Pouštní maskáč, Městská digitální,
  Tygří, Karbon, Zlatá, Červená, Modrá. Ukládají se pro každou zbraň zvlášť.
- Doplňky se usazují podle tvaru konkrétní zbraně (optika na horní lištu, tlumič na ústí hlavně),
  optiky mají svítící záměrný bod (Red Dot tečka, EOTech kroužek, 2× kříž).
- Míření přes mířidla v pohledu z první osoby (PTM), houpání zbraně při chůzi, sklopení při sprintu,
  setrvačnost při otáčení, zpětný ráz s náhodným směrem, prohlídka zbraně (klávesa I).
- Detailnější modely revolveru, raketometu a granátu.
- Opraveno: zamrzlé zaměřování ve vrtulníku a u vodního děla hasičské Tatry (myš se po kliknutí zamkla a zaměřovač se nehýbal, bylo nutné mačkat Esc).
- Opraveno: 6 modelů zbraní bylo otočených hlavní dozadu (AK-47, SCAR, MP5, Auto Shotgun, Hunting Rifle, Ruger 22).
- Modely z archivu 94 přeřazeny podle skutečného typu: Model 04 = RPG-7 (raketomet), Model 13 = revolver,
  Model 11 = samopal, 09/10 = brokovnice, 02/03 = odstřelovačky, 01/05–08 = útočné pušky (přepínání klávesou P).
- Míření přes mířidla: hledí se počítá z nejvyššího bodu mezi muškou a hledím, střed podle osy hlavně,
  oko za koncem pažby (pažba už nezasahuje do kamery).
- Policejní vrtulník (4+ hvězdy) jde sestřelit: 450 HP; zasáhnou ho všechny zbraně, kulomet Apache, rakety Apache
  (přibližovací zapalovač 5 m) i raketomet (navádí se, když míříš do 30° od vrtulníku, 2–3 rakety).
  Sestřelený kouří, padá ve spirále a vybuchne na zemi; další přiletí nejdřív za 60 s.
  Pronásleduje i tvůj vrtulník (drží se 6 m nad tebou) a při 5 hvězdách střílí na něj.

v6.6 (Nádražní, Street View 9/2025): detailní fasády (survey_streets.js; generuje tools/gen_streets.mjs) – barvy, okna, šambrány, balkony, dveře, nápis HOTEL RICHTR; zvonky u vchodu č.p. 2324 (jméno Cyril).
v6.7 (Jana Čapka, Street View 9/2025): barvy panelových domů po budovách (STREET_OUTER v survey_streets.js → OUTER_FIX.wall), cihlové domky na severu.
v6.8 (Dobrovského, Novodvorská): Dobrovského – věže č. 726, vila č.p. 3108, nízké budovy (STREET_OUTER); Novodvorská už měla barvy všech 16 domů z dřívější fáze, Street View nic dalšího neukázal. Závěrečný test: bez chyb.
v6.9 (dům po domu, Street View 9/2025): engine fasád rozšířen (okna v přízemí kolem dveří, stříšky a schody u vchodů, lodžie/balkony v barvě, panelové spáry, barevné pruhy, fasády i pro OSM budovy 'OB.<id>'); data: tools/defs/*.mjs → tools/gen_streets.mjs → fm-data/survey_streets.js.
  Nádražní: 14 domů (hotel Richtr = č.p. 1089 s cihlovým sousedem, č.p. 2324 dvoubarevná se zvonky). Jana Čapka: 24 domů (8podl. panely s pruhy a vchody, U Gustlíčka s cedulemi Chance a RE/MAX, výšky opraveny z 4 na 8 podl.).
  Dobrovského: věže č. 726 (13 podl., okrové panely, terakotové pruhy, fasáda dokola), nízké objekty s vraty, vila č.p. 3108.
  Novodvorská: 9 věží (13 podl., ztlumené okrové / žlutozelené / lososové panely, sloupce lodžií přes všechna patra, vchody se stříškou), č.p. 3419, č.p. 667 s reklamou INTERNET/CZnet. Závěrečný test: bez chyb.
v6.13: tabulka „Tady bydlel Cyril“ + zvonky + vchod se stříškou (č.p. 2324, Těšínská); D A S spol. s r.o. (č.p. 2293, cihly, tabule); Restaurace Vlasta (Dobrovského 1947, valbová střecha);
  2. ZŠ (nízké žluté pavilony se zelenými pilastry místo 4podl. bloku); J. Božana (11 domů); Novodvorská – východní úsek (12 paneláků, 8 podl.);
  stromy: v pokrytí ortofota jen stromy z ortofota (OSM a generované stromy podél ulic tam vypuštěny).
v6.14 Slezská (celá, obě strany, Street View 8–9/2025): roh č.p. 1082, č.p. 2292, 3565, nízké obchody 1080/761, HOSTINEC U KŘIVÉHO PSA (1079), č.p. 765, 2544–2545, 2336, 769, pavilon 2011,
  jižní řada paneláků (10 sekcí, 8 podl.: lososová, žlutá, červená se skleněným schodištěm, zelená, modrá, šedá, pruhovaná, s lodžiemi), posilovna, rodinné domy, hala, hostinec a hřbitovní zeď v Nových Dvorech.


Změny v6.15: motorka (model moto_simple_1, obarvená po dílech) zaparkovaná na Zámeckém náměstí vedle Camara, jízdní (garáž klávesa 4). Náklon v zatáčkách, Levý Shift = wheelie na zadním kole, jízdní režimy PgUp/PgDn: ECO 120, STREET 220, RACE 350 km/h. Nový soubor fm-data/moto.js (generuje tools/gen_moto.py).
Změny v6.16: na motorce sedí postava hráče (pozice v kódu MOTO_RIDER), zobrazuje se jen za jízdy.
Změny v6.17: optimalizace – velké světové meshe (terén, vrstvy budov a střech) se dělí na prostorové bloky (~170 m), takže se ořezávají mimo záběr i ve stínové fázi (−20 až −40 % trojúhelníků na snímek, obraz beze změny). Wheelie: vyšší úhel (~54°) a nevypíná se po nárazu.

=== v6.18 ===
- Zaparkovaná auta na ulicích: 90 % odstraněno (1219 → 118), zbylá jsou funkční – E = nastoupit a jet (ukrást), vlastní barva i model.
- Policejní auta: stojí u budovy Policie ČR (Hlavní třída) i ve městě; E = ukrást (hlídka ztrácí auto, hledanost), U = siréna a majáky.
- Hasičské auto: u hasičské stanice (jih, z ≈ 3310), E = „Ukrást hasičské auto“.
- Stíhačka (F-16 styl) na vedlejší koleji u nádraží: F u letadla = nastoupit. Shift plyn (max 900 km/h), Mezerník brzda,
  W zvednout příď (vzlet od ~245 km/h), S sklonit příď, A/D náklon, Q/E směrovka, C kamera zvenčí/kokpit,
  F po přistání a zastavení = vystoupit. Náraz do budovy / tvrdé přistání = zničení (−500 Kč, stroj se vrátí na kolej).
- Opraveno: Q/E (směrovka stíhačky) nereagovaly; zaseknutý sprint při chůzi (ztracené puštění Shiftu se teď synchronizuje).

=== v6.18+ / pracovní změny ===
- Autobus i vlak: C přepíná pohled ze sedadla a volnou kameru kolem vozidla. Tažení myši nebo šipky rozhlížejí/pohybují pohledem, kolečko mění vzdálenost venkovní kamery.
- Přibližně 303 m chybějících kolejí u Dobré: příjezdová spojka, třetí kolej a její pokračování. Viditelné pražce, štěrk a kolejnice sledují stávající trať. Trasa vlaku a jízdní řády beze změny.
- Místek, náměstí Svobody č.p. 1–7: 77 m východní fronty podle fotek. Sedm samostatných fasád, ručně určené výlohy a portály, šest průchozích arkádových vstupů. Rozměry detailů jsou odhady přizpůsobené existujícím mapovým půdorysům. Fotky použité jen jako reference pro 3D geometrii, ne jako textury.
- Reference: Wikimedia Commons, Místek, náměstí Svobody východ; Místek, náměstí Svobody 3; Frýdek-Místek náměstí Svobody (září 2026); adresní kategorie Náměstí Svobody 1–7 (Místek).
- Farní náměstí u sv. Jakuba: nové napojení žulové dlažby z náměstí Svobody, pás světlých kamenů a historická lampa. Dům U Císaře dostal i přibližně 23 m bočního průčelí s okny a římsami směrem ke kostelu. Půdorysy a pěší trasa z dat hry; vzhled z uživatelského panoramatu Google Maps u sv. Jakuba (květen 2018) a fotek Wikimedia Commons. Panoramatické snímky nejsou součástí herních dat.
- Náměstí Svobody, severní řada směrem k J. V. Sládka: čtyři samostatná průčelí v délce přibližně 45 m. Výlohy, markýza, kruhové větrací otvory, dekorativní pás a členění oken podle snímku ze září 2026 a staršího snímku severní strany (Wikimedia Commons). Obchody jsou uzavřené výlohy, existující průchody nebyly změněny. Fotografie nejsou součástí herních dat.
- J. V. Sládka u náměstí Svobody: čtyři fasády se západním podloubím a rohový dům naproti (přibližně 55 m průčelí celkem). Tvar portálů, barvy a okna podle snímku Palickap z prosince 2022; členěná klenba podél existující OSM pěší osy podle interiérové fotografie Daniela Baránka ze srpna 2008 (Wikimedia Commons). Osmi otevřenými portály lze vstoupit do podloubí, bez průchodu přes pilíře. Fotografie nebyly použity jako textury.
- Stará cesta: kamenné povrchy od náměstí Svobody po vstup do Malého náměstí podle mapových pěších tras, včetně krátké odbočky na Malém náměstí. U obchodního domu Maryčka (Stará cesta 91) dvě nová průčelí, zploštěná výška, modrý pás, členěná horní okna a zapuštěné vstupy. Podklady: veřejná galerie U Albertu (snímek bez uvedeného stáří) a městský zpravodaj 12/2004 k obnově dlažby. Barvy a výšky jsou vizuální odhad; fotky nejsou herní textury. Podchod ani navigace vozidel se v této úpravě nemění.
- Malé náměstí: dlažba ve dvou dalších větvích náměstí a na pěším přístupu ke schodišti. Dům č.p. 98 má nové výlohy, hnědé rámy, nárožní vstup, dvojici oblých balkonů a nízkou nárožní věžičku podle fotografie Orange Optik (duben 2025). Půdorysy a vedení chodníků jsou z mapových dat hry, rozměry detailů vizuální odhad. Podchod u Maryčky ve hře tato změna nezpřístupňuje.
- Antonínovo náměstí: pěší napojení z Malého náměstí po stávajících mapových trasách, žulové kostky, odvodňovací pás, lavička a historická lampa. Nová uliční průčelí č.p. 60–62, včetně hostince U Antoníčka s tmavými mřížemi a členěnou římsou. Podklady: veřejná fotografie hostince na Firmy.cz (stáří neuvedeno) a zpráva města o obnově historického jádra; detaily sousedních fasád mimo viditelný záběr jsou odhad. Stávající půdorysy, střechy a doprava beze změny.
- Spojka mezi Farním a Antonínovým náměstím: kamenné schody s podestou v trase mapového schodiště, chodník u horního konce a vydlážděná souběžná rampa. Dům č.p. 57 má světlé průčelí, tmavá okna s mřížemi a cihlově červenou linku podle veřejné fotografie Fotocentra Šlachta. Směr spojky doložen popisem bývalého místeckého náhonu; počty a rozměry stupňů jsou odhadem přizpůsobeným hernímu terénu. Výšková mapa, ovládání chůze a doprava se nemění.
- Pivovarská a bývalá sladovna č.p. 102: pěší dlažba mezi Antonínovým náměstím, Pivovarskou a objektem tržnice. Sladovna má světlý západní štít, tři výrazná horní okna a sedlovou střechu s taškami, podle snímků z března 2010 (Hrady.cz, Jan P. Štěpánek). Zachován stávající půdorys a kolize budovy; interiér a historické stánky nejsou přidané. Plochu bývalého tržiště zvanou Pivovarská dnes návštěvnická mapa uvádí jako parkoviště.
- Antonínovo náměstí 92, místecká pošta: světlé přízemí, modrá vrata zásobovacího průjezdu, žlutý pás u vstupu, schůdky a postranní rampa, navazující výlohy a část s vysokými okny. Podle fotografie pobočky a galerie vlastníka MEI (červen 2025), bez použití fotografií jako textur. Pěší dlažba podél budovy navazuje na Farní náměstí; průjezd je v modelu zavřený jako na fotografii. Rozměry detailů jsou odhady.

=== v6.18 / Místek 13 – sjednocení povrchů ===
- Jeden souvislý plán povrchů na obou částech herního terénu. Náměstí Svobody má větší šedé žulové desky, menší kostky kolem průčelí a pásy u podloubí. Chodníky plynule navazují na J. V. Sládka, Farní náměstí, Starou cestu, Malé a Antonínovo náměstí, kolem pošty a Pivovarské ke sladovně.
- Vozovky zůstávají odlišené od pěších ploch: asfalt na Hlavní třídě a Pivovarské, kamenné kostky tam, kde je uvádí mapový podklad. Výjezdy, chodníkové hrany, travnaté pásy a zeleň navazují na stávající geometrii. Trávníky vycházejí z ortofoto klasifikace; materiály jsou procedurální, fotografie nejsou součástí herních textur.
- Podklady: VisitFM, Noc kostelů, městský zpravodaj 10/2002 (Farní), městská zpráva k obnově Staré cesty a Antonínova i Malého náměstí, fotografie provozoven a pošty. Šířky pěších ploch mimo přesnější půdorysy jsou přibližné.
- Bez změn jízdních řádů, tras a výšek silnic. Schody i podesta mezi Farním a Antonínovým zůstávají samostatný 3D model. Podchod u Maryčky se touto verzí neotevírá.

=== v6.18 / Místek 14 – opravy po vizuální kontrole ===
- Kostel sv. Jakuba: odstraněna černá plocha přesahující půdorys. Střecha sleduje skutečný obrys lodi, přístaveb a zakulaceného závěru. Foto podklad: Wikimedia Commons, snímky Harolda z 6. 7. 2016.
- Podloubí: klenby a stropy končí v půdorysu, odstraněné přebytečné stropní pásy a druhé dekorativní stěny. Historické průchody zůstávají průchozí.
- Farní 57: stejná světlá omítka, červený pás a výšky na všech stranách. Antonínovo: odstraněny duplicitní budovy u č.p. 58 a 59, upraveny domy u Antoníčka a kancelářský blok MEI podle fotografie.
- Spojka od pošty: snížené nástupiště, osm pochozích stupňů v mapované trase a navazující podesty. Převýšení 1,28 m je odhad z fotografie, ne geodetické měření. Souběžná pěší trasa zůstává.
- Zásobovací průjezd pošty: silné stavební ostění, plné stěny, strop a modrá dvoukřídlá brána podle galerie vlastníka z června 2025. Uzavřená brána nepřekáží na chodníku.
- Sjednocená dlažba u budov a jemnější spáry zblízka. Odstraněné překrývající se ploché pásy jen tam, kde podklad kreslí stejnou cestu. Jízdní řády, provoz a ovládání kamer beze změny.
- Dodatečná kontrola aktuálním ortofotem ČÚZK (snímkování 2024–2025): obrys střechy sv. Jakuba, červená krytina Farní 57, zaoblený teplý pás dlažby s linkami na náměstí Svobody a plynulý kamenný povrch u kostela. Ortofoto se do hry nekopíruje, slouží pouze jako předloha.

=== v6.18 / Místek 15 – podloubí, povrchy a sprint ===
- Podloubí J. V. Sládka: osm jednotlivých kleneb ve čtyřech navazujících průčelích. Klenby začínají za skutečným lícem otvoru, navazují na pilíře a zadní zeď a drží se půdorysů. Podloubí má souvislou kamennou dlažbu, bez druhého stropu nad stejným úsekem. Kolize respektují pilíře, průchozí prostor za nimi a zavřenou zadní zeď.
- Ověření aktuálního vzhledu: fotografie Vojtasekd ze 17. 9. 2026 (Wikimedia Commons, CC BY 4.0), snímek pobočky TIC č.p. 6 po rekonstrukci z října 2024 a záběry reportáží POLAR z února 2024 a listopadu 2026. Street View nabídlo na prověřených průjezdech duben 2019, mimo požadované období; Mapy.com nešlo v prohlížeči vykreslit. Vnitřní hloubky a výšky neviditelné na novějších snímcích jsou modelové odhady podle průběhu kryté pěší trasy, ne měření.
- Stará cesta, Malé náměstí u Maryčky, Antonínovo a Pivovarská: dlažba a asfalt rozlišeny podle funkce a ortofota ČÚZK 2024–2025; sjednocené plochy bez mezer podél cest, doplněné travnaté pásy, ostrůvky a hrany zpevněných ploch. Jízdní řády a trasy dopravy zůstaly stejné.
- Chůze a sprint: samostatný časový krok pro pěší. Kratší propady snímkové frekvence ani pohyb myši při stisku Shiftu už nezkracují uběhnutou vzdálenost; kroky se řídí skutečnou rychlostí. Maximální rychlost a detekce kolizí beze změny.
- Při kontrole průchodu odstraněny příčné stavební stěny z kryté pěší trasy jen v místech skutečného křížení na hranicích staveb; zůstaly klenuté portály, plné pilíře a zadní zeď.

=== v6.18 / Místek 16 – pokračování podloubí, severní domy a schody ===
- Podloubí na západní straně náměstí Svobody pokračuje směrem k Tržní. Původních osm oblouků zůstalo; přibylo dvanáct klenutých otvorů a tři hranatá pole u modernějšího vstupu. Nové části mají samostatné klenby, plné pilíře a zadní stěny, tmavé kamenné desky pod podloubím a skutečný pěší průchod mezi domy. Tvar podle dodaných panoramat Mapy.com / Cyclomedia z 4. 10. 2023 a půdorysů; hloubky nejsou samostatně geodeticky zaměřené.
- Pět severních průčelí na náměstí dostalo rozdílné výlohy, šambrány, římsy, lizény, oválná okna a střešní siluety podle dodaného pohledu a fotografie Vojtasekd ze září 2026.
- Mezi Farním a Antonínovým náměstím je podle dodaného panoramatu široké přímé schodiště z kostek a vedle něj souběžná rampa. Dlažba navazuje na původní terén bez samostatných světlých plošin, doplněny černé zábradlí, sloupky a zeleň u pošty. Herní výšky odpovídají vykresleným stupňům, jízdní řády a vozovky se neměnily.

=== v6.18 / Frýdek 17 – Zámecké náměstí a nejbližší okolí ===
- Náměstí: jemnější oblouková žulová dlažba, odlišná drobná mozaika na pěších pásech, zelenější kostky kolem kašny. Napojení na Zámeckou, Hlubokou, Řeznickou a Radniční; kamenné desky mezi existujícími zelenými pásy před zámeckou branou, pěší pás také u kostela.
- Kašna sv. Floriána respektuje původní půdorys a kolizní prostor. Nový profil kamenné nádrže, římsy, podstavec, menší výtoky a tmavá litinová postava. Upravené lucerny mají kovové členění skla a větvené sloupky tam, kde už byly vícehlavé.
- Na pěti severních průčelích přibyly modelované parapety, ostění a římsy. Budovy zůstaly ve stejných půdorysech a výškách; fasády, ke kterým nebyl kvalitní pohled, nejsou plošně přebarvené. Podoba zámku, kostela, výškový profil i kolize ulic, Místek a jízdní řády beze změny.
- Podklady: veřejné ortofoto ČÚZK, snímkování 2024–2025; Radio 90, fotoreportáž z března 2024 (dlažba, kašna, průčelí, lucerny); Český rozhlas Ostrava, reportáž z 6. 3. 2025 (předprostor zámku). Fotografie nejsou součástí herních textur; rozměry detailů jsou modelové odhady.

=== v6.18 / Frýdek 18 – okolí Zámeckého náměstí a Na Půstkách ===
- Návaznost žulových kostek a pěších pásů od Zámeckého náměstí do Hluboké a Zámecké; pěší linie Řeznické, Farní, Radniční a u kostela sv. Jana Křtitele podle ortofota. Na Farní a Na Blatnici zůstává původní povrch vozovky. Doplněné drobné zelené plochy jsou omezené na ověřené ostrůvky a okolí nové stavby.
- Mezi Na Půstkách a Na Blatnici je nové vybudované parkoviště a parčík z roku 2026: dvě výškové úrovně, široké nájezdy na koncích, 16 horních a 17 dolních stání, otevřená pergola, opěrná zeď, stromky, lavičky, nízké zahradní zídky, kontejnery a motiv prosklené studny směrem k Dolní. Dvě sousední fasády směrem k parku byly doladěny podle fotografií; hmoty domů a kostela zůstaly.
- Podklady: ortofoto ČÚZK 2024–2025, fotografie města z 9. 9. 2026 v článku z 21. 9. 2026 a výkresy SO01/SO02 (veřejná zakázka P25V00000086). Délka pergoly a dělení stání vycházejí z projektu; výšky napojení a osazení v herním terénu jsou přibližné a přizpůsobené hře. Snímky ve hře nejsou použité jako textury.
- Původní síť ulic, doprava, jízdní řády a Místek se nemění. Lokální výšková úprava je pouze u stavby Na Půstkách; výšky jízdy a chůze odpovídají vykresleným terasám a nájezdům a průchod zdí a zábradlím blokují kolize. Stání jsou použitelná ruční jízdou, nevznikla nová trasa autobusů ani parkovací automatika.

=== v6.18 / Místek 19 – jižní strana náměstí Svobody ===
- Podle Kubova srovnávacího pohledu upraveno pět sousedních průčelí v jižní řadě: nižší zelený dům, okrový č.p. 14, šedý, světlý a terakotový. Odlišeny výšky, střechy, parapety, šambrány, slepé oblouky a výlohy. Skutečné podloubí u č.p. 14 má dva oblouky, za nimi navazující krytý prostor a pevnou zadní i boční stěnu. Tmavý portál sousedního domu není vydáván za nový veřejný průchod.
- Na potvrzený půdorys z ortofota doplněn barokní mariánský sloup vysoký přibližně osm metrů: odstupňovaný podstavec, pískovcový dřík a stylizovaná postava. Není to fotografie ani sken. Přidána kolize soklu. Čtyři dřívější jednoduché lampy na náměstí dostaly černá větvená ramena a lucerny.
- Teplý pás dlažby má vějířové drobné kostky a čitelnější narůžovělé spáry podle reference, při stejném obrysu z ortofota ČÚZK 2024–2025. Návaznost je součástí společné povrchové mapy, nikoli nová plošina nad terénem.
- Podklady: Kubův srovnávací pohled, ortofoto ČÚZK 2024–2025 a identifikace u Atlasu české architektury (záznamy 29434, 29599 a 29985). Frýdek 18, dříve opravené západní podloubí, schody u pošty a jízdní řády beze změny.
- Východní strana: u č.p. 3 jsou nyní dva přesně rozlišené oblouky místo jednoho, u rohového č.p. 7 je pod oběma oblouky skutečný společný krytý prostor s výlohami řeznictví Krásno. Pilíře, zadní stěny a ostění mají kolize; bezpečně průchozí prostor není rozšířen do obchodních interiérů. Č.p. 4 má sjednocenou světlejší fasádu podle fotky ze září 2026. Bývalý Army Shop v č.p. 3 není označen jako fungující provozovna: podle vlastníka zavřel 26. 5. 2026, nová cedule není ověřená.
- Východní detaily ověřeny na snímku Vojtasekd ze 17. 9. 2026 a v reportáži POLAR z 11. 11. 2026, počet oblouků potvrzený také záznamy Atlasu české architektury 29378 a 29367. Umístění řeznictví potvrzuje seznam poboček MP Krásno. Rozměry a hloubka podloubí jsou přibližné, modelované z fotek a půdorysů. Nepoužívají se fotografie jako herní textury.

=== v6.18 / 20 – průčelí, cedule a auta ===
- Náměstí Svobody: čtyři dřevěné obloukové výplně informačního centra podle fotografie po rekonstrukci z roku 2024, včetně polepu na skle, zelené výstrče a zábradlí. Výlohy Krásna, HUDY, cukrárny Marek a dalších ověřených provozoven mají individuální nápisy namísto univerzálních bílých tabulí. Existující podloubí a jeho kolize zůstaly.
- Zámecké náměstí: opravené umístění dvou nápisů Hotelu Korek a Lu Cafe na č.p. 1260, se světlou omítkou, dřevěnými oblouky, jednotlivými písmeny a kulatým polepem. Severní řada č.p. 43–45 má doplněné větrací otvory pod střechou, členěná průčelí a upravené nápisy; východní strana má nápisy BENU a Hotel Maxim přímo na fasádě. Na č.p. 1263 odstraněn neaktuální nápis Vulcano; neověřenou náhradní grafiku hra nevkládá. Hradby, dlažba a hotové napojení ulic se nemění.
- Nápisy jsou kreslené podle podkladů; fotografie nejsou herní textury. Originální grafiky Krásno, HUDY, informačního centra a cukrárny Marek jsou vložené lokálně z webů provozovatelů. Podklady pro geometrii: oficiální fotografie města (TIC 2024, Korek a Lu Cafe prosinec 2025, sever Frýdku červenec 2026), snímek náměstí Svobody ze září 2026 a starší uživatelské srovnání z roku 2023 jen tam, kde chybí použitelný novější pohled.
- Škoda Superb a VW Passat B8: individuálně modelované kryty zrcátek, zapuštěné sklo a tenké nesvítící proužky směrovek podle snímků výrobců. Úprava je pouze vizuální. Jízdní vlastnosti, jízdní řády a kamery beze změny.

=== v6.18 / 21 – policejní Octavia a Kodiaq ===
- Vozy u stanice na Hlavní třídě se už nestaví jen podle volného středu auta. Hra kontroluje celý půdorys, pěší přístup, vzájemný odstup a volný rozjezd obou aut. Kolize ostatních aut a staveb zůstávají zapnuté.
- Octavia Combi a Kodiaq používají vlastní rozměry karoserie, rozvor a rozchod kol namísto Passatu. Označení auta v HUD odpovídá modelu. Po resetu se vozy vrací na svá místa u stanice, nikoli do hráčovy garáže.
- Každý model má jednu nízkou členěnou světelnou rampu s vlastní šířkou a usazením. U Kodiaqu odstraněno překrytí dvou ramp. Doplněn znak na kapotu Octavie zblízka a lépe čitelný zadní nápis POLICIE na obou modelech. Ovládání majáků zůstává stejné.
- Vizuální podklady: publikovaná flotila Kodiaq na Škoda Storyboard (2023) a fotografie Policie ČR v Drugs & Forensics (2024). Fotografie nejsou součástí herních textur.

=== v6.18 / 22 – 3D karoserie a barvy policejních aut ===
- Octavia IV Combi před faceliftem má přepracovaný skutečný obrys přední a zadní části, šířkový profil karoserie, užší prosklení směrem ke střeše a modelované přední svítilny s dvojitým světlovodem na vyšších úrovních detailu. Upravené jsou modrožluté bloky na bocích i zadní výstražný pás.
- Kodiaq I facelift má vyšší a plošší čelo, delší horní linii kapoty, výraznější zadní partie SUV, tvarovaná ramena boků, plastové prahy přisazené ke karoserii, prostorově modelovanou šestiúhelníkovou masku a odlišně zúžené prosklení. Překrývající se boční značení bylo nahrazeno jediným grafickým pásem ve všech úrovních detailu.
- Obě auta dostala vlastní stříbrný odstín. Tvary vycházejí z rozměrových a fotografických podkladů Škody pro danou generaci, barvy a polep ze snímků českých policejních vozů. Fotografie nejsou součástí herních textur a nápisy nejsou kopií konkrétního vozidla.
- Rozvor, základní rozměry kolizí, brzdy, řízení, parkování u stanice, jízdní řády a mapa beze změny.

=== v6.18 / 23 – čitelnější siluety policejních aut ===
- Octavia IV Combi má plynulejší obrys kapoty, čitelnější přední nárazník a souvislejší linii bočních oken ke střeše a zadnímu sloupku. U Kodiaqu I facelift byla narovnána zadní část střechy a zpřesněno zakončení zádě; hlavní maska, vysoká karoserie a plastové prahy zůstávají rozpoznatelné.
- U obou aut ubrány nadbytečné vrstvy a drobné díly: stožárky antén, přídavné modulky a zářivé proužky, vysoké příčky rámu Kodiaqu, vystouplé podběhy a duplikované nápisy Octavie. Střešní světelná rampa má jen jeden kryt a dvě čočky; ovládání a signalizace zůstávají funkční.
- Policejní zbarvení i rozlišovací znaky modelů zůstaly. Upravena je jen grafika, ne fyzika, kolize, parkování, jízdní řády ani mapa.

=== v6.18 / 24 – zkušební import Kodiaqu ===
- Jeden policejní Kodiaq u stanice na Hlavní třídě má novou 3D karoserii ze souboru dodaného Kubou. Jde o Kodiaq TSI 330 z roku 2022 (čínská varianta), přestylovaný pro hru, nikoli přesný model české flotily. Ostatní vozy i původní model zůstaly.
- Pro hru zachován zjednodušený exteriér (49 386 trojúhelníků z původních přibližně 336 000), prosklení je neprůhledné. Původní interiér a kola nejsou dovnitř importované. Používají se stávající otáčivá kola, stávající parkování, kolize a jízdní vlastnosti. Lak, polep a materiály jsou vytvořené pro tento herní test.
- Zdroj: 2022 Skoda Kodiaq TSI 330, autor 007 (tangwang920), https://sketchfab.com/3d-models/2022-skoda-kodiaq-tsi-330-552f742607924f58a7b64fbc4a5a1744 . Licence CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . Změny: odstraněny vnitřní a kolové díly, zjednodušena síť, změněny barvy a polep, upraveno měřítko pro stávající herní vozidlo.

=== v6.18 / 25 – pěší úsek U Staré pošty ===
- Podle ortofota ČÚZK (produkt 2024–2025, východní část snímkovaná 2024) a stávajících pěších os jsou na jižním úseku U Staré pošty doplněny souvislé úzké pásy dlažby a jejich odlišené hrany. Rozšíření končí před severní křižovatkou a nezasahuje do jízdních pruhů; řeší přibližně 110 m ulice před dalším pokračováním k 8. pěšího pluku.
- Světlá rozšířená plocha u odbočky na Farní odpovídá půdorysu z ortofota a městskému mapovému podkladu z roku 2026. Tři malé výsadby jsou pouze v povrchové mapě, existující koruny se neduplikují. Stavby, parkování, ulice a jejich značení, terénní výšky, průchody i auta z v24 zůstaly.
- Podklady: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R a příloha 23 městského tržního řádu https://www.frydekmistek.cz/wp-content/uploads/2026/09/narizeni-mesta-kterym-se-vydava-trzni-rad.pdf#page=29 . Ortofoto slouží pouze k porovnání a ručnímu kreslení obrysů, ve hře není vložené.

=== v6.18 / 26 – severní napojení U Staré pošty ===
- Podle ortofota ČÚZK (východní část, 2024) a mapovaných pěších os navazují chodníky severního úseku U Staré pošty na dlažbu verze 25 a na chodníky u 8. pěšího pluku. Parkovací vjezdy a značení zůstaly beze změny.
- Na krátké spojce jsou zakreslené dva travnaté ostrovy; východní ostrov je rozdělen stávajícím chodníkem. Obrysy jsou ručně překreslené, bez vloženého ortofota, nových kolizí nebo úprav jízdních tras.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 27 – východní část parkoviště 8. pěšího pluku ===
- Podle ortofota ČÚZK z roku 2024 jsou odlišené povrchy stání mezi souběžnými vozovkami a pěší průchod mezi řadami stání. Chodníky vedou po obou stranách a nechávají volný vjezd směrem k U Staré pošty.
- Podél severního chodníku a u jižního nájezdu jsou doplněny čtyři viditelné travnaté plochy. Parkovací kapacita, značení, průjezdy a skutečné terénní výšky se neměnily.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 29 – napojení u Malého Koloredova ===
- Podle ortofota ČÚZK z roku 2024 navazují chodníky u křižovatky Malého Koloredova na pěší pás parkoviště 8. pěšího pluku. Doplněné travnaté ostrůvky a jihovýchodní nároží jsou povrchové detaily.
- Přechody, schody, jízdní pruhy a kolize zůstaly beze změny. Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 30 – parkovací pás a vjezd do Pivovarské ===
- Podle ortofota ČÚZK z roku 2024 navazuje východní pás stání a pěší hrana 8. pěšího pluku na Malý Koloredov. Doplněna je dlažba u vjezdu a tři travnaté ostrůvky.
- Kapacita parkování, značení, průjezd do Pivovarské, terén i kolize se nemění. Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 31 – konec parkovacího pásu 8. pěšího pluku ===
- Podle ortofota ČÚZK z roku 2024 na novou plochu u Pivovarské navazuje zúžení parkovacího pásu, chodníky a dva malé trávníky u východního přechodu. Samotný přechod, silnice a jízdní vlastnosti zůstaly stejné.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 32 – východní výjezd od 8. pěšího pluku ===
- Podle ortofota ČÚZK z roku 2024 doplněny čtyři travnaté ostrůvky a navazující pěší povrchy u východního výjezdu. Stávající přechody, silniční geometrie, světla a kolize se nemění.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 33 – severní úsek Pivovarské ===
- Podle ortofota ČÚZK z roku 2024 je doplněna světlá souvislá plocha Pivovarské, pás dlažby podél průchodu a dva skutečné pásy zeleně u budovy. Herní parkovací vjezdy, objekty a povolené směry jízdy se nemění.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 34 – MAČKEJ F-M ===
- Menu i titulek stránky používají nový název MAČKEJ F-M. Úvod popisuje bezplatnou hru tvořenou pro zábavu a upozorňuje na odchylky od skutečnosti. Herní funkce ani zdrojové licence se nemění.

=== v6.18 / 35 – pěší propojení Pivovarské a Antonínova náměstí ===
- Podle ortofota ČÚZK z roku 2024 je doplněna návaznost světlé dlažby u bývalé sladovny, od severního úseku Pivovarské po pěší odbočku na Antonínovo náměstí. Průchod, výšková geometrie, parkování a stavby jsou původní.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 36 – západní větev 8. pěšího pluku ===
- Podle ortofota ČÚZK z roku 2024 jsou doplněny povrchy západních stání, pěší pás mezi řadami, chodník u zástavby a dva ostrůvky u přechodu. Samotné přechody, stání a silniční geometrie se nemění.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 37 – západní konec parkovacího pásu směrem k Dvořákově ===
- Podle ortofota ČÚZK z roku 2024 navazuje dlažba u západní řady stání na předchozí úsek. Doplněny jsou pěší okraje a dva malé zelené ostrůvky. Přechody, funkční parkovací místa, terénní výšky a jízdní pruhy zůstaly.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 38 – pěší napojení u J. V. Sládka ===
- Podle ortofota ČÚZK z roku 2024 byly doplněny souvislé pěší povrchy u západního napojení ulice 8. pěšího pluku na Dvořákovu a J. V. Sládka, včetně tří travnatých ostrovů. Stávající přechody, doprava a výšková geometrie zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 39 – pěší napojení na Ostravskou ===
- Podle ortofota ČÚZK z roku 2024 mají trávník a výsadba u Ostravské přesnější obrys. Navazuje dlažba podél J. V. Sládka a chodníků k přechodu. Samotné přechody, doprava a výšková geometrie zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 40 – chodník na Ostravské jižně od přechodu ===
- Podle ortofota ČÚZK z roku 2024 je doplněn souvislý západní chodník, odbočka k Boženy Němcové a pásy zeleně u východního parkoviště. Poloha chodníku sleduje skutečný průběh a mapovanou pěší osu. Přechody, doprava a vjezdy nejsou upraveny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 41 – pěší spojky k domům na Ostravské ===
- Podle ortofota ČÚZK z roku 2024 je doplněna návaznost západního chodníku, čtyři odbočky k obytným domům a tři travnaté pásy mezi nimi. Trasy, vjezdy, terénní geometrie a stávající stromy jsou zachovány.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 42 – souvislé úpravy koridoru Ostravské ===
- Podle ortofota ČÚZK z roku 2024 je doplněna pěší návaznost na obou stranách Ostravské: východní chodník a povrchy stání od J. V. Sládka k okolí přechodu, západní chodník a pěší odbočky k domům, celkem čtyři travnaté plochy.
- Samotné přechody, průchody budovami, vozovka, parkovací místa a terénní geometrie zůstaly beze změny. Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 43 – okolí Myší díry a napojení k Československé armády ===
- Podle ortofota ČÚZK z roku 2024 jsou doplněny pěší povrchy u přechodu směrem k Myší díře a protější chodníky u Československé armády včetně navazujících travnatých ploch. Dlážděný povrch na Ostravské potvrzuje město v červenci 2026.
- Krytý průchod, schody, přechod a vozovka zůstaly beze změny. Podklady: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R a https://www.frydekmistek.cz/leto-ve-meste-frydek-mistek-rozzarily-slunecnice-i-muskaty-opravily-se-i-dalsi-chodniky/ .

=== v6.18 / 44 – Ostravská směrem k Hlavní třídě ===
- Podle ortofota ČÚZK z roku 2024 navazuje zpevněný pás na obou stranách jižního úseku Ostravské, spolu se čtyřmi částmi zeleně. Dlažba navazuje na potvrzenou obnovu města z roku 2026. Úpravy končí před vlastní křižovatkou; podchody, schody, zastávky, jízdní pruhy a přechody se nemění.
- Podklady: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R a https://www.frydekmistek.cz/leto-ve-meste-frydek-mistek-rozzarily-slunecnice-i-muskaty-opravily-se-i-dalsi-chodniky/ .

=== v6.18 / 45 – Tržní a předprostor Křížového podchodu ===
- Podle ortofota ČÚZK z roku 2024 a městského parcelního podkladu z roku 2026 jsou doplněny povrchy otevřeného dvorku, pěší spojky k Tržní, a zelený pás na severní straně. Podzemní chodby, schody, provoz a výšková geometrie zůstaly beze změny.
- Podklady: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R a https://www.frydekmistek.cz/wp-content/uploads/2026/09/narizeni-mesta-kterym-se-vydava-trzni-rad.pdf#page=31 .

=== v6.18 / 46 – povrchové pěší napojení u Hlavní a Ostravské ===
- Podle ortofota ČÚZK z roku 2024 navazuje jihozápadní chodník z Ostravské na pěší okolí nástupu ke Křížovému podchodu. Doplněny jsou části trávníku a krátké pěší napojení na protější straně. Objekty nástupů, schodiště, chodby pod zemí a vrstvy silničního provozu se nemění.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 47 – navazující chodníky u Janáčkovy a Frýdlantské ===
- Podle ortofota ČÚZK z roku 2024 je doplněna dlažba podél tří navazujících chodníků na jihozápadě křižovatky a pěší povrchy u Frýdlantské. Doplněny jsou i viditelné travnaté pásy. Stávající provoz, podchody a nadzemní vstupy zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 48 – východní lem Tržní u Štursovy ===
- Podle ortofota ČÚZK z roku 2024 navazuje východní část tržního prostoru na stávající pěší trasy u Štursovy. Doplněna je dlažba podél dvou pěších os, krátká zpevněná plocha a dvě travnaté výseče směrem k Hlavní. Stávající stavby, výšky a parkovací provoz zůstaly.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 49 – pěší spojky Štursovy a Malého náměstí ===
- Podle ortofota ČÚZK z roku 2024 je doplněna dlažba spojky Štursovy směrem ke Staré cestě, plocha před východním výstupem u Malého náměstí a dva zelené okraje. Vjezdy, výšková geometrie, rampa a podchod zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 50 – chodníky na Palackého a napojení u Politických obětí ===
- Podle ortofota ČÚZK z roku 2024 je doplněna dlažba podél obou stran Palackého, krátká spojka u Politických obětí a povrchy malého sousedního dvora. Nemění se jízdní pruhy, stání, vjezdy, objekty ani výšková geometrie.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 51 – Politických obětí a východní část Palackého ===
- Podle ortofota ČÚZK z roku 2024 je doplněna dlažba podél tří navazujících chodníků v ulici Politických obětí a u křižovatky s Palackého. Na Palackého jsou doplněny povrchy chodníků, lem stání a pásy zeleně až k ulici Svatopluka Čecha. Stávající vjezdy, funkční stání, křižovatka a přechody zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 52 – okolí Svatopluka Čecha ===
- Podle ortofota ČÚZK z roku 2024 jsou doplněny povrchy viditelných pěších spojek od Palackého, malého pásu stání a dvou travnatých okrajů. Pěší trasy stíněné hustou zelení nebyly vymýšleny. Přechody, doprava, parkovací místa, budovy a výšková geometrie zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 53 – severní Politických obětí a Třebízského ===
- Podle ortofota ČÚZK z roku 2024 je doplněna dlažba u přechodu na Třebízského, návaznost chodníků a pěší okraj parkoviště. Povrchy u stávajících stání a malá zeleň jsou odlišené, ale nepřidávají se stání ani změny dopravy, řízení provozu nebo zastávek.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 54 – parkové spojky u Třebízského ===
- Podle ortofota ČÚZK z roku 2024 jsou doplněny povrchy dvou pěších cest, zpevněné rozšíření u napojení a obrysy sousedních trávníků. Nepřidává se stavba ani stavební úpravy rozpracované na referenčním snímku. Přechody, provoz a výšková geometrie zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 55 – parkové cesty a cyklostezka u Hlavní třídy ===
- Podle ortofota ČÚZK z roku 2024 navazují asfaltové spojky od Třebízského dál do parku. Podél Hlavní třídy je sjednocen povrch části cyklostezky. Na severu je odlišen zpevněný dvůr od zeleného okraje. Poloha cest, stávající stání, jízdní pruhy a výšková geometrie zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 56 – park východně od Třebízského ===
- Podle ortofota ČÚZK z roku 2024 jsou sjednoceny povrchy pěti navazujících parkových cest a dvou zelených ploch. Nová oblast navazuje na Třebízského bez změny rozlišení starší mapy povrchů. Nemění se poloha cest, výšková geometrie ani doprava.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 57 – jižní parkový okruh a cesta k Ostravici ===
- Podle ortofota ČÚZK z roku 2024 navazují asfaltové povrchy parkových cest až k východnímu vstupu a na jižní okruh. Dlážděná cyklostezka u Ostravice je odlišená od pěšin a doplňují ji dva travnaté okraje. Poloha cest, schody, výšková geometrie a doprava zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 58 – příčné spojky parku a přístup k lávce ===
- Podle ortofota ČÚZK z roku 2024 jsou sjednoceny povrchy dvou příčných spojek, jižního pokračování parkového okruhu a pěšího přístupu k lávce přes Ostravici. Dlážděná cyklostezka navazuje až k nástupu na lávku. Mostovka, nezpevněná pobřežní pěšina a geometrie tras zůstaly beze změny.
- Podklad: https://geoportal.gov.cz/php/micka/record/basic/CZ-CUZK-ORTOFOTO-R .

=== v6.18 / 59 – oprava po kontrole panoramat ===
- Podle Google Street View ze září 2025 má řada stání před východním průčelím u Svatopluka Čecha betonové tvárnice s otevřenými oky. Hra je nyní odlišuje na jediném doloženém pásu; polohu a počet stání, vjezd a okolní chodníky nemění.
- Ostatní místa s nedostupným nebo příliš starým pozemním záběrem nebyla při tomto auditu překreslena.

=== v6.18 / 60 – opravy dlažby u Národního domu a na Třebízského ===
- Street View ze srpna 2025: na chodníku u Národního domu jsou šedé zámkové bloky s tlumenou červenou vložkou před historickým průčelím. Vložka nenavazuje přes šedou plochu přístřešku ani se neprodlužuje do vjezdu.
- Street View ze září 2025: na Třebízského je na straně nízké kamenné zídky úzký šedý chodník s červenohnědým zakončením u obruby. Doplněn je jen doložený úsek. Polkruhová obruba je zde povrchový detail, nikoliv změna kolizí nebo výšky.
- Poloha oprav je odvozená z ortofota ČÚZK 2024, průčelí a hran komunikací. Kontrolní vzorky potvrdily, že se barva nepřenesla do vozovek ani pod budovu a že zůstala zachovaná oprava stání ze v59. Nejisté části sadů a Červené lávky nejsou dotčené.

=== v6.18 / 61 – parkové cesty ve 3D a návaznost u Červené lávky ===
- Opraveno: na vybraných parkových cestách překrýval detail terénu výchozí povrch 3D cesty. Doložené úseky nyní používají stejný povrch i na vykreslené cestě; trasy a výšky se nemění.
- U Červené lávky u Krmelce navazuje stejné dláždění v obou směrech podle mapových dat. Pozemní snímek zveřejněný v listopadu 2026 dokládá dlažbu v místě, ale nemá doložené datum pořízení, proto podle něj neměníme vzor dlažby, značení ani schody.

=== v6.18 / 62 – Červená lávka u Krmelce ===
- Průchozí pěší most přes Ostravici: výška pochozí plochy i kolize navazují na nástupy na obou březích. Lávka se nepřidává do automobilové sítě.
- Doplněné jednoduché červené zábradlí a sjednocený šedý povrch lávky a krátkých nástupů. Šířka je odhadnutá z ortofota ČÚZK 2024. Přesný profil zábradlí nezaměřen.

=== v6.18 / 63 – pěší cesta z Bezručovy do Smetanových sadů ===
- Trasa z Bezručovy ke dvěma navazujícím parkovým cestám má souvislý asfaltový povrch. Její 3D povrch zůstává šedý i za okrajem parkové textury, kde původně použil výchozí béžový materiál.
- Zarovnání podle ortofota ČÚZK 2024 a existující mapové pěšiny s povrchem asphalt. Úseky kryté korunami stromů ponechány na původní trase bez nových prvků. Přilehlá vozovka, neznačená spojka, mostovka a kolize beze změny.

=== v6.18 / 64 – druhý břeh Červené lávky: Na Poříčí ===
- Nástup z ulice Na Poříčí: pěší cesta má podle viditelných úseků přibližně 2,4 m a neutrální šedý povrch. Její osa a výška zůstaly z mapových dat.
- Na prvním viditelném úseku navazující jižní cyklostezky je jemně upravený odstín. Plynule přechází do původního povrchu, bez nového značení, obrubníků nebo smyšleného vzoru dlažby.
- Podklad: ortofoto ČÚZK 2024. Severní odbočky z velké části kryté korunami stromů, mostovka, ulice a provoz jsou nezměněny. Tato pěší větev ústí do ulice Na Poříčí, nikoli do Svatoplukovy.

=== v6.18 / 65 – spojení cyklostezky a lávky u Svatoplukovy ===
- Podle ortofota ČÚZK 2024 je na východním nástupu druhé lávky u Svatoplukovy širší dlážděný rozplet. Plocha má nově souvislý obrys a navazuje na tlumenou načervenalou dlažbu nábřežní cyklostezky. Barva se drží téže mapované trasy i za hranicí detailní části mapy.
- Krátká příčná pěší spojka k obslužné ulici má samostatný šedý povrch a upravenou šířku, bez zásahu do silnice či okolních travnatých ploch. Osa cyklostezky, mostovka, výšky, kolize a provoz se nemění.

=== v6.18 / 66 – chodníky po obou stranách Svatoplukovy ===
- Podle ortofota ČÚZK 2024 mají ke křižovatce Na Poříčí oba chodníky vlastní odstín šedé dlažby, přibližnou šířku podle viditelných úseků (1,46 m a 1,38 m) a světlý proužek na straně k silnici.
- Zachováno vedení cest, navazující rozplet u lávky i vozovka. Proužek je pouze texturový detail; bez nové výškové hrany, značek nebo přechodu, který snímek nepotvrzuje.

=== v6.18 / 67 – chodník od Na Poříčí k okresnímu soudu ===
- Podle ortofota ČÚZK 2024 je viditelný zpevněný pás před soudem širší, mírně posunutý vůči mapové ose a má světle šedý odstín. Krátká napojení mají neutrální tmavší povrch. Barevná úprava končí na okraji vozovky, kterou nepřekresluje.
- Zachováno vedení cest, terén, zeleň, kolize a provoz. Nová plánovaná spojka za soudem se nemodeluje bez ověření dokončení.

=== v6.18 / 68 – fiktivní názvy aut ===
- Názvy v garáži a ve hře: Žhavka Primus, Větrovoz Průvan, Bourák Hrom ’69, Žhavka Kombík 8, Žhavka Medvěd a hasičský Horal CAS 30. Motorka zůstává bez značky. Jízdní vlastnosti, modelové klíče a městská mapa se nemění.
- U policejního SUV odstraněny zadní tovární nápisy a přední znak z importované 3D karoserie, také nápisy z náhradního modelu. Policejní polep a majáky zůstávají. Původní jména v historii a uvedení autorů modelů jsou zachovány jako zdrojové údaje.

=== v6.18 / 69 – stromy ukotvené do terénu ===
- Opraveno: dolní konec kmenů ve vnějším městě a ve vrstvě korun z ortofota byl o 12 % výšky stromu ve vzduchu. Kmeny teď dosahují až mírně pod herní terén a jejich horní konec ani koruny se neposouvají.
- Kmeny v původní části hry se výškově řídí skutečně vykreslenou sítí terénu. Ukotvení platí i pro výsadby u ulic, ručně přidané stromy a břízu na Slezské. Polohy stromů ani počet instancí nebyly měněny. Podchody a kolize budov tato verze nemění.

=== v6.18 / 70 – přední masky bez log výrobce ===
- Odstraněné značky z čela aut: z 3D kapot Primusu a Kombíku 8, z masky a z ploché textury Průvanu a z textury hasičského vozu. Očištěny i přední textury neaktivních záložních modelů. Medvěd má čisté čelo od v68; přední maska Hromu ’69 už byla bez loga.
- Zachovány samotné mřížky, světla, registrační značky, policejní a hasičské označení, zadní detaily mimo rozsah změny, kolize a jízdní vlastnosti.

=== v6.18 / 71 – ochrana proti propadu auta z estakády u Frýdy ===
- Opravená kolize okrajů estakády a ramp: auto se už při opuštění zvýšené vozovky nemá přepnout na terén o několik metrů níž. Kde se úrovně vozovek přirozeně spojují, zůstává přejezd povolený. Vozovka, zábradlí, terén ani jízdní řády se nemění.
- Oprava se týká doložených zvýšených cest v okolí Frýdy. Nevytváří zkratku přes volný prostor mezi mostovkami.

=== v6.18 / 72 – Národní dům, první úprava hmoty a říms ===
- Historický Národní dům č. p. 134 už nemá výchozí výšku 3,4 m. Dvouúrovňová uliční hmota má odhadnutou výšku hlavní římsy, klidnější fasádní odstín a pásy říms jen na dvou uličních průčelích s nárožím. Půdorys i kolize zůstaly; sousední křídlo a přístavba se neměnily.
- Potvrzený půdorys a tlumený odstín střechy vycházejí z ortofota ČÚZK 2024; úrovně říms z uliční fotografie zveřejněné městem v roce 2025. Není to finální historický model: římsy, střecha a okenní rytmus vyžadují další srovnání, přestavba podchodu se zde nemodelovala.

=== v6.18 / 73 – Národní dům, uliční průčelí a vstup z Palackého ===
- Průčelí na Palackého a Politických obětí nyní rozlišují opracovaný kamenný sokl, vodorovnou rustiku, arkové obruby oken a světlé patro s vystouplými šambránami. Reprezentativní vstup je na mělkém předsazeném poli z Palackého: dřevěné dveře, dva sloupy a trojúhelníkový štít, bez otevřeného interiéru. Podklad: Street View srpen a září 2025, půdorys ortofoto ČÚZK 2024. Starší panorama nepoužito.
- Fasádní díly jsou vlastní geometrie, ne fotografie nalepená na budovu. Rozměry a rozmístění prvků jsou herní model, ne zaměření. Střešní silueta, složitější štuky, přesný rytmus vzdálenějších oken a podchody nejsou touto změnou dokončeny. Půdorys budovy, kolize a provoz beze změny.

=== v6.18 / 74 – Národní dům, střecha a nárožní nástavba ===
- Původní plochá střecha historické části je nahrazená šikmými plochami se zachovaným půdorysem, úžlabími a tlumenou šedozelenou barvou. Přibyla tmavá mansardová nástavba v nároží s vikýřem směrem k Palackého a kovovým hřebenovým zábradlím. Střešní materiály i výšky jsou ručně modelovaný odhad podle ortofota ČÚZK 2024 a Street View 2025, nikoliv stavební zaměření.
- Sjednocené krátké návraty fasády vedle portálu; doplněny zuby římsy, větrací otvory u soklu a nápis NÁRODNÍ DŮM podle pohledu z Palackého.
- Okolní budovy, kolize, terén, zastávky, provoz a koleje zůstaly beze změny. Nejde o model plánované rekonstrukce.

=== v6.18 / 75 – Politických obětí, zastávka a sousední průčelí ===
- Podle Street View ze srpna 2025 má zastávka u Národního domu otevřené čelo, modrý rám, prosklená záda a boky, světlou střechu a lavičku. Nahrazuje chybný plný blok v půdorysu 206222482. Předek zůstává průchozí a nástupní prostor i sousední vjezd mají odlišený povrch.
- Přístavba Národního domu má čitelné hnědé rámy a pásové prosklení. Protější ordinace na č. p. 119 má rozdílné řady oken s mřížemi v přízemí, sokl, vstupní stříšku a vlastní malou ceduli podle snímku. U parkoviště k Třebízského je nízký cihlově červený objekt se světlým nápisem ELMONA podle zářijového záběru z roku 2025; nápis je podoba z tehdejšího snímku, ne tvrzení o dnešním provozu firmy.
- Pokrytí Mapy.com ověřeno, panoramatický prohlížeč však zobrazil chybu WebGL. Pro geometrii použit letecký snímek ČÚZK 2024. Na jižním konci poskytlo datum snímku jen červen 2023; dočasné lešení ani smyšlené firmy nemodelovány. Kompletní předprostor parkoviště, jiné fasády a podchody zde nejsou dokončené. Jízdní řády, trasy, koleje a postavy beze změny.

=== v6.18 / 76 – skutečné nástupiště Politických obětí ===
- Nástupiště u sadů Bedřicha Smetany je jiná konstrukce než menší modrý přístřešek u Národního domu. Původní plnou hmotu nahrazuje 18metrová ocelová konstrukce se třemi poli, vzpěrami, poloprůhlednou zadní stěnou, lavičkami a osvětlením. Vstup zůstává otevřený v celé délce; průchod neblokuje dřívější hrubá kolize budovy.
- Podklad: panorama Google Street View září 2025 (gC8AuTeooaRmnclyisxxVg), ortofoto ČÚZK 2024 pro půdorys, fotogalerie realizace studia KLAR publikovaná 15. 8. 2024 pro konstrukční detaily. Nejsou použity fotografie jako textury.
- Přidaná dlažba pod přístřeškem a hlavní asfaltový půdorys parkoviště s obrubou zeleného ostrova. Značení po přepokládce na podzim 2026 není potvrzené, proto se čáry ani zátarasy nemění. Beze změn jsou autobusové body, trasy a jízdní řády. Tato etapa nezahrnuje chybějící průčelí u konců ulice.
- Na domě č. p. 117 přibylo krajní pole se soklem, rustikovanými nárožími a třemi řadami oken. Věrně ztvárněná cedule odpovídá pohledu ze září 2025; nejde o ověření aktuálního provozu.

=== v6.18 / 77 – Politických obětí, uliční průčelí magistrátu č. p. 2478 ===
- Podle Street View z června 2023 (2g2hxRi8ms73VMyzKqHm0Q, novější snímek jižního úseku nenalezen), fotografie města publikované 7. 2. 2023 a půdorysu ČÚZK 2024 rozlišeno starší omítané křídlo a novější obložený objekt. Na pěti hranách vznikly okna, zapuštěné plochy, mříže, sokl, prosklený vstup a vystupující stříška. Doplněna přiléhající zámková dlažba. Dveře jsou vizuální, nikoli nově otevřený interiér; rozložení zadních a bočních fasád beze změny.
- Snímky nejsou herní textury. Chodník nepřekresluje jízdní pruh ani existující přechod. Jízdní řády, trasy, koleje, postavy a stav po nové výmalbě parkoviště nejsou součástí tohoto kroku.

=== v6.18 / 78 – rozlišení č. p. 119 a 120 v ulici Politických obětí ===
- Podle kontrolního srovnání registru adres, půdorysů a detailního Street View ze srpna 2025 (owQEXmFyb_G2AXU1dwd9cg) je ordinace č. p. 119 nyní na správném domě OSM 91711154. Srovnána skutečná výška průčelí, rytmus pěti horních oken a čtyř spodních oken s mřížemi, vstup se stříškou, označení a vystupující římsa.
- Sousední č. p. 120 (OSM 91711175) má vlastní průčelí bez cedule ordinace: ostění, sokl, šest os oken, pásy a horní římsu. Členění ověřeno také na snímku z června 2023 (4kvuSPlejfJLJIrq5OdG7w), protože část záběru ze srpna 2025 zakrývá lešení. Lešení a staré obchodní cedule se do hry nepřidávají. Program provozu, data zastávek, koleje i postavy zůstaly beze změny.
- Šedá zámková dlažba podél č. p. 119 a 120 vede až k obrubě. U magistrátu je podle dvou pohledů z června 2023 (2g2hxRi8ms73VMyzKqHm0Q a FM20aPzTG2vUWlIt0SM4Rw) zachována dlažba u vstupu, jižně od ní je obnovený zelený pás.

=== v6.18 / 79 – ZUŠ č. p. 125 a pěší spojka k Frýdlantské ===
- Podle uličního panoramatu z června 2023 (61-NWOJVHb64G_ThNZj2ag; archiv v tomto místě nemá snímek 2024+) a ortofota ČÚZK 2024 rozlišena dvě venkovní průčelí č. p. 125. Béžovorůžová omítka, střecha s taškami, dvě řady rámovaných oken, drobná okna schodiště a nízký sokl odpovídají viditelným prvkům. Zakryté detaily a nepodložené změny zateplení nejsou přidány; žádný interiér.
- Spojka po skutečné trase mezi Politických obětí a Frýdlantskou má zámkovou dlažbu a obruby, přibližně 55 m, proměnnou šířku 3,55 až 3,13 m podle návrhu města z prosince 2023 a půdorysu z ortofota 2024. Původní napojení a výška terénu zachovány. Doložený chodník i silniční obratiště zůstávají odlišné. Značení severního parkoviště a pohyb postav zde neměněny.
- U jižní části bylo potlačeno pět chybných středů korun, které vytvářely kmeny přímo v jízdní dráze a uprostřed chodníku. Stromy na okrajích zůstávají.
- Střecha školy má valby místo nepřesného slepého štítu a nízká vstupní přístavba má ploché zastřešení.

=== v6.18 / 80 – viditelné parkovací řady u bývalého stanoviště ===
- Podle vzájemného porovnání ortofota ČÚZK 2024, Street View září 2025 (gC8AuTeooaRmnclyisxxVg) a částečného leteckého snímku města z 23. 11. 2026 jsou vyznačeny orientační parkovací řady a koncové ostrůvky. Kresba je omezena na potvrzený půdorys parkoviště a nepřekrývá obslužný autobusový pruh. Nejde o inventuru aktuálních vyhrazených stání; neověřené znaky a dočasné zátarasy se nepřidávají.
- Podklad města: https://www.frydekmistek.cz/semafory-u-byvaleho-stanoviste-zasadni-pro-dalsi-zmeny-v-doprave/ . Aktuální jízdní řády, trasy, řízení provozu a odbočení na Hlavní třídě se touto vizuální úpravou nemění.

=== v6.18 / 81 – dům č. p. 118 na Politických obětí ===
- Podle č. SO.20333251 v registru adres a Street View ze srpna a září 2025 (owQEXmFyb_G2AXU1dwd9cg, gC8AuTeooaRmnclyisxxVg) má č. p. 118 (OSM 91711155) uliční průčelí a oba viditelné boky s členěným soklem, rustikou, římsami, ozdobnými nadpražími a červenými střešními nástavbami. Konstrukce je ručně modelovaná, rozměry reliéfu a střechy jsou odhady podle snímků, ne zaměření.
- Sousední dům č. p. 117 a ordinace č. p. 119 zůstávají samostatné. Bez domyšlených cedulí a změn kolizí, dopravy, postav nebo kolejí.

=== v6.18 / 82 – blok naproti magistrátu, Politických obětí ===
- Tři spojené části bytového bloku č. p. 191–193 místo nízkých domků se sedlovými střechami: osm podlaží a ploché střechy. Uliční strana má skutečný charakter souvislých okenních pásů, růžovohnědý sokl, oddělené vstupy a převážně slepý světlý koncový štít. Výška odhadnuta podle podlažnosti, dekorativní prvky za stromy jsou zjednodušené. Za vstupy není herní interiér.
- Nejnovější dohledaný Street View přímo zde je červen 2023 (FM20aPzTG2vUWlIt0SM4Rw, 2g2hxRi8ms73VMyzKqHm0Q); použito jako náhradní datum. SFŽP dokládá dotaci na zateplení č. p. 193, ne jeho novou barvu nebo členění; realizovaný vzhled po zateplení nebylo možné doložit a není domýšlen.
- Doplněna návaznost zámkové dlažby podél ulice, napojení pěší vidlice a zelený pás. Oprava nemění Národní dům, magistrát, hlavní silnici, postavy ani koleje.

=== v6.18 / 83 – semafory U Vykopnutého ===
- Říjen 2025 Street View (LaPrQTYFdC4qf2Cd3Uc40A) dokládá hlavní portály a boční návěstidla, město potvrzuje světelně řízenou křižovatku Ostravská–Frýdlantská–Hlavní třída–Janáčkova. Doplněny čtyři skupiny návěstidel, stopčáry a vazba běžného herního provozu na příslušné příjezdy. Odbočovací obchvatné větve nejsou omylem řízené stejnými světly.
- Herní fáze jsou zjednodušené, postupně se zelenou pro jedno rameno a červenou prodlevou mezi směry, nikoli kopie skutečného signalizačního programu. Hráč si řídí sám; jízdní řády a naplánované trasy autobusů zůstaly stejné.
- Zdroj města: https://www.frydekmistek.cz/semafory-u-byvaleho-stanoviste-zasadni-pro-dalsi-zmeny-v-doprave/

=== v6.18 / 84 – nízká historická řada naproti poště ===
- Řada několika nízkých domů při Antonínově náměstí č. p. 58–62 používá místo automatické vysoké hmoty střechy podle skutečného nízkého uličního měřítka. Zachována průčelí, samostatné půdorysy, kolize i průchody; plochy šikmých střech nepřesahují do průjezdu ani nad sousední budovy.
- Podklady: ortofoto ČÚZK 2024 a veřejná galerie správce budovy č. p. 92 z 12. 6. 2025. Přesná výška říms je odhad. U samotné moderní budovy pošty zůstává skutečné vyšší křídlo MEI; žádná změna historického tržiště nebo provozu.

=== v6.18 / 85 – parkoviště na místě bývalého tržiště na Pivovarské ===
- Podle ortofota ČÚZK 2024 a snímku správce č. p. 92 z 12. 6. 2025 sjednocen stávající povrch parkoviště; uvnitř potvrzeného půdorysu jsou orientační šikmé řady. Západní pás má dlažbu a zachované nízké stánky. Počet namalovaných míst není inventura; přesné členění pultů a lemování je odhad. Nevzniká aktivní historická tržnice ani budoucí přestavba.
- Městský plán mobility rozlišuje parkoviště na Pivovarské od parkoviště přímo na Antonínově náměstí. Vjezd, obslužné uličky a dosavadní pravidla provozu zůstávají. Žádné smyšlené názvy obchodů ani nové uzávěry.

=== v6.18 / 86 – civilní Žhavka Kufrožrout ===
- Nový civilní kombík přístupný v garáži na Zámeckém náměstí. Karoserie vychází z nahraného modelu „2020 Skoda Octavia Estate“, autor tonielpro520, CC BY 4.0: https://sketchfab.com/3d-models/2020-skoda-octavia-estate-f8bb8c0c29d14a1a83740f477915486c ; licence https://creativecommons.org/licenses/by/4.0/ .
- Úpravy: zjednodušený exteriér (přibližně 62 tisíc trojúhelníků místo 1,32 milionu), sloučení materiálů, odstranění dílů s označením výrobce, vlastní barva a světla. Hra pro pohyblivá kola používá vlastní model a ponechává stávající policejní variantu. Vozidlo není automaticky rozmnoženo do běžného provozu.

=== v6.18 / 87 – bývalá místecká radnice, dnes hlavní budova ZUŠ ===
- Podle Google Street View (září 2025, panorama NzGeMirp3RCsObGS1diy7w) a půdorysu OSM 47658881 dostala ZUŠ na Hlavní třídě 11 vlastní třípodlažní průčelí: sokl, profilované římsy, oblouková okna, vstup, středový štít a věžičky. Proporce drobných ozdob a strany mimo průčelí jsou aproximace, ne zaměření.
- Odstraněna překrývající se generická obchodní fasáda. Kolizní půdorys školy, výšky cesty, zastávky a sousední budovy se nemění. Nejde o pobočku ZUŠ na Politických obětí.

=== v6.18 / 88 – služebna Policie ČR na Hlavní třídě ===
- Podle uličního snímku Street View ze září 2025 (panorama qeZZ_dthyOJZMeEz_R7uew) je č. p. 110 nízká třípodlažní budova se zvýšeným čtyřokenním středem, hnědými střechami křídel, šedobéžovou omítkou a zapuštěným veřejným vstupem. Vlastní geometrie nahrazuje obecnou fasádu a velkou modrou tabuli. Boční proporce střech jsou přibližné; interiér se nemodeluje.
- Stavba ponechává původní půdorys a kolize. Dopravní pravidla, rozmístění policejních aut a sousední budovy se nemění.

=== v6.18 / 89 – Kino Vlast / Nová scéna Vlast ===
- Průčelí k pěší cestě dostalo nízkou zelenošedou stříšku, prosklené dveře, oranžovohnědé rámy a tmavý nápis NOVÁ SCÉNA VLAST. Původní červenou ceduli a stejná okna kolem celé budovy nahradil místní model.
- Stupňovité střechy zachovávají stávající půdorys č. p. 112 podle ortofota ČÚZK. Menší vstup od Hlavní třídy má nízké schody a vlastní stříšku. Fasáda: Street View září 2025, panorama 9Ty38aFIf_q3KEUTikPv5g; hlavní vstup: zpráva o návštěvě kina (červenec až září 2025) a městský zpravodaj č. 3/2026, str. 33. Zadní fasáda a výšky střech jsou přibližné; interiér zůstává uzavřený.
- Chodníky a jízdní vlastnosti v okolí, kolizní půdorys budovy i sousední stavby zůstávají beze změny.

=== v6.18 / 90 – pěší přístup k poliklinice Místek ===
- Podle Street View ze září 2025 (DI3JLfniPUArb4d2-c80QA), panoramatu z června 2026 (CIABIhB7c3WplZbbYzzpo9LaHwX4) a ortofota ČÚZK má 8. pěšího pluku 85 vstup se zeleným přesahem, prosklením a kamenným pilířem, stupně, chodník u označníku a zvýšený přístup podél fasády. Rozměry a výšky jsou mírně zjednodušené, ne stavební zaměření.
- Výška schodů a rampy platí při chůzi, ne pro auta. Pěší napojení směrem k parkování využívá stávající přechod. Jízdní řády, trasy vozidel ani polohy zastávek se nemění.
- Odstraněny poslední staré cedule, které navíc generoval obecný systém u kina Vlast a Policie ČR.
- Obecný skleněný přístřešek u hlavního vstupu nahrazuje podle panoramatu zelený označník a otevřené lavičky. Šedá zámková dlažba má lokální barevný pás.

=== v6.18 / 91 – jednotné asfaltové zrno a zadní strany značek ===
- Silniční vrstva používá neutrální podklad (výřezy bez namalovaných čar) z „Large modular pack of Russian roads“ od Unka II, CC BY 4.0: https://sketchfab.com/3d-models/large-modular-pack-of-russian-roads-9fd19243e4fe4ddaaa627551477a9e27 . Výřezy přepočítány do malé opakovatelné šedotónové textury, odstíny a šířky silnic zůstávají vlastní. Žádné díly XYZ, přechody ani cizí pruhy z balíku nebyly vložené.
- Kov na rubu některých směrově osazených značek vychází z „Modular Russian Road Signs Pack (URBAN)“ od Unka II, CC BY 4.0: https://sketchfab.com/3d-models/modular-russian-road-signs-pack-urban-5d6e2672d73c44b3b0f7bf62e43fad55 . Detail je oříznutý, zmenšený a barevně sjednocený. České líce i umístění a význam značek zůstávají.
- Licence použitých vzorků: https://creativecommons.org/licenses/by/4.0/ . Fyzika vozovky, trasy, semafory, obruby a původní vodorovné značení beze změny. Geometrie paneláku z přílohy není vložená beze změn.

=== v6.18 / 92 – přechody u polikliniky Místek ===
- Podle ortofota ČÚZK a Street View ze září 2025 (panorama _-iks5mc6fTZphMNhJanyA) je v křižovatce 8. pěšího pluku × Malý Koloredov pět vyznačených přechodů: dvě dvojice přes jednotlivé vozovky a jeden přes severní rameno. Značení nepokračuje přes parkovací pás ani přes travnaté ostrůvky.
- Bílé pruhy kopírují stávající výšku vozovky. Úprava nepřidává kolize, nemění řízení dopravy ani jízdní trasy. Nové externí modely v této verzi nepřibyly.

=== v6.18 / 93 – průchozí Křížový podchod v Místku ===
- Pod křižovatkou Hlavní–Janáčkova–Ostravská–Frýdlantská je pěší spojení všech čtyř ramen s centrální halou. Do podchodu se vstupuje po schodech, nikoli z vozovky shora; vozidla dál používají původní povrch nad podchodem.
- Půdorys ramen vychází z linií OSM v herních datech. Volnou halu, obklad a osvětlení volně připomíná městský zpravodaj 11/2025, str. 22. Rozměry interiéru a výšky schodišť jsou herní aproximace. Nejde o budoucí plánovanou přestavbu ani o model soukromých prostor.
- Hala a navazující chodby sdílejí souvislou podlahu, stěny a strop bez mezer mezi jednotlivými rameny.
- Malý podchod u bývalého autobusáku, jízdní řády, semafory ani auta se v této verzi nemění. Nové externí modely byly odložené.

=== v6.18 / 94 – Místek, koleje, garáž, postavy a panelové domy ===
- Malý podchod u Maryčky: průchod pod Hlavní třídou, dvoje schody, dvě točité rampy, zelené prosklené přístřešky a osvětlená chodba. Trasa vychází z mapových podkladů a ortofota ČÚZK 2024–2025; detaily nástupu z městské fotografie zveřejněné 28. 5. 2026. Výšky a interiér jsou herní model, nikoli stavební zaměření. Vozovka nad podchodem zůstává stejná.
  https://www.frydekmistek.cz/kulaty-stul-s-rsd-a-krajem-velke-stavby-v-doprave-ve-frydku-mistku/
- U Křížového podchodu jsou přístřešky otevřené místo plných zdí, pod kterými nebyly vidět schody. Směrovky „PODCHOD“ označují stejné vstupy z ulice.
- Politických obětí: napojení asi 38 m dlažby směrem k Palackého podle ortofota ČÚZK 2024. Čtyři lavičky a koš na zastávkách už mají kolize; přední přístup na nástupiště zůstává volný.
- Frýdek: na zhruba 1,25 km hlavní koleje u nádraží doplněny viditelné kolejnice, pražce a štěrk. Na silničních přejezdech jen kolejnice, žádný štěrk ve vozovce. Trasa, jízdní řád, zastávky a chování vlaku beze změny. Vedlejší koleje nebyly součástí tohoto kroku.
- Garáž: tři odlehčené modely, vlastní jména, karoserie bez továrních nápisů. Policejní a hasičská siréna mají rozdílný vlastní syntetický zvuk, který slábne s odstupem. Zdroj vozů: tonielpro520, CC BY 4.0, úpravy geometrie, materiálů a označení.
  https://sketchfab.com/3d-models/2009-bmw-x5-xdrive-48i-08b867223842444baaf88bd442991c5f
  https://sketchfab.com/3d-models/2023-volkswagen-polo-gti-42af1df85fea476e8f74ee2930fcfa29
  https://sketchfab.com/3d-models/2014-skoda-octavia-8eb303773f83439eb183ac2eb8e03cf5
- V úvodním menu lze vybrat ženu nebo muže a napsat vlastní jméno (ukládá se místně v prohlížeči). Policisté a hasiči při pohybu míří dopředu. Dva upravené textilní vzory z Characters_Extras_01 (Elbolillo, CC BY 4.0) jsou na animovaných civilních postavách; původní statické modely bez kostry mezi pohyblivými postavami nejsou.
  https://sketchfab.com/3d-models/characters-extras-01-1811cbd6cdb744a2beecf9f3ce7a0ded
- Pod Školou 120 a Malý Koloredov 560–566: přidaný devítipodlažní dům a sedm sekcí šestipodlažního bloku. Modely jsou zjednodušené, upravené pro místní půdorysy, kolize a terén se nemění. Fasády nejsou přesná kopie. Původní modely: vladySLAVE a Unka II, oba CC BY 4.0.
  https://api.sketchfab.com/v3/models/33a2b2901adc4b38ab83021b0837cd10
  https://api.sketchfab.com/v3/models/94996e8cf4a8452d91ec1e206b5b4137
- Licence všech uvedených převzatých modelů a textur: https://creativecommons.org/licenses/by/4.0/

=== v6.18 / 95 – hlasová hlášení a sirény ===
- Nádražní hlášení čte čísla vlaků po dvojicích (3128 jako „třicet jedna, dvacet osm“, 3201 jako „třicet dva, nula jedna“). Na displeji zůstává celé číslo; jízdní řád, časy a čísla vlaků se nemění.
- Syntetické sirény: rychlé dvojité výkyvy u policie, hlubší a pomalejší náběh u hasičů. Při průjezdu se mění výška zvuku, hlasitost a tlumení podle pohybu a vzdálenosti. Nejde o nahrávky skutečných vozů. Ovládání se nemění.

=== v6.18 / 96 – jemné doladění sirén ===
- Menší ostrost ve výškách a plynulejší změny hlasitosti, směru a výšky při průjezdu. Policie má pořád rychlé dvojité výkyvy, hasiči hlubší dlouhý tón. Zůstává původní syntéza i ovládání klávesou U.
- Čísla vlaků, jízdní řády, mapa a ostatní zvuky beze změny.

=== v6.18 / 97 – pilot Hlavní třídy, kamera v podchodech a oblečené postavy ===
- První pilot u Maryčky: dva pruhy v každém směru mají uprostřed upraveného úseku dohromady až 7,60 m místo 6,10 m. Na koncích se vozovka plynule zužuje na stávající šířku, značení a herní jízdní plocha kopírují změnu. Podklad ČÚZK 2024–2025; nový bezešvý vzorek asfaltu z dodané sady Unka II (CC BY 4.0), přizpůsobený bez cizího značení. Širší mapové změny, mosty a jízdní osy nejsou součástí tohoto kroku.
- V Křížovém podchodu a u Maryčky zůstává pěší kamera u hlavy postavy vevnitř. Po výstupu se automaticky vrátí původní režim pohledu.
- Oblečené postavy od Elbolillo (Characters_Extras_01, CC BY 4.0) dostaly pohyblivou kostru. Používají se pro hlavní postavu a civilní chodce. Policejní, hasičské a další služební uniformy se nemění.

=== v6.18 / 98 – kostel Všech svatých a Malý park ===
- Prázdný blok u Frýdlantské nahradil model kostela Všech svatých: sedlová střecha, dvě cibulové věžičky, polygonální presbytář, sakristie a vstup s okny. Půdorys a střecha ověřeny v ortofotu ČÚZK 2024–2025. Detaily fasády jsou herní rekonstrukce; u doplňkových pozemních fotek se nepodařilo ověřit datum pořízení. Původní kolizní půdorys zůstal.
  https://archiv.nockostelu.cz/kostel/287/
- U kostela sloučeno 167 vzorků automatické detekce korun do 61 reprezentativních herních stromů podle ortofota z roku 2024. Všechny ponechané kmeny jsou usazené v terénu. Úprava se týká jen Malého parku, nikoli stromů v celém městě.
  https://geoportal.cuzk.gov.cz/Default.aspx?lng=CZ&mapid=83&menu=231&metadataID=CZ-CUZK-ORTOFOTO-R&mode=TextMeta&side=ortofoto

=== v6.18 / 99 – první detailní dominanta u náměstí Svobody ===
- Kostel svatého Jakuba Většího: přepracovaná věž, ciferník směrem k náměstí, římsy, měděná báň s falci a otevřená lucerna. Vychází z dochovaného pohledu z náměstí a samostatného pohledu shora. Přibližná výška, loď, malá věžička, půdorys a kolize zůstaly z předchozí verze. Neověřená zadní strana nemá doplněné smyšlené otvory ani další ciferník.
  https://commons.wikimedia.org/wiki/File:Frýdek-Místek_náměstí_Svobody_(září_2026).jpg
  https://www.frydekmistek.cz/wp-content/uploads/2024/12/fm-12-2024-web.pdf#page=16
- Panoramata nebyla pro tento konkrétní objekt ve zkušebním prohlížeči plně dostupná; nejde o doloženou kopii všech stran.

=== v6.18 / 100 – Farní náměstí, dům U Císaře a Pešiny 115 ===
- Kostel svatého Jakuba: věž je ukotvena na skutečném jihozápadním konci podle aktuálního ortofota ČÚZK a půdorysu. Do staršího umístění uvnitř lodi zasahovala sousední stěna a střecha. Dolní pohled z Farního náměstí má nový dřevěný vstup, kamenný kříž se stříškou, dvojice žaluzií a římsy podle pozemních fotek z dubna a srpna 2023; dostupné starší panoramatické záběry se nepoužily. Horní model z v99 a herní kolize zůstávají.
- Dům U Císaře: mezi středními okny na náměstí Svobody je nově modelovaná prázdná mušlová nika, kamenná pamětní deska a členění oken prvního patra podle reportáže Polar z října 2024. Bez smyšlené plastiky nebo přepisu nečitelného nápisu. Zadní a boční fasády, výlohy, podloubí, půdorys a kolize beze změny.
  https://polar.cz/zpravy/frydeckomistecko/frydek-mistek/11000045728/frydek-mistek-patra-po-osudu-sosky-z-domu-u-cisare-zmizela-pred-vice-nez-100-lety
- Frýdek, I. J. Pešiny 115: vlastní devítipodlažní model podle dvou záběrů Street View ze září 2025. Hlavní pohled má členění oken 2+2, zapuštěné dvojité lodžie, nízký krémový sokl a broskvové pásy. Stávající půdorys, kolize a sousední čp. 116 zachovány. Cizí 3D model ani obrazové pixely panoramatu nepoužity.
  https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.6918716,18.3568414&heading=76&pitch=12

=== v6.18 / 101 – první společný typ paneláků na Slezské ===
- Novodvorská 3057, 3058 a 3059 mají společnou, vlastní geometrii čtrnáctipatrových věží VP-OS. Jednotlivé adresy se odlišují členěním barev a výplní podle severního pohledu z Novodvorské a jižního pohledu od Pekařské, obojí září 2025. Ostatní typy a sousední 3055 nejsou součástí tohoto kroku.
- U čp. 3059 odstraněno duplicitní vykreslení a přepočtena příliš nízká střecha podle dvou věží stejného typu a skutečné siluety. Zachovány původní půdorysy, kolize a přilehlé komunikace. Výška je herní odhad, ne stavební zaměření.
  https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.679999,18.360734&heading=180&pitch=29
  https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.679349,18.360597&heading=13&pitch=25

=== v6.18 / 102 – střecha kostela sv. Jana a Pavla ===
- Kostel na Janáčkově u Vykopnutého: střecha teď sleduje skutečný půdorys lodi, oblého závěru a postranních křídel. Světlé kosočtverce a křížky v tmavé krytině jsou vytvořené podle ortofota z roku 2024, nikoli převzaté jako fotografie.
- Římsa na jihovýchodním boku a oblém závěru vychází z uličního pohledu ze září 2025. Poloha věže, zdi, kolize a farní zahrada zůstaly beze změny. Nejde o přestavbu celého kostela.

=== v6.18 / 103 – jižní vstup do Křížového podchodu ===
- Nadzemní pavilon na Frýdlantské: nízká valbová střecha, hnědý lem a olivově zelený rastr prosklení podle dvou záběrů Street View z října 2025. Ostatní vstupy ponechány.
- Otvor, trasa, schodiště, kamera, rampy, hala a kolize zůstaly beze změny. Jde o doladění dnešního vzhledu, nikoli o plánovanou přestavbu.

=== v6.18 / 104 – východní vstup do Křížového podchodu ===
- Nadzemní pavilon na Hlavní třídě: širší plochá střecha s tmavě hnědým páskem, olivové prosklení a tlumený červenohnědý sokl podle Street View z října 2025 a ortofota z roku 2024. Zahnutý obrys přístupu není celý vydáván za střechu.
- Nejde o stavební zaměření ani budoucí přestavbu. Trasa, otvor, schody, kamera, rampy, hala a kolize zůstaly beze změny. Ostatní vstupy ponechány.

=== v6.18 / 105 – severní vstup do Křížového podchodu z Tržní ===
- Průsvitné zastřešení nad schodištěm mezi sousedními taškovými střechami je osazeno do půdorysu pavilonu, s tlumeně zeleným rastrem a otevřeným ústím. Vychází z porovnání ortofota z roku 2024 a dvojice pohledů z října 2025.
- Sousední budovy, jejich provozovny, schodiště, kamera, trasa, kolize a ostatní vstupy zůstaly beze změny. Tvar detailu střechy je vizuální odhad, ne stavební zaměření.

=== v6.18 / 106 – západní vstup do Křížového podchodu na Janáčkově ===
- Nadzemní pavilon na straně kostela sv. Jana a Pavla: široká mělká hnědá valba podle ortofota a pohledů ze září a října 2025, tmavší obvodový lem a členění prosklení podél schodiště. Žádné nedoložené provozovny, uzávěry ani budoucí přestavba.
- Zachován půdorys, pěší trasa a průchod, kamera a předchozí tři upravené vstupy.

=== v6.18 / 107 – měšťanský dům Tržní 23 v Místku ===
- Řadový dům má samostatné modré průčelí, dvě dvojice tmavých oken ve světlých šambránách, široký oblouk nad průchozím podloubím a zelenošedou kamennou podezdívku. Střecha nepřekračuje obrys domu, okap sleduje uliční fasádu. Nejde o úpravu sousedních domů ani novou trasu.
- Podklady: stávající veřejná fotografie a popis provozovny https://www.psycholog-kalusova.cz/ (obrázek publikovaný na webu nejpozději v říjnu 2025, přesný okamžik pořízení neověřen), https://archmap.cz/cs/objekt/29386 a ortofoto ČÚZK. Fasádní výšky jsou odhad z proporcí; starý Street View z 2017 nebyl použit k tvorbě.

=== v6.18 / 108 – okap a střecha domu Tržní 24 ===
- Nad podloubím č.p. 24 nahrazuje přerostlý štít střecha s uličním okapem souběžným s fasádou. Střešní plocha je oříznuta k půdorysu domu a okap výškově navazuje na sousední č.p. 23. Tvar vychází z ortofota ČÚZK a dochovaného uličního bezprostředního pohledu od současné provozovny v č.p. 23. Výšky jsou vizuální odhad, ne geodetické měření.
- Celou fasádu č.p. 24 tato verze nepřestavuje; rozložení původních průchodů, chodník i č.p. 23 beze změny.

=== v6.18 / 109 – Muzeum meteoritů u Křížového podchodu ===
- Hlavní třída 106 má vlastní zaoblený model na původním půdorysu. Do ulice jsou úzká zapuštěná okna, světlé zdivo a zelenošedý okap nad terakotovou střechou. Výšky a sklon střechy jsou odhad podle dostupných pohledů. Nové vstupy ani změny schodů a kolizí nejsou součástí tohoto kroku.
- Uliční podklad: Google Street View Ostravská, říjen 2025, pano kUO5Sf2y_DnaLgNC7FZ_Cw; půdorys a střecha podle ČÚZK, aktuální adresa od provozovatele https://www.muzeum-meteoritu.cz/kontakty/ .

=== v6.18 / 110 – čitelný sestup do podchodu u Maryčky ===
- Pod oběma zelenými přístřešky jsou zvenčí jasně vidět jednotlivé stupně s odlišenými hranami a otvor do tunelu. Vrchní vrstvy vozovky se nepřekreslují do otvorů vstupů. Průchod, kamera a vozovka přímo nad tunelem mají stejné výšky a trasy.
- Ověřeno ze stejného místa jako hlášený snímek, z opačné strany i zevnitř. Osm kombinací schodišť a ramp průchozích stejně jako před opravou.

=== v6.18 / 111 – navazující střechy u Kapitoly ===
- Tři obrysy hlavního domu Hlavní třída 107 tvoří společnou taškovou střechu podle ortofota ČÚZK a pohledu z Hlavní třídy z října 2025. Odpadá původní vysoká plochá nástavba a jednotlivé generické střechy. Sklon a výška jsou modelová aproximace.
- Nové výlohy ani nápisy nejsou součástí opravy; dostupný přímý snímek z Tržní je příliš starý. Ponechány všechny stávající kolizní půdorysy, cesty a podchod.

=== v6.18 / 112 – střecha traktu u ZUŠ ze Štursovy ===
- První plochou střechu zadního traktu nahrazuje červenohnědé sedlo s hřebenem podél domu podle ortofota ČÚZK. Sklon a výška jsou odhad; nový hřeben nepřevyšuje významně předchozí herní obálku.
- Zůstává stávající půdorys a kolize, hlavní budova školy i sousední trakt. Výlohy nepřekresleny podle historických snímků.

=== v6.18 / 113 – navazující střecha za ZUŠ ===
- Sousední červená střecha za ZUŠ nově navazuje směrem hřebene a krytinou na předchozí trakt. Půdorys vychází z ortofota ČÚZK a návaznost ze šikmého záběru z červnového Zpravodaje F≈M 2026 (str. 20–21). Přesnou výšku z fotografie neodečítáme.
- Hlavní budova školy, městská komunikace a kolize zůstávají beze změny.

=== v6.18 / 114 – pěší nároží u polikliniky ===
- Návaznost chodníku na východní nároží kryje stejná zámková dlažba. Kolem oblouku je nová nízká světlá obruba, snížená u přechodu i při vjezdu na parkoviště. Podklady: ortofoto ČÚZK a Google Street View ze září 2025.
- Vodorovné značení všech pěti přechodů, fyzika, linie silnice a vstup do polikliniky zůstávají beze změny.

=== v6.18 / 115 – výlohy a nápis lékárny ===
- Podle Street View ze září 2025 jsou na straně polikliniky u východního přechodu doplněné výlohy v hliníkových rámech a světlá písmena LÉKÁRNA přímo na zeleném pásu. Rozmístění je odhad z panoramatu, nepřebírá dočasné reklamy a nepřidává nový vstup do budovy.
- Beze změny zůstávají obruba, rampa, hlavní vstup, půdorys i průchodnost chodníků.

=== v6.18 / 116 – křižovatka u bývalého autobusáku v Místku ===
- Podle ortofota, leteckého snímku města z 23. listopadu 2026 a prosincové reportáže Polar sjednocen povrch křižovatky, přerušení středního pásu, dva přechody, ostrůvek, řadicí šipky a tři skupiny semaforů s místními stopčarami. Model neobsahuje plánované pozdější úpravy pravého ramene ani nové práce pod hlavní třídou.
- Běžná auta mohou odbočit od bývalého autobusáku doleva na Hlavní třídu směr Příbor. Pravé odbočení zůstává možné. Fáze světel jsou zjednodušené herní a nejsou kopií skutečného signalizačního plánu. Linky, jízdní řády, podchod u Maryčky ani řízení U Vykopnutého se nemění.

=== v6.18 / 117 – dvě souběžné koleje u frýdeckého nádraží ===
- Podle ortofota a stávajících mapových os mají dvě dříve ploché koleje v kolejišti vlastní hlavy kolejnic, pražce a štěrkové lože. Nová geometrie končí přesně tam, kde navazuje stávající vnější 3D vrstva. Na případných silničních kříženích je bez pražců a štěrku.
- Trasa Regionovy, jízdní řád, zastávky, kolize a železniční mosty zůstávají beze změny. Tato verze není přestavba celé stanice ani doplnění všech vedlejších kolejí.

=== v6.18 / 118 – Větrovoz Brok GT ===
- Podle původní 3D předlohy obnovené tvary a odrazné plochy obou vnějších zrcátek a část výplně přední masky. Clony uvnitř nárazníků kryjí průhledy skrz vůz. Bez skutečných značek, nápisů a registračních značek.
- Jízdní vlastnosti, rozměry kolizí a ostatní auta beze změny. Tato úprava nemění kolejiště, vlak ani jízdní řády.

=== v6.18 / 119 – výchozí místa aut u Zámeckého náměstí ===
- Brok a Kufřík mají posunutá výchozí místa, aby se rozjely bez kolize s kašnou a mobiliářem. Prachopán a ostatní auta zůstávají na původních místech. Nezměnily se rychlosti, fyzika, půdorysy kolizí ani vzhled.

=== v6.18 / 120 – kabina Broku GT ===
- Průhledné tónované sklo na oknech, pod ním vlastní lehký interiér se sedadly, palubní deskou a volantem. Je stylizovaný, bez log a skutečných textur; světla a směrovky mají dosavadní materiály. Jde o pohled zvenku, nikoli novou kameru v kabině.
- Rozjezd z opraveného parkovacího místa, jízdní vlastnosti, okolní mapa, koleje a ostatní auta se nemění.

=== v6.18 / 121 – Jana Čapka 3080 ===
- Jeden vlastní 3D model osmipodlažního panelového domu na Slezské. Vychází z přesného herního půdorysu, ortofota a fotografií od hřiště ze Zpravodaje F≈M (říjen 2024). Nově jsou samostatná 3D okna, dvoubarevná fasáda, sokl, atika a jednoduché střešní zázemí.
- U méně viditelných částí je rozmístění detailů orientační; nedoložené balkony ani vchody nejsou domodelované. Půdorys kolize, terén, sousední domy i vozovky zůstávají beze změny.

=== v6.18 / 122 – Novodvorská 3055 ===
- Jeden vlastní 3D model nárožního třináctipodlažního domu. Půdorys vychází z katastru, dlouhý zvýšený pruh na střeše z ortofota a jižní členění se střední tmavší svislicí ze šikmé fotografie ve Zpravodaji F≈M vydaném v únoru 2026.
- Vzdálená fotografie nedokládá všechny vstupy ani severní a západní detaily. Ty zůstávají orientační; nevznikly nové kolize ani vstup do domu. Sousední 3054 i hotové věže 3057–3059 jsou beze změny.

Verze 6.18-123: dům Novodvorská 3054 má vlastní 3D fasádu a plochou střechu na ověřeném půdorysu. Je světlejší než sousední 3055. Hůře viditelné detaily zůstávají přibližné; kolize, terén a sousední domy se nemění.

Verze 6.18-124: vlastní osmipodlažní model domu Pekařská 3120–3122 podle půdorysu, s členěnou fasádou, lodžiemi a plochou střechou. Odvrácená fasáda a neověřené detaily u vstupů zůstávají přibližné.

Verze 6.18-125: vlastní model části bloku Jana Čapka 3083, s typickou růžovou a žlutou západní fasádou, členěnými okny a lodžiemi podle leteckého snímku ze září 2026. Okolní části bloku, terén a kolize beze změny.

Verze 6.18-126: vlastní model severní části bloku Jana Čapka 3081. Podle ortofota a městského snímku ze září 2026 přibyl osmipodlažní model s okrovým svislým členěním a oddělenými 3D okny. Zakryté detaily fasád a vstupů zůstávají přibližné; terén a kolize beze změny.

Verze 6.18-127: vlastní osmipodlažní model části Jana Čapka 3082 se samostatnou teple žlutou fasádou, tmavým soklem, okny a střešním zázemím. Vychází z ortofota a městského snímku ze září 2026; zákryt stromem neumožňuje ověřit každý detail. Terén, kolize a sousední části beze změny.

Verze 6.18-128: vlastní osmipodlažní model koncové sekce Jana Čapka 3084 se zachováním půdorysu a zázemím ploché střechy podle ortofota. Světlé čelo u hřiště vychází z částečného snímku; přesný rytmus zakrytých fasád a vstupy nejsou ověřené. Půdorys kolize, terén a sousední domy beze změny.

Verze 6.18-129: vlastní osmipodlažní model domu Pekařská 3123–3124, samostatné křídlo sousedící s 3120–3122. Půdorys, střecha a dvě strojovny vycházejí z map a ortofota; poloha lodžií i méně viditelné detaily fasády zůstávají orientační. Kolize a sousední domy beze změny.

Verze 6.18-130: vlastní model Pekařská 3125–3126. Osmipodlažní dům má teplou fasádu, samostatné okenní pásy a lodžie podle viditelného průčelí. Zachovává svůj přesný půdorys a plochou střechu. Detaily odvrácené strany a vstupů zůstávají orientační; terén a kolize beze změny.

Verze 6.18-131: vlastní osmipodlažní model domu Pekařská 3127–3128 se světlým průčelím, členěnými lodžiemi a dvěma střešními nástavbami s červenou krytinou podle ortofota. Neověřené detaily zadní strany a vstupů zůstávají přibližné; terén a kolize beze změny.

Verze 6.18-132: vlastní model J. Božana 3129–3130 s terakotovým členěním fasády, světlými okenními pásy a samostatnými detaily ploché střechy. Sousední křídla, terén a kolize zůstávají beze změny. Zakryté detaily a vstupy nejsou přesnou kopií.

Verze 6.18-133: vlastní model J. Božana 3131–3133. Osmipodlažní zalomený dům má stupňovité červeno-světlé průčelí podle městského snímku, samostatné okenní pásy a členěnou střechu. Přesná podoba zakrytých vstupů a odvrácené strany zůstává orientační; terén a kolize beze změny.

Verze 6.18-134: osmipodlažní J. Božana 3134–3136 má vlastní okrovou jižní fasádu, červené boční čelo a tři střešní nástavby podle současných podkladů. Méně čitelné části a vstupy zůstávají orientační. Půdorys kolize, terén a sousední křídla beze změny.

Verze 6.18-135: vlastní osmipodlažní model severní části M. Chasáka 3145 na původním ověřeném půdorysu. Střecha vychází z ortofota, barevné členění východní strany z částečného leteckého snímku. Zadní fasáda a vstupy nejsou ověřené. Sousední části, terén a kolize beze změny.

Verze 6.18-136: vlastní model jižní části M. Chasáka 3146, se samostatně osazenými okny a střešním zázemím. Půdorys navazuje na 3145; méně viditelné fasády a vstupy zůstávají orientační. Terén, kolize a sousední části beze změny.

=== v6.18-137 ===
- Rubikovka: odstraněny příčné viditelné konce zábradlí a obrub přes napojení horních ramp a třídy T. G. Masaryka. Ochrana zůstává na volných hranách.
- Ocelová svodidla na mostních částech čtyř ramp jsou posunutá blíž ke kraji. Povrch vozovky, značení, terén, kolize a trasy jsou beze změny. Tato úprava neřeší dříve hlášené občasné propadávání.

=== v6.18-138 ===
- První úsek Hlavní třídy u Frýdy: místo rozpadlých a zdvojených kusů v závěru estakády je jedno souvislé středové svodidlo. Podélný tvar a konec podle ortofota; fyzika, trasy a stávající značení beze změny.

=== v6.18-139 ===
- Hlavní třída u Maryčky: zrno asfaltu plynule navazuje na původní povrch na obou koncích rozšířeného úseku. Šířky, jízdní pruhy, obruby, kolize a přístup do podchodu zůstaly stejné.

=== v6.18-140 ===
- U Frýdy vizuálně doplněny malé mezery v asfaltu u napojení rampy a hlavního pásu a u paty středového svodidla. Doplněné plochy jsou pod okraji původní vozovky, značení a kolize beze změny.

=== v6.18-141 ===
- Průběžný asfalt a okrajové značení na nízkých nájezdech Mostu Moravy a Slezska. Vozovka nenavazuje už jen rozostřenou texturou terénu. Skutečné mostní hrany, chodník, zábradlí a jízdní fyzika beze změny.

=== v6.18-142 ===
- Východ od Rubikovky: asfalt podél napojení ramp a přechodu mezi dvěma částmi mapy navazuje ve stejné šířce. U přechodu mezi sítěmi navazují i bílé okrajové čáry; střední pás, pruhy a fyzika beze změny.

=== v6.18-143 ===
- Herní výskok a ovladatelný padák. Vyhlídkové civilní letadlo zahájíš tlačítkem v herním HUD, bez nutnosti rozjezdu po ranveji. Za letu z letadla i stíhačky vyskočíš klávesou G, Mezerník otevře padák a WASD nebo šipky řídí klouzání. Při dosednutí na průchozí povrch se vrátíš k chůzi. G mimo let stále otevírá garáž.

=== v6.18-144 ===
- Žhavka Kufřík III: průsvitná kabinová skla s neoznačenou palubní deskou a volantem, sedadly a zadní lavicí. Za spodním čelním nárazníkem jsou zapuštěné clony. Svítilny, karoserie, zrcátka a jízdní vlastnosti zůstaly beze změny.

=== v6.18-145 ===
- Bavorák Prachopán V: průhledná kabinová skla, vlastní neznačková kabina s látkovými sedadly a palubní deskou, zapuštěné clony u předních otvorů a vnitřní podběhy. Parkovací místo posunuto asi o metr, aby zadní roh nekolidoval s vybavením náměstí. Vnější tvar, kola a jízdní vlastnosti zůstaly beze změny.

=== v6.18-146 ===
- Anenská 689 v Místku: vlastní 3D model výškového domu V-OS se 16 nadzemními podlažími. Dvě samostatné okenní fasády, dvojice balkónových řad s matným sklem, keramický sokl, vstupy a střešní nástavba. Proporce a orientace podle veřejných pohledů k rekonstrukci, barvy a prosklení ověřeny na fotografiích dokončené stavby z roku 2023. Sousední dům č. 690 a okolní chodníky nejsou součástí tohoto kroku.

=== v6.18-147 ===
- Anenská 690: samostatný model druhého věžáku, s teplejší fasádou, červenými pásy, žebrovanými balkonovými výplněmi a ustoupeným šedým přízemím. Vychází z jižního, východního a západního Street View ze září 2025 a z ortofota. Zakrytý vstup a část severního pohledu jsou přibližné. Anenská 689 a okolní chodníky nejsou přestavěné.

=== v6.18-148 ===
- První sdílený typ pro Slezskou: pilot č. p. 2887, devět podlaží namísto nízké generické budovy, hlavní uliční fasáda s geometrickou malbou, prosklenými lodžiemi a nízkou stříškou vstupu. Street View září 2025 + RÚIAN. Neověřené vedlejší fasády jsou zjednodušené, půdorys a kolize zůstaly beze změny.

=== v6.18-149 ===
- Řada sedmi panelových domů Slezská 2887–2893: společný vlastní model doplněn o dalších šest adres podle více zářijových Street View 2025 a RÚIAN. Červená a zelená střední sekce mají 7 podlaží, ostatní 9. Skutečné odstíny z ulice a odlišné provedení pásů lodžií; neověřené zadní fasády zjednodušené. Půdorysy, kolize a veřejná komunikace zůstaly beze změny.

=== v6.18-150 ===
- Další věžové paneláky VP-OS: Novodvorská 3061, Novodvorská 3062, Novodvorská 3064, M. Chasáka 3142, M. Chasáka 3149. Společná lehká geometrie na jednotlivých půdorysech, přizpůsobené fasády podle doložených uličních pohledů. Kolize a ulice beze změny.

=== v6.18-151 ===
- Rubikovka, přechod u T. G. Masaryka: chodce a auta na horním patře teď podpírá stejná horní síť, kterou hra vykresluje, i v několika dosud nespojitých okrajích. Dolní jízdní úroveň, vizuál a značení se nemění.

=== v6.18-152 ===
- Panelové sekce 3145, 3146: podle uličních podkladů upraveny přístupy a skutečné lodžie. Neověřené detaily se nepovažují za přesnou rekonstrukci; kolize a registrovaný půdorys zůstaly beze změny.

=== v6.18-153 ===
- Jana Čapka 3081–3084: čtyři objemové vstupy s hnědými sedlovými stříškami, opravené barvy schodišťových pruhů a rytmus oken u západní fasády. Čelní balkony jsou pouze na oddělené 3080, která zůstala nedotčená. Zadní fasáda nebyla v této verzi měněna.

=== v6.18-154 ===
- Pekařská 3123–3124: uliční strana má skutečné prosklené lodžie v doložené poloze a dva objemové vstupy. Dvorní strana zatím zůstává přibližná.

=== v6.18-155 ===
- Pekařská 3125–3128: podle uličních záběrů doplněna zasklená objemová lodžie, zdivo v soklu, krémový parter a skutečně viditelné vstupy s cihlovými stěnami. Přesná úprava dvorní fasády a nezakresleného jižního vstupu zůstává otevřená.

=== v6.18-156 ===
- J. Božana 3129–3130: dva stavebně odlišené vstupy se třemi schody, tři západní sloupce zapuštěných lodžií a okrovo-terakotové fasádní členění podle uličních snímků. Východní fasáda zůstává beze změny.

=== v6.18-157 ===
- J. Božana 3131–3133: salmonovošedá uliční fasáda, čtyři sloupce modelovaných lodžií, skutečné hnědé vstupy se schodišti a parapetní zábradlí. Neověřený případný další vstup a dvorní strana zůstávají beze změny.

=== v6.18-158 ===
- J. Božana 3134–3136: vlastní model jižní fasády se třemi skutečnými vstupy u chodníku, nízkými nájezdy, zapuštěnými lodžiemi a hnědým soklem. Neověřená dvorní strana a herní kolize zůstávají beze změny.

=== v6.18-159 ===
- Pekařská 3120–3122: skutečné uliční vstupy, úzké pásy schodišťových oken a objemové prosklené lodžie podle panoramat. Dvorní fasáda a kolize nezměněny.

=== v6.18-160 ===
- Novodvorská 3050–3053: čtyři věžáky se společným konstrukčním typem, ale vlastními fasádami, geometrií lodžií a doloženými vstupy. Dvorní částečně zakryté strany jsou přibližné; každá stavba používá původní půdorys a kolizní hranice.

=== v6.18-161 ===
- Jana Čapka 3085 a 3091: dva vlastní osmipodlažní modely s rozdílnými barvami a zapuštěnými uličními lodžiemi podle panoramat. Dvorní vstupy z dostupných záběrů ověřit nešlo, nejsou domyšlené. Zachován půdorys i schválený model 3080.

=== v6.18-162 ===
- M. Chasáka 3137–3140: čtyři samostatné osmipodlažní paneláky, zapuštěné lodžie, čtyři doložené nízké vstupy a odlišné fasádní vzory podle panoramat. Dvorní strany neověřené, půdorysy a kolize nezměněny.

=== v6.18-163 ===
- Jana Čapka 3080: na západní fasádě dvě řady po osmi zapuštěných lodžiích, růžový pás a krémová fasáda podle září 2025. Hnědý vchod na stejném panoramatu patří sousednímu domu 3084; na 3080 není přidaný. Přesná poloha vstupu 3080 z dostupných záběrů nepotvrzena. Půdorys i kolize beze změny.

=== v6.18-164 ===
- M. Chasáka 3147–3148: dva nové osmipodlažní modely s doloženými západními vstupy, barvami a prosklením schodiště podle panoramatu ze září 2025. Opačná fasáda a poloha lodžií dosud neověřeny. Půdorysy a kolize nezměněny.

=== v6.18-165 ===
- Novodvorská 3065–3067: tři osmipodlažní sekce, tři severní vstupy a zeleno-krémovo-okrová fasáda podle září 2025. Zadní fasáda zatím provizorní; poloha lodžií nepotvrzena. Půdorysy a kolize nezměněny.

=== v6.18-166 ===
- Novodvorská: úzké schodišťové výstupky ve sledovaném úseku už nepoužívají starou texturu. Široká průčelí, půdorysy a kolize zůstaly nedotčené.
- Jana Čapka 3080: opravené čtyři sloupce uličních oken, šířka dvou lodžiových pruhů a odstíny omítky podle přímého pohledu ze září 2025. Polohu skutečného vchodu se nepodařilo ověřit, posun není součástí opravy.

=== v6.18-167 ===
- Výkon: vzdálenější objekty se zapínají při přiblížení, s delším dohledem při letu a zachovanou mapou. Méně stromů ve všech třech plošných sadách, stromy v menších skupinách a vzdálené kmeny skryté. Vysoká používá lehčí stíny v blízkém okolí, Výkon/Střední zůstávají bez dynamických stínů. Ptáci jsou pouze poblíž na Střední/Vysoké.
- Rozmístění budov, datum, auta, postavy, trasy, kolize a herní logika nezměněny.

=== v6.18-168 ===
- M otevírá plochou 2D mapu s polohou hráče a interaktivními značkami míst, obchodů a misí. Posun přetažením, zoom kolečkem a tlačítky, názvy při najetí nebo klepnutí. Za otevřenou mapou hra nevykresluje 3D svět.

=== v6.18-169 (Letadla a padák) ===
- Tlačítko Vyhlídkové letadlo je pryč. Civilní stroj najdeš přímo ve městě; hledej značku L na mapě M. V = vrtulník, S = stíhačka.
- E nastoupit do civilního letadla nebo vrtulníku, F do stíhačky. G vyskočit za letu. Ve volném pádu Mezerník otevře padák, při nízké výšce se otevře automaticky.
- Padák: A/D zatáčení, W rychlejší let, S přibrzdění a těsnější zatáčení. Vidíš zvolenou herní postavu, ne náhradní model.
- Stíhačka: S zvedá příď, W ji sklápí. Šipky zůstávají beze změny.

=== v6.18-170 (Semafory, první etapa dopravy) ===
- Kontrastnější aktivní světla, včetně hlav nad vozovkou; vypnuté čočky už nesvítí kvůli slučování modelů.
- Běžná auta v provozu brzdí před nevolným signálem podle stejné fáze jako světlo, i přes krátké spoje mezi silničními úseky. Světla a jízdní logika autobusů se ověřují odděleně.

=== v6.18-171 (První úsek D48) ===
- Jeden ověřený úsek západně od města po obou vozovkách. Zpevněná vnější krajnice a vnitřní okraj odpovídají šířkovým vzorkům z ortofota ČÚZK: uprostřed upraveného úseku je zpevněný pás široký přibližně 11 m v každém směru včetně krajnice.
- Světlý beton, krátké příčné spáry a bílé čáry přecházejí na dosavadní vozovku. Povrch používá šedotónové zrno odvozené ze silniční sady Unka II (CC BY 4.0, zdroj v kreditech v91); dráha a čáry jsou místní vlastní geometrie.
- Terén, osy silnic, počet průběžných pruhů, nájezdy mimo pilot a trasy provozu se nemění. Nejde o kompletní úpravu D48 nebo D56.

=== v6.18-172 (Zastávky Anenská) ===
- Podle ortofota ČÚZK doplněny zpevněné zastávkové plochy a bílé klikaté čáry na obou stranách Ostravské. Zrna ploch jsou odvozena ze silničního balíku Unka II, CC BY 4.0 (viz kredit v91); rozložení značení odpovídá místnímu podkladu.
- Přechod má dvě samostatné skupiny pruhů oddělené středovým ostrůvkem. Jde o geometrii povrchu, ne nový semafor. Trasy, polohy zastávkových bodů a jízdní řády linek 302, 306, 307, 309 a 310 zůstávají beze změny. Tato verze nezavádí zajíždění autobusů do zálivů ani jejich čekání na červenou.

=== v6.18-173 (Autobusy a semafory) ===
- Autobusy na trasách odvozených z herní silniční sítě používají řazené stopčáry podle skutečného směru hran, stejně jako běžná auta. Za červené i oranžové čekají před čárou s dveřmi zavřenými; pokračují na zelenou bez skoku po trase.
- Publikovaná GTFS data, mapové zastávky a trasy se nemění. Odjetí od červené může vytvořit herní provozní zpoždění. Pokud trasa nemá vazbu na směrové hrany (externí GTFS shape), neodhadujeme semafory podle samotné blízkosti. Najíždění do zálivů není součástí tohoto kroku.

=== v6.18-174 (Civilní vozový park) ===
- Běžný provoz, civilní parkoviště a civilní auta v misích používají stejné čtyři odznačkované karoserie jako garáž: Žhavka Kufrožrout, Větrovoz Brok GT, Žhavka Kufřík III a Bavorák Prachopán V. Jedou i s odlehčenými, původní siluetu zachovávajícími modely; při nástupu dostaneš plný odpovídající model.
- Garáž už nenabízí starší náhradní Superb, Passat a Bourák. V garáži zvol auto klávesami 1–4, motorku klávesou 5. Motorka, policejní a hasičská vozidla mimo civilní nabídku zůstávají. Kredity importovaných aut zůstávají v původních částech README a v kreditech hry.

=== v6.18-175 ===
- Frýdek, autobusové nádraží: východní odstavná plocha a dva bílé přechody u nástupišť podle ortofota ČÚZK. Beze změny tras, jízdních řádů a automatického zajíždění autobusů.

=== v6.18-176 ===
- Rubikovka: lokální spoj horní vozovky TGM u severozápadního přechodu. Spodní průtah ani dopravní trasy se nemění.

=== v6.18-177 ===
- Bourák Hrom ’69 (Camaro) je znovu hratelný v garáži na Zámeckém náměstí, volba 6. Motorka zůstává na 5, ostatní civilní provoz se nemění.

=== v6.18-178 ===
- Rubikovka: 13 pruhů severní zebry na TGM znovu zaměřeno podle ortofota ČÚZK; pod oběma konci navazuje skutečná horní vozovka. Spodní průtah ani dopravní režim se nemění.

=== v6.18-179 ===
- Průjezdní autobus 307 zajíždí do původního autobusového nádraží po vyhrazeném jednosměrném okruhu. Při obsazení úzkého sektoru čeká před ním, dveře zůstávají zavřené. Trasy ostatních vozidel i publikované časy beze změny. Není to ještě animované samostatné zajetí k obrubníku.

=== v6.18-180 | D48, betonový úsek před křížením s D56 ===
Na dvou oddělených pásech upraven měřený západní úsek: po dvou průběžných pruzích, zpevněné krajnice, bílé značení a betonové spáry. Jízdní směry a síť se nemění. Úprava končí před křížením s D56; neplatí pro celý obchvat.


=== v6.18-181 | D56, západní most nad D48 ===
Západní větev je výškově oddělená od obou pásů D48. Mostní kolize sleduje skutečný oblouk
a navazuje na nájezdy. Výškový profil je herní rekonstrukce, nikoli stavební zaměření.
Bez změny jízdních směrů, tras, jízdních řádů nebo sousedního mostu K Olešné.

=== v6.18-182 | D48 pod západní větví D56 ===
Na dvou pásech navazuje betonová vozovka a krajnice průběžně z v180 až za první most.
Úprava končí před dalšími odbočovacími větvemi; výškový profil horního mostu se nemění.


=== v6.18-183 | Svodidla nájezdů a sjezdů u Frýdy ===
Kolize aut podle viditelných ocelových svodidel u Frýdy, se skutečnými mezerami v nájezdech.
Test počítá půdorys auta a výšku jízdní úrovně, takže místní zábrana neblokuje silnici pod sebou.


=== v6.18-184 | Most K Olešné nad D48 ===
Silnice a pěší část mostu mají společný výškový profil s vlastní šířkou a zábranami.
Pod mostem zůstávají oba směry D48 a větev od D56 na spodní úrovni.
Poloha vychází z ortofota; výškový profil je herní rekonstrukce, nikoli stavební zaměření.


=== v6.18-185 | D48, betonové pásy u mostu K Olešné ===
Povrch a krajnice navazují z v182 na oba třípruhové úseky s dvěma řadami přerušovaného značení.
Pracovní rozsah končí u asfaltových vložek dál na východě. Samostatné šrafování obou odbočovacích klínů sem nespadá.


=== v6.18-186 | Odbočovací šrafy u mostu K Olešné ===
Přidány samostatné severní a jižní klíny a upraveny stopy dvou větví podle ortofota.
Oba jednosměrné spoje si ponechávají původní krajní uzly. Šrafy nejsou překážka a vynechávají jízdní stopy.


=== v6.18-187 | První rozhovory ve městě ===
Y nebo tlačítko v blízkosti postavy: nádraží, náměstí, bazilika, hlídka.
Dar 5 Kč pouze po zvolení a při dostatku peněz, uložený bez opakovaného odpočtu.
Titulky fungují bez sítě; hlas jen pokud má zařízení dostupný místní český hlas.


=== v6.18-188 | Směr pohybu postav ===
Při pohledu ze třetí osoby se postava bez míření obrací do směru skutečné chůze.
Při míření sleduje kameru a při couvání přehrává kroky obráceně.
Běžící policisté a hasiči se vizuálně stáčejí ve směru pohybu. Beze změny ovládání a herní fyziky.

=== v6.18-190 ===
- Novodvorská 3068–3071: čtyři osmipodlažní sekce, vstupy a severní šedo-béžová fasáda ověřené v panoramatu ze září 2025. Zadní fasáda zůstává provizorní. Půdorysy a kolize nezměněny.

=== v6.18-191 ===
- Pekařská 3116 a 3117: dvě osmipodlažní budovy se samostatnou barevností (broskvová a červeno-fialová), po třech sloupcích prosklených lodžií a vlastních uličních vstupech podle panoramat září 2025. Zadní fasády prozatím zjednodušené, půdorysy a kolize beze změn.

=== v6.18-192 ===
- Slezská 2898–2900: dva evidované domy, tři uliční sekce, podle září 2025 sedm a devět podlaží, mozaika omítek, široká schodišťová okna a tři vstupy. Dvorní strana provizorní, podzemní garáž a reklamní plochy bez změny. Půdorysy i kolize zůstaly.

=== v6.18-193 ===
- Novodvorská 3063, 3072–3073 a 3074–3075: tři evidované domy, devět mapových segmentů. Žluto-okrová, zelená a šedožlutá uliční průčelí, prosklené zapuštěné lodžie a vstupy podle září 2025. Odvrácené strany zjednodušené, povrchy, schody a kolize beze změny.

=== v6.18-194 ===
- Uliční fasády Jana Čapka 3077–3079, 3086–3088, 3089–3090, 3092–3094 a 3097–3099 s Novodvorskou 3076 podle panoramat září 2025. Patnáct mapových segmentů rozdělených do pěti evidovaných domů, upravených stejnou geometrií s více ověřenými barevnými variantami. Zadní fasády zjednodušené, půdorysy, zem a kolize nezměněny.

=== v6.18-195 ===
- Frýdek: dvě adresně ověřené fasády Radniční 21 u Zámeckého náměstí. Průběžné okenní parapety, okenní rytmus po obou stranách, prosklené nároží s kamenným soklem a lomenou markýzou, individuální nápisy podle panoramatu září 2025 i adresy provozovatele. Tvar střechy a půdorys původní, tašky barevně sjednocené na pozorovanou hnědošedou.
- Místek: náměstí Svobody č.p. 48, tvar malého centrálního atikového štítku, vystouplá štuková výzdoba, profil římsy a středních pilastrů podle fotografie Vojtasekd ze 17. 9. 2026. Stará okna a vstupy, reálné průchody i kolize beze změny.

=== v6.18-196 ===
- Frýdek, Zámecké náměstí č.p. 24 a 25: nové prostorově členěné uliční fasády podle září 2025, odlišná podlaží a okenní rytmus, štuková výzdoba, parapety, vstupy a výlohy. Beze změny půdorysů a tvaru střech.
- Místek, náměstí Svobody č.p. 4: světle zelenošedá čelní fasáda včetně čtyř kompozičních os, dvojice oken pod společným nadpražím, nízkých půdních oken, ostění a širokého zavřeného vstupu podle fotografie ze 17. 9. 2026. Střechy, průchody a kolize sousedů beze změny.

=== v6.18-197 ===
- Infocentrum Frýdek, Zámecké náměstí 1257: bílé uliční průčelí, dvě široké hnědé okenní skupiny na každém patře, tři odlišené otvory v přízemí a nápis INFO podle září 2025.
- Infocentrum Místek, náměstí Svobody č.p. 6: čtyři kamenné archivolty se štukovými klenáky podle městské fotografie z otevření roku 2024. Původní výplně, veřejné průchody a střecha zůstaly; interiéry nebyly zpřístupněny.

=== v6.18-198 ===
- Frýdek, Radniční 2: dvě navazující průčelí včetně odbočky na Farní, rozvržení pěti a tří okenních os, dlouhé parapety, šedý kamenný parter a skutečné nárožní výlohy. Zářijové panoramatické snímky 2025 a současný kontakt provozovatele potvrdily název prodejny. Půdorys, střecha a průchozí prostor u nároží zůstaly beze změny.

=== v6.18-199 ===
- Frýdek, Farní 17: čtyřosé pozdně historizující uliční průčelí podle zářijového panoramatu 2025, dva odstíny růžové a zelenošedá podezdívka, vytažené římsy a štukové girlandy. Sedm velkých oken, čtyři nízká půdní a průčelní zavřené dveře s lehkou mřížkou. Šedá sedlová střecha s podélným hřebenem a zachovanou uliční římsou podle ortofota ČÚZK 2024–2025.
- Místek, náměstí Svobody č. 13 na rohu Štursovy: krátké uliční zelené průčelí, čtyři horní okna a sjednocená výzdoba dvou stran nároží podle městské fotografie 2026. Zadní trakt, pěší plocha a provoz beze změny.

=== v6.18-200 ===
- Místek, náměstí Svobody č. 2: nové členění profilů a skutečné malé balustrády pod trojicí oken, kamenné díly oblouku a dochovaný nápis FOTO podle dokumentace města z května 2026.
- Č. 14: půlkruhové štuky a kamenné zakončení dvou podloubí, doložené stejnou fotogalerií. Původní tvar otvorů, hloubka, celý existující pěší průchod a střecha zůstaly.

=== v6.18-201 ===
- Frýdek, uliční průčelí čtyř domů Radniční 1241, 1239, 1238 a 1237: dvě barvy uličního soklu, jednotlivé rytmy oken a římsy, tvar štukové výzdoby č. 1238 a půdní okenní řady 1238/1237. Podle dvou panoramat září 2025, párové porovnání ze stejné kamery. Nápisy Klenoty MK Aurum a U lampy mají doloženou adresu a podobu. Bez změny půdorysů, střech, dvorních stran, dílčích provozoven a průchodnosti.

=== v6.18-202 ===
- Frýdek, magistrát Radniční 1149: dvě uliční průčelí, samostatné okenní šambrány, spodní kamenné ostění, zavřené dřevěné dveře s nápisem nad nimi a geometrický štít s balustrádou podle září/října 2025. Beze změny půdorysu, přístupových cest, provozu, schodů či neveřejného interiéru.
- Místek, zadní trakt u ZUŠ směrem na Starou cestu (47659058): tmavá valbová střecha podle ortofota ČÚZK a městského leteckého snímku. Nová střecha je přesně uvnitř obrysu traktu, sousední dvě červené střechy i škola zachovány. Výška krovu je modelová.

=== v6.18-203 ===
- Frýdek, šedé křídlo magistrátu č. 1148 z Těšínské: cílená úprava viditelného průčelí, kamenný sokl, světlé lizény v jednotlivých osách, mříže v nižších oknech, vystouplý zavřený portál a stylizované barevné prosklení. Podle tří panoramat z října 2025. Není úpravou všech stran historického komplexu. Bez změny půdorysu, střechy nebo šířky pěších a jízdních tras.

=== v6.18-204 ===
- Frýdek, opravené uliční průčelí Těšínská 1166: devět horních a osm spodních oken, tři středové oblouky, světlé štuky, skutečný vystouplý balkón a manuální červená valba s mansardovým středem nad římsou. Podle městských fotografií po opravě 2024, Street View září 2025 a aktuálního ortofota. Nezasahuje do přístupů, dopravní logiky, dvora ani interiéru.

=== v6.18-205 ===
- Místek: Český dům na Hlavní třídě 113 podle skutečného stavu 2025 a leteckého snímku ČÚZK. Jižní a západní průčelí, zdobené nároží s dvojicí štítů a členěná střecha historického domu. Beze změny půdorysu, dopravních vrstev a kolizí. Vstup zůstává uzavřený, bez budoucí přístavby a dočasných reklam.

=== v6.18-206 ===
- Lávka u Sokolíku mezi Smetanovými sady a Svatoplukovou: tři pole, dva pilíře, tenká betonová mostovka s mírným průvěsem, zábradlí s jemnou výplní a světlým pruhem v madle. Stejné nástupy a pěší/cyklistický režim; nezměněny jízdní pruhy ani trasy.

=== v6.18-207 ===
- Frýdek, Těšínská 1167: nízký sousední dům má skutečnou zaoblenou cihlovou část, ostění a kamennou podezdívku, tmavou omítku, dveře pod římsou a oválné okno ve štítu. Podle Street View září 2025 a ortofota ČÚZK, zachovaný půdorys a chodník. Boční a zadní strany mají základní hmotu, ne ověřený detail fasády.

=== v6.18-208 ===
- Frýdek, Těšínská 1165: přízemní uliční stěna se čtyřmi dvojitými okny, tmavým dřevem, jemnými stopami stáří v bílé fasádě a odlišnými odstíny pálených tašek na uličním a zadním svahu. Podle Street View září 2025 a aktuálního ortofota. Uliční strana a střecha, nehádá vstupy ze dvora.

=== v6.18-209 ===
- Místek: kino Vlast na Hlavní třídě 112 má členěné dvojité prosklené dveře, obloukový nadsvětlík, sloupky fasády a skutečnou prostorovou geometrii nápisu NOVÁ SCÉNA VLAST podle fotografie města z vydání 3/2026. Plakáty jsou pouze původní ilustrační tvary. Beze změny půdorysu, přístupů a již dříve modelovaného bočního vstupu.

=== v6.18-210 ===
- Místek: bývalá Národní záložna v Palackého 133 má nové průčelí k Hlavní třídě i vstup z Palackého, čtyři stylizované kamenné sochy, tři výšky říms, mříže, členěná okna, vyšší nárožní objem a šikmou střechu. Podle stavu září 2025, nikoli podle projektu budoucí galerie. Nápis bývalé banky je jen historický detail na dveřích. Chodníky a půdorys kolize zachovány.

=== v6.18-211 ===
- Frýdek, Těšínská 1083: bývalá textilní škola má modelované průčelí v pískové barvě, tmavá členěná okna, veřejný vstup a šedou plechovou střechu. Podle městských fotografií z roku 2024, Street View září 2025 a ortofota. Nemění se okolní chodník, dopravní značení, zastávka ani trasy MHD.

=== v6.18-212 ===
- Frýdek, dlažba u Těšínské 1083 a napojení veřejného příchodu na dosavadní chodník. Nízké optické lemování záhonů navazuje na již použitý terén. Žádné zásahy do vozovky, zastávky, kolizí nebo jízdních řádů.

=== v6.18-213 ===
- Frýdek, Těšínská 1083: dvě zakřivené betonové zídky kolem veřejného předprostoru a dřevěná sedátka. Kolize jen na hranách zídek, volný přístup k hlavnímu vstupu a stávající chodník. Stav podle městské fotodokumentace ze září 2025; vozovka, zastávky a trasy MHD nezměněny.

=== v6.18-214 ===
- Frýdek, bývalá tkalcovna na Těšínské 2292: pět a sedm okenních os na dvou pohledových průčelích, cihlové záklenky a kamenické přízemí, tmavá valba, modelované výplně oken a nárožní atika. Zdroj Street View a městská fotodokumentace září 2025. Nejsou upraveny přístupy a průjezdnost, budoucí bulvár ani zastávky.

=== v6.18-215 ===
- Frýdek, vizuální oprava zastávkového pásu u Těšínské 1083 podle stavu v září 2025: světlejší betonové desky, příčné spáry a bílé vyznačení. Pěší cesta, povrch pro fyziku, poloha zastávky, provoz a jízdní řády zůstávají beze změny.

=== v6.18-216 ===
- Místek, náměstí Svobody 33: přeneseno označení Dárkové síně ze zadního polygonu na doložené čelní průčelí. Čtyři okenní osy a půdní polopatro, štukové nadokenní lišty a kamenné ostění; původní průchozí prostor mezi oběma oblouky a sousedními domy zůstává stejný.

=== v6.18-217 ===
- Místek, kašna na náměstí Svobody: osmiboká kamenná nádrž, dva stupně, obelisk, čtyři výtoky, pohyblivá voda a kamenný prstenec podle městské fotografie 2026. Pouze nádrž má novou fyzickou kolizi; okolní náměstí, doprava a Mariánský sloup nejsou změněné.

=== v6.18-218 ===
- Místek, Rundtův dům (někdejší kavárna Avion) na Hlavní třídě 96: dvě uliční strany, členěná nároží, stříbrošedá kupole, modelovaná sdružená okna, oblouky v přízemí, subtilní figurální opory a šedá střecha. Vychází z dochovaných venkovních snímků ze září 2025, nezahrnuje dočasné lešení, interiér ani současného nájemce. Žádné zásahy do okolních veřejných cest.

=== v6.18-219 ===
- Frýdek, Zámecká 52 u Hluboké: uliční strany podle dokumentovaného stavu ze září 2025. Ochranná síť a boční plachta, oprýskané zdivo, různě uzavřená okna i dveře, zachovaný půdorys a chodníky. Bez replikačních plakátů, interiéru nebo tvrzení o budoucí rekonstrukci.

=== v6.18-220 ===
- Frýdek, Zámecká 54 a 55: sousední průčelí podle září 2025, reliéfy, tmavé okenice, zavřený zapuštěný portál, mříže a barevně členěné střechy podle ortofota. Půdorysy, ulice a chodníky beze změny.

=== v6.18-221 ===
- Frýdek, Zámecká: u zámku má ověřený úsek skutečný asfalt s bílými krajovými čarami; Hluboká i krátké vyústění na náměstí zůstávají žulové. Malovaný povrch, žádné změny fyziky, směru ani tras autobusu.

=== v6.18-222 ===
- Frýdek, třída T. G. Masaryka 1147: uliční strana městského domu s Radhoštěm. Secesní výkladce, kovová markýza a vývěska, rastrovaný sokl a dvě řady oken s ornamenty. Dvůr, střecha, interiér a fyzika beze změny.

=== v6.18-223 ===
- Frýdek, třída T. G. Masaryka 1146: žluté průčelí vedle Radhoště, čtyři horní okna, zapuštěné dřevěné dveře, odlišené výkladce, označení Oční Centrum a Výběrová káva na správné straně. Půdorys, střecha a terén beze změny.

=== v6.18-224 ===
- Frýdek, před Radhoštěm a č.p. 1146: vzhled navazujícího asfaltového chodníku, trávy a odbočky směrem k přechodu podle 09–10/2025. Fyzika a trasy MHD stejně jako předtím.

=== v6.18-225 ===
- Frýdek, Radhošť 1147: dřívější generická červená valba nahrazena podle ortofota a panoramatu členěnou světle šedou střechou s tmavšími vystupujícími partiemi. Zachován průčelní datum a půdorys. Nejde o stavební zaměření.

=== v6.18-226 ===
- Místek u Avionu: boční nástup a úzký chodník podél domu v žulových kostkách, tráva mezi chodníkem a Hlavní třídou, nízké železné zábradlí jako fyzický okraj bez uzavření pěší cesty. Vozovka a terén beze změny.

=== v6.18-227 ===
- Místek, Sokolík na Hlavní třídě 109: kamenné přízemí, dřevěné hrázdění, zasklený zahradní balkon, vyřezávaný centrální štít a dva menší štítky. Navazuje na stávající veřejné cesty; kolizní stopa domu zůstává uzavřená.

=== v6.18-228 ===
- Místek u Sokolíku: doložený veřejný pěší pás kolem zahrady, plocha před domem a jednoduché venkovní posezení. Malá vedlejší budova má neutrální povrch bez neověřených obchodních výloh. Půdorysy, terén a trasy stejné; stoly se nacházejí mimo hlavní osu cesty.

=== v6.18-229 ===
- Frýdek, první ověřený úsek zídky v zákrutě Zámecké u zámku: kamenná spodní část, světlé pilíře a železné výplně s funkčním okrajem mimo silnici. Trasy, šířka jízdního pásu a fyzika stávajících povrchů neměněny.

=== v6.18-230 ===
- Frýdek, Zámecká 56: dvojice uličních fasád, dvě řady bílých oken včetně rohového, prosklené dřevěné dveře, sokl a tmavá střecha s dvěma světlíky. Nápis doložený výhradně podle panoramatu z 9/2025 a provozovatele. Beze změny půdorysu, uličních povrchů a kolizí.

=== v6.18-234 ===
- Frýda: krátký duplicitní okraj připojovací rampy ve společném jízdním prostoru nadále neblokuje levý jízdní pás. Ochranné prvky na skutečné vnější hraně zůstávají.

=== v6.18-235 ===
- Místek na Poříčí: doplněno značení cyklotrasy 59 u staré červené lávky.
- Frýdek, Zámecká u č.p. 56: doplněna oblouková kamenná pěšina, odlišný povrch u rohových dveří a severní parkovací kapsa.
- Vozovky, jízdní řády a kolize beze změny.

=== v6.18-236 ===
- Poříčí u červené lávky: odstraněny tři chybné snímkové vzorky korun ze středu dlážděné cyklostezky. Skutečné stromy po stranách zůstávají.

=== v6.18-237 ===
- Frýda: u východního rozdělení odbočky jsou odstraněné pouze vnitřní úseky svodidla v ploše souvislého jízdního pásu. Vnější ochrana zůstává.

=== v6.18-238 ===
- Sady Bedřicha Smetany: podle městských snímků z května 2026 přestavěn hudební altán. Půdorys zachován, otevřené pódium s čelními schody, šedou osmibokou střechou a zeleným zábradlím.

=== v6.18-244 ===
- Rubikovka: navázaná horní pěší opora u dvou značených přechodů, bez změny dolního průjezdu.

=== v6.18-245 ===
- Rubikovka: sjednocený horní asfalt a čtyři ramena dvou přechodů ze zdrojové modulární sady. Trasy, šířky a kolize beze změny proti předchozí verzi.
- Large modular pack of Russian roads – Unka II, CC BY 4.0, https://sketchfab.com/3d-models/large-modular-pack-of-russian-roads-9fd19243e4fe4ddaaa627551477a9e27 . Přizpůsobena barva pruhů, rozměry a projekce modelů na herní geometrii.

=== v6.18-246 ===
- Povrch ze stejného zdrojového asfaltu na dvou větvích Hlavní třídy mezi Rubikovkou a estakádou. Výšky, silniční profil, značení, svodidla a fyzika beze změny.

=== v6.18-247 ===
- Navázání obou směrů Hlavní třídy přes most přes Ostravici a po vnitřních pozemních úsecích Místku. Použita geometrie Road2x2 z originální sady na ověřených mostovkách, stejný asfalt i na terénní vrstvě.

=== v6.18-248 ===
- Jemnější opakování původního asfaltového zrna bez umělých podélných pásů; stejný postup pro pozemní a mostovkové díly. Fyzika a značení beze změny.

=== v6.18-249 ===
- Rubikovka: odstraněný místní falešný hrb na dolní západní vozovce. Opravený jediný výškový bod terénu uvnitř již zaměřeného jízdního pásu, bez změny sousedních nájezdů nebo výšky přechodů nahoře.

=== Opravný build u Frýdy (výchozí v6.18-249) ===
- Hlavní třída u Frýdy: doplněna lokální opora a povrch u mezery pod betonovým děličem mezi oběma jízdními pásy.
- Navázán oddělený pravý chodník a jeho vnější modré zábradlí. Trasy MHD, jízdní řády a koleje beze změny.
- Toto je opravný build nad zachovanou verzí v249. Neobsahuje pozdější úpravy mezi v250 a v294, mimo jiné novější práce na Revoluční, u Dobrovského a v napojení na Slezskou. Nejde o vydání v294.
- Po rozbalení spusť SPUSTIT_HRU.cmd ve Windows, případně celý obsah nahraj na vlastní webhosting. HTML musí mít vedle sebe složku fm-data.


=== REVIZE SILNIČNÍCH MOSTŮ – 8. 12. 2026 ===
- Aktualizovaná kolizní geometrie generických silničních mostů ve vnější
  mapě podle skutečných asfaltových segmentů; odstraněna přímá fantomová
  kolizní plocha přes celý OSM úsek.
- Opravené indexování výškových profilů silnic po jednotlivých dílech,
  plynulé nájezdy a výběr výšky pro vozidla; doplněna ochrana před NaN
  v profilu vybraných silničních mostů přes potoky.
- Výsledek automatických kontrol a přesná omezení jsou v souboru
  KONTROLA_SILNICNICH_MOSTU.txt; seznam mapových mostních ID v CSV.
- Test v grafickém prohlížeči byl v tomto prostředí zablokován;
  neprohlašujeme úspěšné projetí všech mostů ve hře.
- Pozor: i tato revize vychází z dodaného opravného buildu v6.18-249,
  ne z pozdější větve v294.

2026-12-09 – Riviéra: import 43 modelů, viz IMPORT_RIVIERA.txt. Předchozí opravy mostů zachovány.

=== 2026-12-09 Anenská ===
21 modelů Anenské (34 RÚIAN, 62 adres), nahrazeno 34 původních staveb v základní mapě. Riviéra a opravy mostů zachovány. Originály v panelaky-anenska, import v tools/import_anenska.py. Výška pivotu podle herního terénu. Kolize podle dodaných půdorysů včetně zastavěné parcely AN-811. Vizuální a FPS test není proveden.
