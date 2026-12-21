# MAČKEJ F-M – Render Pilot 1 (18. 12. 2026)

Výchozí kompletní build: MACKEJ-FM-2026-12-18-ZAMECKA.zip.
Rozbal do samostatné složky, spouštěj Frydek-Mistek.html nebo SPUSTIT_HRU.cmd.
Zachovej složku fm-data. Původní ZIP nepřepisuj.

## Ovládání
- Grafika / Q: původní režimy Výkon, Střední, Vysoká.
- Auto FPS: adaptivní rozlišení, zapnuto výchozí. Měří celé snímkové intervaly v aktivní 3D hře; aktualizace cca po 2,5 s.
- Film: mírně teplejší denní světlo a vyváženější chladná výplň, mírný posun barvy oblohy a již importovaných fasád. Vypnutím se vrátí původní paleta.
- Vypnutí Auto FPS obnoví původní rozlišení zvoleného režimu.
- #pilot=0 nebo #q=0&pilot=0 na konci URL při načtení vypne oba pilotní prvky bez ohledu na uloženou volbu. Pro srovnání použij stejný režim q.
- Konzole: FM_RENDER_STATUS() vypíše FPS, relativní měřítko, režim, film, počet draw calls a trojúhelníků posledního renderu (ne celého světa).

Adaptivní měřítko začíná na 100 % původní volby, snížení po dvou měřicích oknech pod 30 FPS, zvýšení po třech oknech nad 45 FPS. Minimum 70 % lineárního rozlišení (49 % počtu pixelů). Měření je vypnuto v mapě, menu, garáži a skryté kartě; velké pauzy se nevyhodnocují. Nikdy nezvyšuje rozlišení nad původní grafický režim. CPU-bound výkon se tím nemusí zlepšit.

## Testy a regrese
- Node syntax všech inline scriptů ve změněném HTML a nové JS: PASS.
- tests/render-pilot.test.cjs: PASS (nízká/vysoká FPS, hysteréze, strop, minimum, pauzy, ruční režim).
- tests/render-pilot-integration.test.cjs: PASS (mock renderer s reálným vloženým controllerem, přepínače, návrat, diagnostika).
- SHA-256 porovnání 122 původních souborů: 121 shodných, pouze Frydek-Mistek.html změněno, 0 odstraněných. Geometrie, mapy, kolize, vozidla, fyzika a veškeré fm-data kromě nového modulu jsou zachovány.
- Reálný WebGL test: BLOKOVÁN. Chromium v lokálním testovacím prostředí nelze spustit (chybí jeho binární soubor); žádné skutečné FPS, herní screenshoty ani průchod dopravou nebyly potvrzeny. Proto pilot nikoli stabilní release.

## Ruční A/B akceptace na GPU
1. Původní ZIP a pilot rozbal odděleně. Stejná verze prohlížeče, velikost okna, q=0 a denní čas; stejné výchozí místo.
2. Zahřát 30 s; na pilotu zaznamenat FPS a rozlišení. Nejdřív Film vypnout, Auto FPS vypnout – srovnání s původním.
3. Film samostatně zapnout, projet náměstí, dopravu, mosty; M, garáž, pěší pohyb, interakce, letadlo a padák.
4. Auto FPS zapnout, zaznamenat stejnou trasu. Při zhoršení výkonu, chybě nebo viditelné degradaci vrátit vypnutím pilotu nebo použít původní ZIP.
5. Teprve po srovnání lze rozšířit vizuální změny nad rámec palety.

## Cílový grafický standard
Referenční výtvarná vizualizace je návrh budoucí podoby (není screenshot ani výsledek pilotu). První oblast je Zámecké náměstí; poté navazující Zámecká a centrum Frýdku, Místek, sídliště, doprava a okrajové čtvrti.
- Ponechat skutečné půdorysy, kolize, výšky, ovládání, dopravu a vazby modelů.
- Materiálové atlasy s jemnou omítkou, zdivem, střešní krytinou, dlažbou, vegetací a jednoduchou kontaktní AO; prioritně sdílené textury a existující shaderové cesty.
- Nejdříve zvýšit kvalitu materiálů a siluet u blízkých objektů; vzdálené zachovat/stávající LOD.
- Dávkování a culling už v kódu jsou: rozšiřovat až po zjištění konkrétního úzkého místa.
- Každá etapa samostatný ZIP, changelog, kontrola integrity a A/B měření. Bez výsledku na skutečné GPU nepovažovat za stabilní.
