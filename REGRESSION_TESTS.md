# Regresní testy 20. 12. 2026
| Kontrola | Výsledek |
|---|---|
| Render pilot jednotkové testy | PASS základ i kandidát; výstup stejný |
| Render pilot integrace s mock rendererem | PASS základ i kandidát; výstup stejný |
| Mosty: 147 záznamů, 366 segmentů, 226 polygonových testů, 1475 teselovaných testů | PASS základ i kandidát; výstup stejný |
| Dva nové GLB: SHA-256, transformace, UV, konečné hodnoty, indexy, skupiny, počty | PASS |
| Vytvoření obou skutečných THREE.BufferGeometry / Mesh v Node | PASS |
| Původní kolizní záznam (tentýž objekt), větev vypnutí, culling registrace, simulace selhání textury jednoho domu | PASS |
| Všechny tři inline JS skripty – node --check | PASS |
| Všech 126 původních souborů přítomno; SHA-256 všech kromě Frydek-Mistek.html beze změny | PASS |
| Plný WebGL, skutečné FPS, MHD, doprava, fyzika, pohyb, kolize ve hře, vizuální kontakt sousedů | NEPROVEDENO; chybí funkční Chromium binárka |
| Offline render izolovaného bloku – oba stavy | PASS; Blender, ne screenshot celé hry |
Příkazy: node tests/render-pilot.test.cjs; node tests/render-pilot-integration.test.cjs; node tests/square-block.test.cjs; node tools/overit_mosty.mjs.
Testy neprokazují bezchybný běh všech herních mechanismů. Půdorysy starých kolizí se úmyslně ponechaly, ale 94–95% IoU znamená lokální rozdíly; ověřit chůzí zejména vstupy. Nový kód nesnižuje rozlišení. 

## Blok 02
- PASS: testy square-block.test.cjs a square-block02.test.cjs — obě nové geometrie, 16bit index, invarianty atributů, přesné původní trojúhelníky ve vzdáleném indexu, sdílení BufferAttribute, přechod 160/135 m, fallback při porušeném LOD a původní kolizní objekt/index.
- PASS: původní render-pilot.test.cjs, render-pilot-integration.test.cjs, overit_mosty.mjs (stejný výstup včetně 1475 teselovaných testů).
- PASS: sousední společné hrany manifestů a geometrické řezy: 1248/1249 -0,001 m, 1249/1250 -0,002 m, 1250/1251 -0,002 m (15/15 vzorků na každou dvojici, záporná hodnota = překrytí). 1251/1253 rozdíl mezi hranou manifestu a původním půdorysem 0,121–0,123 m, neopraven v této etapě.
- PASS: vyhodnocení renderu před/po s č.p. 1247 a 1253 jako kontext; vzdálený LOD kontrolně zobrazen ve stejné bližší kameře. První agresivní varianta způsobila praskliny, zamítnuta. Finální indexový LOD neukázal tyto praskliny.
- NEPROVEDENO: reálný WebGL test FPS/hladkost přechodů, herní průchod/kolize, jízda a dynamické mechanismy. Výkon nelze prohlásit za zachovaný.

## Blok 03
- PASS všech pět Node testů v tests/ (včetně původních čtyř); nová geometrie, atributy, skupiny, přesný podvýběr trojúhelníků LOD, sdílené atributy, přepínání s hysterezí, fallback a stejný kolizní objekt/index.
- PASS overit_mosty.mjs: 147 záznamů, 366 segmentů, 226 polygonových testů, 1475 teselovaných testů.
- PASS geometrické příčné řezy spojů 1251/1253 (28,271 m) a 1253/1254 (28,363 m), 15/15 vzorků na každý, překrytí 1 mm. 1254/1255 starý půdorys odchylný o 0,129–0,134 m.
- NEPROVEDENO skutečné FPS, WebGL, praktický průchod, dynamická doprava, MHD, fyzika. Neprokazují zachování FPS.
- PASS: očištěný offline render před/po, stejná kamera a světlo, vizuální kontrola celé řady; materiálová aproximace a vzorek terénu, nikoli hra.
- PASS: SHA-256 porovnání souborů proti bloku 02. Z původních souborů se změnilo pouze HTML (registrace modelů/přepínače), LOD data a jejich generátor, sedm souborů vývojové dokumentace. Žádné původní silnice, doprava, fyzika či kolizní podklady se nezměnily.

## 20. 12. 2026 — ZAMECKE-BLOK-04-CHECKPOINT
- Import 1255 (BP-20194463 / BU.29274917) a 1256 (BP-20194471 / BU.29274918), 404,07285 m²; SHA-256 zdrojových GLB ověřeno importérem. Překryv půdorysů 94,52 % a 93,84 %. Celkem 8 domů, 1819,71245 m².
- LOD všech osmi: 156782 → 91974 trojúhelníků, 20 skupin v obou režimech. Původní kolizní index zachován; #squareblock=3 obnoví blok 03.
- Lokální vodorovné řezy spojů 1254/1255 a 1255/1256: 15/15 vzorků, překrytí 1,5 a 1,2 mm. Výškové kotvy terénu a vizuální návaznost zatím neověřeny.
- Šest Node testů a kontrola mostů prošly. Chromium WebGL2 context vrací null; Blender a @napi-rs/canvas nejsou dostupné. Render před/po, reálné FPS a praktický průchod neprovedeny. Nejde o dokončenou etapu ani stabilní verzi.
- Další běh: nejprve dokončit render a ověřit výškové napojení 1254–1256; potom 1257. Nepřepisovat blok 03 ani tento checkpoint.

## Blok 05
- PASS všech sedm Node testů před přidáním QA helperu; geometrie, LOD, fallback, kolizní index, výchozí a opt-in anisotropie.
- PASS kontrola mostů 147 záznamů, 366 segmentů, 226 polygonových testů, 1475 teselovaných testů.
- PASS světové řezy 1254/1255, 1255/1256, 1256/1257, 1257/1258 (výšky 44,5/46,5/48,5, 15/15 vzorků na každý společný spoj, překrytí cca 1 mm v testovaných řezech). Starý 1259 odchylka půdorysu 0,111–0,114 m. Nejde o praktický test kolizí.
- WebGL a FPS nelze změřit; chromium --version selhalo, /opt/codex/browsers/chromium a /usr/lib/chromium/chromium chybí. Běh plné hry neověřen.
- PASS deterministický test skutečného generátoru dlažby: shodný výstup dvou generování 128×128 (Node/canvas).
- SHA-256 proti 04: žádné změny původních fyzikálních, silničních, dopravních a kolizních dat; HTML, vizuální runtime, LOD a vývojové nástroje/dokumentace změněny.
- PASS závěrečné node --check všech skriptů HTML; sedm regresních testů a mosty po přidání diagnostického helperu. Shader/WebGL význam zůstává neověřen.

## GFX pilot
- PASS square-gfx.test.cjs: nezměněné vrcholy, indexy, normály, původní texturované UV, skupiny, pozice meshů, sdílený LOD, deterministická textura a ohraničené AO. Bez WebGL testu.
- PASS: všech devět Node testů včetně pilotu a kontrola mostů. Po úpravě bezperiodické mikrostruktury opakován test pilotu a syntaktická kontrola HTML. Reálné FPS a vzhled v WebGL neověřeny.

## GFX2 pilot
- PASS všech 10 Node testů, včetně square-gfx2.test.cjs: pouze RGB přesně vybraných 358 vrcholů, nezměněná geometrie, UV, skupiny, počet materiálů, sdílený LOD; opt-in stínů a denní/polohový přechod.
- PASS kontrola mostů (147 záznamů, 366 segmentů, 226 polygonových testů, 1475 teselovaných testů). Praktická jízda, WebGL a FPS NEOVĚŘENY: chybí Chromium binárka.
- Offline před/po má shodnou kameru a geometrii, profil světla aproximuje Blender, jeho vlastní stíny nejsou důkazem WebGL stínů ani FPS.

## GFX2-QA1
- PASS square-script-load.test.cjs: skutečné JS přiřazení a výběr HTML 1–6, 12 unikátních ID, původně registr 05 přepsán 06.
- PASS import_square_manifest.py --repack: hashová shoda všech 12 zdrojů a zabalených payloadů, LOD a soulad stavu. Nejedná se o benchmark FPS.

## 21.12.2026 — BLOK-07-TEST
- PASS skutečné načtení 7 bloků, 24 unikátních stabilních ID, hashové ověření, runtime Three.js export 24 meshů. FPS neověřeny.
- PASS všech 11 Node testů, kontrola mostů (147 záznamů, 226 polygonových testů). world.js a payloady bloků 01–05 byte-identické se základem. Blok 06 zachován z opraveného QA1.

## 21.12.2026 — ALL70-GFX3-TEST
- PASS registry 70 zdrojových a packed SHA, skutečné HTML pořadí všech 11 bloků, 70 unikátních ID. Node skutečná Three.js geometrie a LOD všech 70 prošly (offline). Export skutečných herních meshů včetně squareDetails a atlasu náměstí. Praktická jízda a FPS NEOVĚŘENY.

## ALL70-GFX4-TEST
- PASS audit_castle_roofs.py: 24 739 střešních trojúhelníků všech 3 texturovaných skupin LOD byte-shodných.
- PASS square-gfx4.test.cjs: stejné instance, barvy, trojúhelníky a batch count při zapnutí/vypnutí; rozměry a alfa krytiny shodné. 7 instančních dávek používá jednu sdílenou mapu.
- PASS square-gfx.test.cjs, square-script-load.test.cjs; GFX2 původní test selhal na zastaralém poli sourceColor, následně aktualizován k ověření proti materiálům GLB všech čtyř modelů a PASS (88 komponent, 1326 změněných kanálů). Nejde o GPU ani celý gameplay benchmark.
