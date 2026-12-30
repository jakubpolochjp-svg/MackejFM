# MAČKEJ F-M 2.0 • Frýdek

Hratelný projekt pro Godot 4.7.2 na Windows. Po importu už hra nepotřebuje připojení k internetu.

## Spuštění ve Windows přes Steam

[Stáhnout hratelný projekt z GitHubu](https://github.com/jakubpolochjp-svg/MackejFM/archive/refs/heads/godot-hrat.zip). V [Godotu ze Steamu](https://store.steampowered.com/app/404790/Godot_Engine/) zvol Importovat, vyber stažený ZIP a novou prázdnou složku. Otevři projekt a stiskni F5. Ochranu Windows nech zapnutou.

## Prototyp 07

M → 9 spustí jízdu Regionovou z Frýdku-Místku. Na východě mapy vlak vyráží z Dobré. Myš otáčí kameru, mezerník za jízdy přeskočí zbytek cesty a E při stání vystoupí nebo znovu nastoupí v blízkosti soupravy. Vlak jezdí i bez hráče. Po příjezdu stojí 25 sekund. Jde o herní interval, skutečný jízdní řád se nepoužívá.

M → 6 tě přesune autem do Dobré, 7 na Slezskou, 8 na Bezručovu. Celkový výřez 6 400 × 3 072 m pokrývá 19,66 km². Obsahuje východní část trasy do Dobré i část Místku, západní a severní části města zatím chybějí. Na nových 5 671 půdorysech jsou zjednodušené fasády. Vnější terén je dopočítaný z desetimetrové mřížky, některé silnice a mosty jsou pouze kreslené na povrchu. Vlak má dva původní vozy 814 a 914. Dveře jsou pevné, kamera je vnější a souprava zatím nemá kolize s autem.

## Prototyp 06

M otevře mapu. Na ní vyber číslicí 1 Zámecké náměstí, 2 Nádražní, 3 Riegrovu, 4 Hlavní třídu nebo 5 Sadovou. Mimo náměstí už sedíš za volantem. T posune čas o tři hodiny, F3 ukáže výkon a F4 přepne úsporný režim.

## Jak hrát

Začínáš na Zámeckém náměstí vedle kombíku. W, A, S, D ovládají postavu i auto. Myší se rozhlížíš. Shift zapne běh. Klávesou E nastoupíš nebo po zastavení vystoupíš. Mezerník brzdí. R tě vrátí i s autem na náměstí. Esc uvolní myš a kliknutí ji zachytí. F2 přepíná stíny a F11 celou obrazovku. Alt+F4 zavře hru.

## Rozsah

Vnitřní výřez 2 048 × 2 016 metrů je určený k ověření měřítka, viditelnosti, ovládání a kolizí. Obsahuje 152 modelů z verze Náměstí 6, včetně všech 31 budov Zámeckého náměstí. Dalších 2 642 půdorysů (2 639 identifikátorů budov) má generované fasády. Přibyly silnice, mosty, voda a koleje. U břehů a nájezdů na mosty může být vidět přechod povrchů. Okraje výřezu jsou nedokončené a po opuštění oblasti se vrátíš na start. Výšková mapa má krok jeden metr, mimo centrum je dopočítaná z dvoumetrových vzorků. Výšky domů vycházejí z měření ve WebGL. Godot používá zjednodušené kolizní plochy. Při přechodu mezi enginy se mohou lišit jednotlivé prahy, materiály a světlo.

Postava používá předpočítané pózy. Auto má jednoduché arkádové řízení. Provoz, mise, ekonomika, ostatní části města ani uložený postup se zatím nepřenášejí. Přehled zdrojů a licencí je v credits.txt.

