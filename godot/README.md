# MAČKEJ F-M 2.0 • Frýdek

Samostatný prototyp pro Godot 4.7.2, renderer Compatibility. Výchozí hra v HTML zůstává samostatná. Prototyp se otevírá ze souboru `godot/project.godot`. Hotová sestavení běží bez editoru i bez přístupu k síti.

## Jak hrát

Začínáš na Zámeckém náměstí vedle kombíku. W, A, S, D ovládají postavu i auto. Myší se rozhlížíš. Shift zapne běh. Klávesou E nastoupíš nebo po zastavení vystoupíš. Mezerník brzdí. R tě vrátí i s autem na náměstí. Esc uvolní myš a kliknutí ji zachytí. F2 přepíná stíny a F11 celou obrazovku. Alt+F4 zavře hru.

## Rozsah

Výřez 384 × 306 metrů je určený k ověření měřítka, viditelnosti, ovládání a kolizí. Obsahuje 105 modelů z verze Náměstí 6, včetně všech 31 budov Zámeckého náměstí. Okraje výřezu jsou nedokončené a po opuštění oblasti se vrátíš na start. Výšková mapa má krok jeden metr. Výšky domů vycházejí z měření ve WebGL. Godot používá zjednodušené kolizní plochy. Při přechodu mezi enginy se mohou lišit jednotlivé prahy, materiály a světlo.

Postava používá předpočítané pózy. Auto má jednoduché arkádové řízení. Provoz, mise, ekonomika, ostatní části města ani uložený postup se zatím nepřenášejí. Přehled zdrojů a licencí je v credits.txt.

## Ověření a export

Z adresáře godot spusť s odpovídajícími exportními šablonami

```sh
godot --headless --editor --quit
godot --headless --script tools/test_assets.gd
godot --headless -- --check
mkdir -p build
godot --headless --export-release "Windows Desktop" build/MackejFM.exe
```

Herní soubory v world jsou hotové a k otevření projektu není potřeba Python. Nástroje pro převod pracují z kořene repozitáře. Použij Python s NumPy, Playwright a Chromium dle dev/check-city.py. Skript pack.py používá měření z Náměstí 6 uložená v tools/grades.json. Při změně geometrie proveď znovu kontrolu výšek. Scéna má počátek v bodě (1110, 41, 1070) původního světa.

```sh
python godot/tools/pack.py
python godot/tools/capture.py gd
python godot/tools/land.py
```

## Prototyp 02

Stromy mají sdílený kmen a korunu. Jemné listy mizí po blocích za hranicí 66 metrů s rezervou 7 metrů. Kmeny mají kolizi. Tráva a dlažba používají oddělené stínování. Pro obnovu stromů z kořene projektu spusť `python godot/tools/trees.py`.

Kombík stojí na dlažbě. Kola sledují výšku terénu, přední pár zatáčí a otáčení vychází z ujeté vzdálenosti. Náklon karoserie při jízdě je vizuální. Kolizní těleso zůstává vzpřímené. Test `--check` ověřuje i pohyb kol a zatáčení.

Chůze a běh plynule interpolují 13 předpočítaných póz. Při zastavení se postava vrací do základního postoje.

## Prototyp 03 pro Windows 64 bitů

Rozbal celý ZIP a spusť MackejFM.exe. F3 ukazuje FPS, počet načtených domů a frontu. F4 přepíná režim Výkon. V něm se vypne MSAA, zkrátí dosah stínů na 48 metrů a detailních listů na 34 metrů. F2 samostatně vypíná stíny.

Při startu zůstává připravené celé náměstí se zámkem a nejbližší okolí. Další budovy do 188 metrů se načítají postupně podle vzdálenosti. Za 218 metry se uvolní jejich geometrie a kolize, sdílené textury zůstávají v paměti. Při prvním načtení se vzdálené domy mohou krátce doplňovat. U netexturovaných fasád se sklo odhaduje z barvy a sklonu povrchu. Odlesky vycházejí z oblohy a směru pohledu.
