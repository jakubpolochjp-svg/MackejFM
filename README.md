# MAČKEJ F-M 2.0 • Frýdek

Hratelný projekt pro Godot 4.7.2 na Windows. Po importu už hra nepotřebuje připojení k internetu.

## Spuštění ve Windows přes Steam

[Stáhnout hratelný projekt z GitHubu](https://github.com/jakubpolochjp-svg/MackejFM/archive/refs/heads/godot-hrat.zip). V [Godotu ze Steamu](https://store.steampowered.com/app/404790/Godot_Engine/) zvol Importovat, vyber stažený ZIP a novou prázdnou složku. Otevři projekt a stiskni F5. Ochranu Windows nech zapnutou.

## Prototyp 12 • Jízda napříč městem

M otevře mapu a pozastaví hru včetně vlaku a provozu. Dalším M pokračuješ. Při uvíznutí za volantem zmáčkni Backspace. Hra hledá volné místo na posledních zhruba 25 metrech tvé jízdy. Když zatím žádné nemá, zůstaneš na místě. R tě vrátí na náměstí.

Auto teď používá samostatný zaoblený kontakt s vozovkou a zvlášť kolizi karoserie. Kola sledují mosty i mimo centrum. Přibylo 36 odvozených mostních profilů, opravené nájezdy na J. Opletala a Revoluční i napojení Hlavní třídy. Výšky doplněných mostů vycházejí z okolního terénu. Přesná geometrie všech křížení a podjezdů dosud není ověřená.

## Prototyp 11.1 • Oprava importu ve Windows

Šest modelů dostalo bezpečný název pro Windows. Při chybě extrakce AUX stáhni aktuální ZIP a importuj ho do nové prázdné složky. Původní nepovedený import není potřeba upravovat.

## Prototyp 11 • Frýda Drift

Na mapě stiskni M a pak horní číslici 0. Dostaneš se rovnou za volant upraveného kupé Hrom ’69 pod estakádou. Při běžné cestě městem se můžeš přiblížit ke svítícímu autu u Frýdy na 13 m a stisknout G.

* W a S ovládají plyn, brzdu a zpátečku. A a D zatáčejí. V zatáčce krátce podrž mezerník a smyk vyrovnej řízením.
* Čas 75 sekund začíná rozjezdem. Tyrkysová je aktuální brána, zlatá ukazuje následující. Šipka nahoře ukazuje směr jízdy k bráně.
* Přibližuj se smykem rychlostí alespoň 14,4 km/h. Body získáš až při průjezdu správným směrem do 1,35 s od smyku. Souvislé průjezdy násobí skóre až pětkrát. Náraz ruší rozjetou sérii. Po desáté bráně pokračuj znovu první.
* G opakuje výzvu. R ji zruší a vrátí tě na náměstí. M otevře mapu. Při opuštění tratě o více než 55 m od cílové brány se pokus ukončí bez rekordu.
* Osobní rekord se ukládá po vypršení času v Godotu do user://fryda.cfg na daném počítači. Žebříček není síťový. Během výzvy je běžná doprava a pohyb chodců pozastavený. V této verzi zůstává na mapě 4 420 nových pouličních světel.

## Prototyp 10

Stiskem T přidáš tři hodiny. Vyzkoušej přechod přes západ slunce do noci na náměstí i v ulicích. Obloha používá jednu sdílenou texturu oblačnosti a hvězd. Nad mapou přibylo 4 422 lamp ve skupinách podle ulic. Polohy jsou odhadnuté z průběhu komunikací, stožáry jsou bez kolize. Kromě historických luceren na náměstí svítí do vozovky vždy nejvýš šest nejbližších nových lamp, s F4 jen tři. Vzdálenější mají jen svítící těleso.

## Prototyp 09

Ulice ožily. Ve standardním režimu je v okolí hráče nejvýš 14 aut a 13 chodců, s F4 nejvýš 7 aut a 6 chodců. Počty ukáže F3. Vyzkoušej první stránku mapy M → 7 a okolí náměstí. Čtyři druhy aut brzdí před překážkami a mají dvě úrovně detailu. Chodci používají 24 modelů s animací chůze a stání.

Provoz využívá 242 místy se překrývajících okruhů a 2 152 pěších úseků. V okrajových částech nemusíš nikoho potkat. Auta ještě neřeší semafory ani všechny přednosti, v úzké ulici mohou zůstat stát. Chodci jsou bez fyzických kolizí.

## Prototyp 08

Stiskni M a pak Tab. Otevřeš druhou stránku mapy. Číslem 1 vybereš Lubojackého, 2 Zátiší, 3 Horní, 4 Okružní, 5 Jiřího z Poděbrad, 6 Těšínskou, 7 Mikoláše Alše a 8 Střelniční. Mapa má celkem 16 startovních bodů. Vlak je stále pod číslem 9.

Výřez má 6 400 × 3 840 m (24,58 km²). Z původní hry přibylo 734 modelů včetně podkladů DOT, dohromady je v projektu 886 detailních modelů. Na dálku je nahrazují jednoduché objemy, u šesti doplňkových staveb se vykresluje jen blízký model. Při načítání se nová fasáda může objevit s krátkým zpožděním. Kolize běžných budov zůstávají na mapovém půdorysu. Ne všechny domy mají zpracovaný vchod. Tvary 1 708 střech u jednoduchých objemů jsou odhadem. Většina Dobré a Místku stále používá zjednodušené fasády.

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

