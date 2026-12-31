# MAČKEJ F-M 2.0 • Frýdek-Místek a Dobrá

**Pracovní etapa 57 – skutečná pěší síť a přesnější stožáry Rubikovy.** Samostatný Godot projekt pro renderer Compatibility (cílový Godot 4.7.2; čistý import a hlavní scéna kontrolovány v Godot 4.7.2 headless). Výchozí HTML hra zůstává samostatná. V ZIPu větve `godot-hrat` je `project.godot` v kořeni projektu; ve zdrojové větvi `godot-development` je pod `godot/`. Nepotřebuješ EXE ani webový server.

## Spuštění ve Windows přes Steam

[Stáhnout hratelný projekt z GitHubu](https://github.com/jakubpolochjp-svg/MackejFM/archive/refs/heads/godot-hrat.zip). V [Godotu ze Steamu](https://store.steampowered.com/app/404790/Godot_Engine/) zvol Importovat, vyber stažený ZIP a novou prázdnou složku. Otevři projekt a stiskni F5. Ochranu Windows nech zapnutou.

## Pracovní etapa 57 – živá pěší síť a oprava dvou stožárů
Čtyři dříve fyzicky prochozené souvislé trasy mají všech deset skutečných CAD přechodů. 1577 paprsků podlahy, resampling na 767 bodů. Při prvním živém testu se dva chodci na společném přístupu překrývali; opraveno samostatnými pruhy s odstupem 0,43 m od původní osy a skutečnými výškami. Po posunu 767 paprsků a 2289 dotazů kapsle (radius 0,27 m), bez kolizí, nejmenší vzorkovaný odstup tras 0,634 m. Chodci se pohybují skutečnou metrickou rychlostí, čekají před zebrou a vznikají mimo konfliktní úsek. Čtyři směrové skupiny vozidel a samostatná herní pěší fáze na požadavek: 18 s pro vstup, nejméně 3 s vyklizení a ochrana již jdoucích chodců, všechna auta nahoře červenou; čtyři spodní pruhy nezávislé. Před pěší zelenou se kontroluje i skutečný půdorys hráčova vozidla na zebře. Hráčovy vstupy se nijak nevynucují. Pěší NPC zůstávají vizuální skeletální aktéři, nikoli pevné kolizní těleso; při pohybu je kontrolován skutečný půdorys auta, stejně jako při jízdě NPC.
Přesunuty dvě dosud pouze přibližně umístěné tyče semaforů southOpp a eastUpperRamp na bezpečné projektové pozice C401.02 (výkresové symboly 8792 a 8714), oba body fyzicky podloženy, doplněna kolize stožáru a samostatné vizuální pěší návěstidlo PB1/PA1. Žádné nové tyče v prostředku ostrůvků; aktuální as-built přesná poloha všech skutečných stožárů stále neověřena. Všech 128 původních fyzických pěších průchodů hráče při 30/60 fyzických Hz prošlo bez bočního kontaktu, 2432,59 m. Čtyři obousměrné NPC trasy při obou Hz (16 průchodů, 56 zastavení/rozjezdů, všech 10 přechodů, 3052 podlahových vzorků, max 0,042 m, celkem 1503,23 m) PASS. Ve dvou 1200s živých testech (30/60 Hz): po 10 pěších fázích, všemi deseti zebrami po 70 dokončených přechodech, 4 lokální chodci, nula vzorkovaných překryvů mezi vozy, pěšími a vozidly i mezi lokálními pěšími. V pozdní polovině zůstaly aktivní všechny čtyři směry i pěší. Izolovaná kontrola drží pěší červenou při hráčově autě na zebře 180 kroků a následně všechna vozidla červenou dalších 600 kroků při obsazeném přechodu, správné barvy 12+2 materiálů. 10/10 stop čar a 4/4 dolních pruhů při 60 Hz PASS, vlak 231 kontrol a 16 portálových paprsků PASS, městská populace ve čtyřech lokalitách PASS. Před publikací na hratelné větvi stále probíhá úplná jízdní matice hráče, vizuální kontrola a nový čistý ZIP.
Nově doloženy samostatné skutečné PDPS 11/2018 opěrné zdi I/48 km 48,24 v Rubikově (32 exteriérových PDF ověřeno CRC, přesné půdorysy, pohledy, podélné a příčné řezy všech čtyř ramp). Další etapou georeference a porovnání zdí s hrou a skutečnými fotografiemi. Výchozí hra není prohlášena za as-built digitální dvojník; východní/západní napojení do původních městských smyček stále nedokončeno, aktuální skutečný program semaforů neověřen, Windows a fyzické GPU FPS neměřeny.

Doplňující skutečná regrese po zapojení chodců: nové rozložení populace odkrylo kolizi hráčova auta se starou odbočovací trasou 177 na severním výjezdu, 30 Hz dvě nedokončené jízdy a 60 Hz nejméně jedna. Měřené překrytí vůči skutečnému severnímu průjezdu je na indexech 320,9–332,0; index 325 dříve spouštěl nové NPC přímo v konfliktu. Nový herní řadič vynechá vznik vozu v odbočovací oblasti, vozidlo čeká před 318 při přibližujícím se severním provozu, již rozjeté může odbočení dokončit; skutečná SAT ochrana zůstává. Izolované 30/60 testy drží 30 s čekání a pokračují za index 335, cílená skutečná jízda S→N při 30 i 60 Hz prošla bez kontaktu. Opakované oba 1200s testy mají opět 70 dokončených pěších přechodů, nula překryvů a porušení, pozdní liveness všech čtyř směrů. Celá opakovaná 56jízdová matice běží. Skutečné čtyři denní/noční renderované snímky ukázaly rovněž zbylé tmavé úlomky staré vnitřní geometrie nad vozovkou; přesné ray-trace identifikoval povrch 13 (rubik58_visual_audit.md). Rubikova tedy ještě není vizuálně dokončená a etapa 56 zůstává hratelná. Nová etapa 58: registrace další skutečné PDPS 21 grid bodů každého ze dvou výkresů C101-2 a C201-2, RMS přibližně 0,005 m proti výkresové mřížce (ne vůči reálnému zaměření). Čtyři projektové půdorysy zdí odvozeny ze 178 triangulovaných ploch o součtu 721,25 m² (legenda 722 m²), zvláštní 14,89 m² fragment není přiřazen. Zatím žádná nová fyzická geometrie, viz inspect_rubik58_wall_design.py a rubik58_wall_design.json.

## Etapa 56 – semafory v živé herní simulaci
Z veřejného návrhu M7 C401.02 jsou odvozeny skutečné příčné stop čáry na všech deseti horních trajektoriích (polygony 13, 142, 0, 176). Střed vozidla stojí 2,4 m před příčnou čárou. Čtyři spodní pruhy zůstávají nezávislé. Dokumentace C401.01 uvádí dopravně závislé skutečné signální plány; aktuální reálné fáze nejsou ověřeny, hra proto používá vlastní konzervativní čtyři chráněné směrové skupiny, zelenou 18 s, žlutou 3 s a nejméně 3 s mezifázi vše červená, dokud skutečná konfliktní oblast není volná. NPC, které již vjelo do křižovatky, ji bezpečně opustí; žádné nové NPC se nevytváří uprostřed konfliktního prostoru. Stávající viditelné semafory mají odpovídající barvu téže simulace. Přidání fyzických stožárů pouze po ověření aktuálních pozic mimo pěší průchody.
10/10 řízených směrů a 4/4 nezávislých spodních směrů při 30 i 60 fyzických Hz prošly skutečným zastavením a rozjezdem NPC, deset stop čar fyzicky podloženo, nulové porušení. Samostatná kontrola drží vše červená 300 kroků při obsazené křižovatce a po uvolnění rozsvítí další skupinu ve správném stavu všech 12 materiálů. V dlouhém 600s živém provozu odhaleno původní vzájemné blokování protijedoucích aut u odbočení severně od Rubikovy; přiřazení následování pouze souhlasným směrům odstranilo kolonu, zachována prediktivní kontrola křížení a skutečná SAT ochrana. Při 30 i 60 Hz 24 změn fáze, 60 vjezdů za zelené v každém testu, všech 14 individuálních tras pozorováno, nulové vzorkované překryvy a porušení; pozdní intervaly 420–540 s zůstaly aktivní. Kontrola celého stávajícího města (čtyři lokality, 24 variant postav) PASS.
Výchozí herní NPC semafory respektují; hráčovy ovládací vstupy zůstávají stejné (testovací řidič vyčkává na vlastní zelenou). Po opravě dlouhodobého protisměrného zablokování prošla znovu celá fyzická matice 30/60 Hz s živými NPC, 56/56 jízd auta/motorky, celkem 20 248,03 m, 149 129 vzorků rozhodnutí o odstupu, 45 515 vzorků čekání řidiče na červené, nula NPC kontaktů a nula porušení simulované NPC signalizace. V jádru až 8 aktivních vozidel. Pěší NPC zatím užívají původní obyčejné městské trasy, samostatná skutečná lokální síť pěších přechodů se připravuje. Toto není kopie reálného dopravního řadiče ani měření fyzického výkonu na Windows.

## Etapa 55 – šest plynulých napojení
Severní a jižní výjezd propojeny se stávajícími směrovými trasami města 147 a 110. Doložený společný úsek 12 m: prvních 8 m jemně srovná zjištěný rozdíl 0,375/0,258 m, poté jsou staré a nové vzorky souřadnic skutečně identické. Controller nepřesouvá model ani rychlost, pouze přepne index trasy v totožných vzorcích. 96 skutečných kolizních paprsků, max chyba 0,0053 m. Fyzický krok NPC 6/6 přenosů při 30 i 60 Hz a nejméně 25 m skutečné navazující jízdy po každém, žádný skok. Regrese populace (180 s), výchozí městský provoz ve čtyřech oblastech a živá jízda S→N prošly. Východní a západní pokračování jsou stále konečné mimo jádro, nikoli odhadnuté smyčky; semafory a pěší NPC další krok. Hratelná etapa 54 zůstává stabilní, dokud není 55 ověřena z čistého ZIPu.

## Etapa 54 – reálné průjezdy NPC i hráče, osvětlení tunelu
Všech 14 místních směrů má samostatná skutečná pokračování po doložených původních silnicích a rampách. Konečné trasy NPC byly prodlouženy mimo původní testované nájezdy na 568–866 m, jejich konce od středu 236–495 m. Neověřený první bod na západním příjezdu byl po fyzickém propadu paprsku záměrně oříznut o 6,6 m na spolehlivý začátek. 14 fyzických jízd autem přes celá delší pokračování, 10 384,21 m, bez bočních kontaktů; 10 411 kontrol podpory (max 0,091 m). Skutečný NPC řadič 14/14 tras při 30 i 60 fyzických Hz, 20 620,82 m součtem obou průchodů, správná oddělená úroveň a žádný skok mezi koncem a začátkem. V reálném 600s provozu 8 místních NPC aut, ve středu pozorováno 13 ze 14 tras, všechny se vygenerovaly, nulové vzorkované SAT překryvy a žádné dlouhé zastavení. 
Původních 14 tras skutečného hráče (10 směrů nahoře, 4 pruhy dole) prošlo v živém provozu při 30 i 60 fyzických Hz: celkem 56/56 jízd, 20 247,05 m, 49 071 vzorků rozhodnutí testovacího řidiče o zpomalení, nulové NPC kontakty, až 6 skutečně pohybujících se vozidel v jádru. Při 60 Hz auto 5 061,77 m, motorka 5 061,22 m; při 30 Hz auto 5 062,24 m, motorka 5 061,82 m. Je to lokální dopravní systém, ne hotová síť celého města. NPC respektují kolizní a předvídavé odstupy; fáze semaforů jsou stále pouze vizuální a pěší NPC zatím nejsou přesměrováni po přesných přechodech. Mimo doložené pokračování může následované konečné NPC vozidlo zastavit na konci trasy; napojení do celoměstských smyček samostatně. Delší výjezdy pro NPC automobily nejsou prohlášeny za bezchybně sjízdné motorkou mimo dříve ověřený rozsah.
V tunelu odděleno 175 původních trojúhelníků vozovky do samostatné vykreslovací sítě kvůli limitu osvětlení Compatibility. Geometrie, UV i původní kolizní síť jsou identické; beze změny provozní mapy. Šest lokálních svítidel bez stínů, osvětlení skutečně dopadá na vozovku; srovnatelný noční záběr z vnitřku vykazuje o 29 % vyšší průměrný jas zvolené vozovky, nikoli měření luxů. Skutečné denní/noční snímky v Godotu Mesa llvmpipe. Po změně PASS 57 mostních profilů, 16 paprsků portálů, 231 vlakových kontrol a 64 pěších průchodů při 60 Hz. Windows a fyzické GPU FPS stále neměřené.

## Pracovní etapa 53 — ověřený základ lokálních NPC tras
V živém provozu před změnou projelo 14/14 tras motorkou a 13/14 autem; na severním nájezdu se potvrdil kontakt s protijedoucím NPC odbočujícím z výchozí smyčky 177. Přímo v jádru křižovatky nebyly žádné NPC vozy. Důvod: původní generátor `traffic.py` vynechával mosty. Experiment používá 14 samostatných konečných fyzicky měřených tras (7362 bodů v metrech), nikoli falešné smyčky nebo výšky z terénu. Prodloužené severní a jižní přístupy použity z aktuálních zdrojových silnic; další dlouhé východní/západní varianty byly záměrně vynechány po kontaktech motorky mimo původní jádro. Nová matice bez provozu 28/28 jízd při 60 fyzických Hz, 14 667,37 m, bez bočních kontaktů; 7362 paprsků pod trasami, max chyba 0,0681 m, všechny podpory prošly.
Zkušební režim reálných NPC při 30 i 60 Hz projížděl horní a dolní úrovní, 8 současných lokálních aut, bez vzorkovaných SAT překryvů. V dlouhém 600s testu bylo v jádru skutečně pozorováno 12 ze 14 individuálních tras, všechny se vygenerovaly. Záměrně **zatím vypnutý ve výchozí hře**: následování NPC až na konec konečné trasy může zablokovat hráče, zejména na dolní západní hraně. Doplnit bezpečné skutečné pokračování, zkoušku živé jízdy hráče, řízení semafory a vstupy pěších NPC. Žádné teleporty konce na začátek, aktivní režim pouze explicitním QA přepínačem `--rubik-live` na testu. Hratelná etapa 52 zůstává zastřešené stabilní vydání. Viz `test_rubik53_population.gd`, `test_rubik53_route_support.gd`, `test_rubik53_live_traffic.gd`.

## Pracovní etapa 52 – přesnější rozlišení vozovky a chodníku
Při skutečném renderu etapy 51 byl odhalen dlážděný pruh zasahující do jihovýchodní vozovky. Vycházíme z konkrétních vnějších hran CAD C401.02 (polygony 85, 142, ověřené na ortofotu), ne z domnělé šířky chodníku. Materiálově opraveno 34,72 m² nepatřičné dlažby a 8,08 m² přebytečného vizuálního obrubníku v tomto koridoru; betonové obrubníky jsou vizuálně neutrální šedé. Beze změny fyzických ploch, silničních čar, průchodů a zabezpečení okrajů. Reprodukce `tools/repair_rubik52_south_surface.py`, výsledný protokol `tools/rubik52_surface_qa.json`. Kontrolní grafické snímky v aktuálním Godotu, ne fotorealistický digitální dvojník. Živý provoz, výkon ve Windows a hlubší vizuální detaily stále čekají.

## Pracovní etapa 51 – celé nájezdy, sjezdy a pěší propojení
Deset horních směrů prodlouženo až na původní napojení ramp/ulic (221–397 m na trasu), všechny čtyři spodní pruhy včetně navazujících silnic (459–463 m na trasu). Použit aktuální fyzický profil silnic Godot: starý HTML výškový profil na západě se liší až o 2,31 m, proto nebyl chybně vyhlouben již průjezdný nájezd. Prodloužené jízdy: 56 skutečných jízd 30/60 Hz po poslední úpravě pěších prvků, celkem 20 247,22 m, bez bočních kontaktů. Čistý nový ZIP etapy 51 znovu prošel Godot 4.7.2 import, hlavní scénou CHECK, 28 jízdami, 64 pěšími průchody a 24 zkouškami zábran při 60 fyzických Hz. Přesná osa každé z deseti zeber odvozena ze skutečných CAD pruhů M7, nikoli odhadem z pořadí rohů obrázku. 18 navazujících pěších spojení (čtyři ostrůvky, oba zvýšené kryty a čtyři vnější přístupy), čtyři souvislé průchody napříč celou lokalitou. Odhalen skutečný kontakt u jihovýchodního přístupu: staré zábradlí začínalo příliš brzy a křížilo chodník. Přesun začátku zábradlí na vnější hranu mostu podle ortofota; západní hrana a zábradlí obou krytů zachovány. Čtyři nízké přístupové náběhy na zvýšené kryty u skutečných CAD zeber (448 trojúhelníků, délka 1,05 m, šířka 2 m). Fyzická kontrola po opravě: 64 průchodů při 60 Hz a 64 při 30 Hz (2432,60 m, bez bočního kontaktu, max. odchylka výšky 0,12 m); 48 fyzických pokusů o překročení zábradlí mostu, všechny bezpečně zastaveny, 192 paprsků podlahy/zábran. 11 207 podpůrných vzorků bez chyb, 57 mostních profilů, 231 kontrol prostoru vlaku, 16 paprsků uzavřených portálů. Čistý import etapy 51 a 12 skutečných denních/nočních snímků prošly; v grafice byla zjištěna výše popsaná chyba materiálu. Nová etapa 52 před vydáním vyžaduje kontrolu. Živý provoz, Windows a FPS cílového PC ještě čekají. Testy `tools/test_rubik51_extended.gd`, `tools/test_rubik51_walks.gd`, `tools/test_rubik51_bridge_edges.gd`; reprodukce `tools/build_rubik51_extended_qa.py`, `tools/build_rubik51_walks.py`, `tools/repair_rubik51_walks.py`.

## Pracovní etapa 50 – Rubikova podle projektové dokumentace M7
Veřejná dokumentace města a ŘSD ([E-ZAK P19V00000006](https://www.zakazkyfm.cz/contract_display_1198.html), návrh 2019; nejde o zaměření současného stavu): výkresy C.401.02 a C.201.02 registrovány pomocí souřadnicové sítě S-JTSK a porovnány s ortofotem. 209 vektorových ploch značení, 434,49 m² skutečně promítnuto na fyzické plochy. Doplněny čtyři portálové švy, chybějící horní deska (1,37 m²), chodníky (175,31 m²), okraje silnic (91,50 m²), uzavřeny boční mezery za opěrnými stěnami a doplněna souvislá bezpečnostní kolize pod horní deskou a chodníky. Odstraněny překryvné staré šedé a cikcak modré zábradlí, šest chybných pouličních svítidel a dva semafory v pěší části ostrůvků. Výchozí původní konstrukce, spodní průtah a železnice zachovány. Reprodukce: `tools/repair_rubik50_tunnel.py`, `tools/repair_rubik50_cad.py`; testy `tools/test_rubik50_tunnel.gd`, `tools/test_rubik50_support.gd`. Plošný fyzický test po opravě: 11 207 podpůrných paprsků, žádný propad ani odchylka nad 0,45 m; maximum 0,079 m. Dvacet obousměrných skutečných pěších průchodů přes deset značených přechodů při 60 Hz. První jízdní matice reprodukovala překážku z původní vnitřní stěny desky v trasách N→S a E→S. Cíleně oříznuto 129 starých vnitřních ploch jen v doložené jízdní dráze; obnovené N→S již projelo autem i motorkou. Druhá matice po opravě: všech 10 horních směrů a čtyři spodní pruhy autem i motocyklem (56 fyzických jízd při 30/60 Hz, celkem 3 972,15 m), bez bočních kontaktů; 40 pěších průchodů přes 10 značených přechodů při 30/60 Hz, celkem 265,41 m bez bočních kontaktů. Dále dvě pěší trasy ostrůvků, 45 paprsků podlahy/zábradlí, 16 paprsků uzavřených portálů, čtyři starší průjezdy 406,88 m, 231 kontrol prostoru vlaku. Ověření je v `tools/rubik50_verified_physics.json`. Celé delší sjezdy/nájezdy a navazující pěší trasy, finální čistý import vydání, Windows a FPS cílového PC ještě čekají. Další veřejné dokumentace: `tools/public_exterior_documents_2026-12-31.md`.

## Etapa 49 – Rubikova podle sedmi uživatelových referencí
Přepracována konfigurace pruhů přímo podle leteckého pohledu a označených pozemních snímků ze září a října 2025. Od jihu přes železnici je jeden protisměrný a jeden průběžný pruh, při příjezdu ke křižovatce se přidá levé odbočení. Od severu jsou čtyři pruhy: jeden protisměrný, samostatný levý, přímý a pravý (odbočovací pruh oddělený šrafou). Spodní průtah zůstal fyzicky 2+2. Deset příčných přechodů ve dvanácti pásech, 11 šrafovaných zón, 27 tras značení a 20 viditelných směrových šipek; jedna z 21 trasovaných šipek mimo podporovanou plochu nebyla naslepo vložena. Registrace uživatelova snímku vůči nativnímu ortofotu ČÚZK má RMS odchylku 0,693 m; rozměry jsou tedy referenční aproximací, nikoli dopravní výkres. Doplněny 56,48 m² chybějící vozovky a 106,43 m² chodníků na jižním mostě. Dva skutečné zvýšené béžové ostrůvky 390,30 m² nad tunelem mají hladký sklon, fyzickou plochu, hmatové pruhy a modré zábradlí. Zachovány původní konstrukce, odstraněny pouze identifikované překryvy zábradlí na ostrůvcích. V tunelu nový původní procedurální minerální povrch bez vložení fotografie, svítidla; doplněny referenční modely semaforů s kosmetickou signalizací (NPC řízení není přepojeno). Původní obrázky se nepublikují; vektorový podklad `tools/rubik49_user_evidence.json` a reprodukce `tools/repair_rubik49_reference.py`. Fyzická kontrola pruhů `tools/test_rubik49_lanes.gd`, ostrovů `tools/test_rubik49_islands.gd`; původní tunel/most `tools/test_rubik48.gd` zůstává regresí. Ověřeno 14 jízd v sedmi směrových pruzích při 30 a 60 Hz (294,18 m, bez boční kolize, 536 podpůrných paprsků); dalších osm původních průjezdů tunelem a mostem (814,0 m bez boční kolize). Čtyři skutečné pěší průchody po obou ostrůvcích (25,92 m, 90 fyzických paprsků podlahy/zábradlí). 356/356 horních profilů, 57/57 původních mostních profilů, reálný průjezd vlaku v obou směrech 231 kontrol prostoru. 10 skutečných snímků Godot Compatibility software renderer, pět v `screenshots/49`. Windows GPU a FPS uživatele nejsou ověřeny.

## Etapa 48 – Rubikova podle uživatelova náčrtu
Upravená horní souvislá plocha leží nad přímým spodním průtahem; jižní most vede nad samostatnou železnicí. Zůstává skutečná zdrojová horní geometrie (21 014 ploch), nikoli model vytvořený z jedné rovné desky. Obnovena původní 256×256 textura asfaltu z HTML silničního kitu (předchozí export měl záložní 2×2 texturu). Doplněno devět vnitřních ploch (324,57 m²), betonová křídla, sedm přechodů, devět šrafovaných zón, přímé portálové čelo a 273,68 m² chybějících ploch mezi původními vozovkou a chodníky na jižním mostě, jeho vnější čelo a zábradlí. Okolní ulice, koleje a spodní jízdní profily zůstaly zachovány. Rozmístění vodorovných značek vychází z ručně odečteného veřejného ortofota ČÚZK 0,25 m; přesný místní rok snímku a rozměry obrubníků nejsou ověřeny, nejde o zaměřenou stavební dokumentaci. Zdrojový snímek není distribuován. Reprodukce: `python tools/repair_rubik_ortho.py` z checkoutu celého zdrojového repozitáře; podklad `tools/rubik_ortho_evidence.json`. Kontroly: `tools/test_rubik48.gd`, `tools/test_rubik48_levels.gd`, `tools/test_rubik48_train.gd`, `tools/render_rubik48.gd`. Osm jízd automobilem při 30/60 fyzikálních Hz: 814,0 m, nulový boční kontakt, max. odchylka výšky 0,139 m. Všech 356 paprsků přes 11 horních profilů, max. odchylka 0,261 m, rozdíl mezi horní silnicí a dolním tunelem v kontrolních bodech 6,391 m. Všechny původní 57 mostní kontroly prošly. Skutečný vlak v obou směrech prošel 231 kontrolami prostoru; střecha 4,025 m, nejnižší zjištěná horní vozovka 5,799 m nad kolejí. Hlavní CHECK true, šest snímků z reálného renderu Godot 4.7.2 Compatibility (softwarové GPU); Windows a skutečný výkon u uživatele stále neověřeny.

## Pracovní etapa 47 – Hasičská 3036 (fasáda stále nedoložená)

Původní jednoduchý blok jediného vlastníka BU.29276222 nahrazen v pracovní scéně přesnou právní stopou 367,24 m² (IoU 99,56 %) a třemi odlišenými výškovými plochami. DMP OK 0,5 m: hlavní střecha Bpv 325,17, 833/887 vybraných vnitřních vzorků do 20 cm od roviny; jižní terasa a východní výběžek dominantně Bpv 319,20, 154/203 vzorků; severní malý výběžek přibližně Bpv 319,47 pouze z pěti vnitřních vzorků, nejistý. Tři samostatné plochy jsou fyzicky měřitelné, plášť je uzavřený (70 trojúhelníků / 105 hran každá dvojitě), starý 40trojúhelníkový blok je bezpečně vynechán pouze v runtime, jeho soubor zůstává beze změny. 774 základových vzorků a 0,45 m minimální zapuštění. 4 paprsky a skutečné zastavení chůze při 30 i 60 Hz. Originální sousední 3035/3037 zachovány. Doložena dominantní geometrie; povrch jihu barevně přibližný podle ortofota, necertifikované okna/dveře, fasáda **není hotová**. 135 detailních objektů a 28 fasád čekajících na dokončení (3 měřené pracovní hmoty, 25 ostatních zástupných). Tento krok je pracovní a nepředstavuje vizuálně dokončený dům. Reprodukce `tools/import_zamecke_stepped_shell.py` s `tools/zamecke_hasicska_3036_evidence.json` a `--install`. Kontrola `tools/test_hasicska_3036_stepped.gd`. Reálný grafický náhled z okolních ulic a shora: `tools/render_hasicska_3036.gd` (nastav FM_VISUAL_QA na existující složku pro kontrolní PNG).

## Etapa 46 – skutečná příčina fleků na fasádách

Chyba nebyla ve stínech ani v texturách. V Godot rendereru Compatibility mají oboustranné materiály (`cull_disabled`) automatické obrácení normály odvrácené plochy. Naše dva shadery `facade.gdshader` a `blocks.gdshader` obracely normálu podruhé, čímž se některé plochy zcela nesprávně ztmavovaly. Opraveno bez změny zdrojové geometrie, originálních barev/AO, UV, textur, skla, LOD a kolizí. Stíny zůstávají zapnutelné a v porovnávacích renderech byly zapnuté. Přímý grafický A/B test v Godot 4.7.2 Compatibility na Mesa llvmpipe reprodukoval problém se stíny i bez nich a následně odstranění velkých tmavých plošných skvrn. Zdroj enginu: [scene.glsl, DO_SIDE_CHECK](https://github.com/godotengine/godot/blob/4.7.2-stable/drivers/gles3/shaders/scene.glsl#L2241-L2248), [material_storage.cpp, cull_disabled](https://github.com/godotengine/godot/blob/4.7.2-stable/drivers/gles3/storage/material_storage.cpp#L1410-L1416). Základní kontrola `tools/test_facade_normal_contract.gd`; framebufferový test `tools/test_facade_normals_render.gd` vyžaduje reálný renderer. Porovnání skutečných kamer `tools/render_facade_ab.gd` (nastav FM_VISUAL_QA na existující složku pro PNG výstup) používá izolovanou QA scénu. Žádné tvrzení o cílovém Windows GPU ani FPS. Pracuje se dále na Zámecké zóně; 135 detailních objektů a 28 fasád čekajících na dokončení zůstává stavem pokrytí.

## Etapa 45 – přesná geometrie před vymýšlením fasád

V okruhu Zámeckého náměstí a zámku +250 m zůstává 135/163 detailních registrovaných objektů a 28 fasád čekajících na dokončení. U všech 28 nalezena aktuální veřejná právní stopa ČÚZK (IoU 98,0–99,7 %). Dvě původní zástupné hmoty byly trvale nahrazeny pracovním exteriérem s právním půdorysem a dominantní střechou podle DMP OK 2024–2025 (nativní 0,5 m, místní datum pořízení zatím neověřeno): drobný objekt RÚIAN 99622751 a Na Štěpnici 2138. U střech 54/60 a 671/719 vzorků do 0,20 m od robustní roviny; sklon 5,07° a 9,80°. DMR 2 m je používán pouze jako místní výškový referenční bod, nikoli nová přesnější zem. Dva neutrální povrchy na model, žádná vymyšlená okna, dveře, obchody či interiéry. Fasády záměrně nejsou označeny jako hotové. Odstraněno pouze 68 starých trojúhelníků dvou vlastníků, všech 71 sousedních trojúhelníků v původním pořadí a ostatní pole sítě zůstaly přesně zachovány. 44 nových vizuálních i fyzických trojúhelníků, čtyři fyzické paprsky a dvě skutečná zastavení chůze při 30 i 60 Hz. Zdrojové podklady: `tools/zamecke_measured_evidence.json`, `tools/import_zamecke_measured_shells.py`, `tools/test_zamecke_measured_shells.gd`. Bez rozšiřování mapy a bez misí, FPS na cílovém PC neověřeno.

## Etapa 34.1 – povrchy domů a načítání

Na jednoduchých domech dostaly šikmé střechy původní vzor tašek a stěny vrstvu omítky. F4 v režimu Výkon obě vrstvy vypne. Dodané detailní modely, nápisy a okna zůstaly zachované. Porovnání z Godotu najdeš ve složce screenshots/34.1. V Místku a Dobré se při plném provozu může stát, že auta na sebe čekají. Ve F10 lze zapnout řidší provoz.

## Etapa 32 – Radniční 1148 (magistrát)

Přímo přenesena původní zobrazená geometrie funkce HTML `mkMagistrat()`: šest sloupů, portál a velké dřevěné dveře, obě původní stylizované sousoší, zlatý nápis MAGISTRÁT MĚSTA, prapory, štít a mozaika. Celkem 4 346 zdrojových trojúhelníků, po odstranění úplně vnořené duplicitní horní desky schodu 4 334 vykreslených trojúhelníků v 16 materiálových skupinách a 4 původní obrazové textury, správná orientace canvas UV v Godotu. Podchod a starší model zůstávají, rozloha mapy se nemění. Veřejný exteriér; žádný interiér. Tři kolizní vzorky schodiště a fyzické vyjití postavy přibližně 1,14–1,17 m při 30 a 60 Hz ověřeny v Godot 4.7.2. Blender diagnostický render potvrzuje převod nápisu a vlajek, ne skutečné zobrazení Windows GPU; skutečná podoba soch a střecha vyžadují další detailní práci. Zdrojové HTML zůstává beze změny. Reprodukce a test: `tools/capture_magistrat.py`, `tools/import_magistrat_overlay.py`, `tools/test_magistrat_html.gd`, `tools/magistrat_html_qa.json`.

## Etapa 33 – původní mobiliář náměstí Svobody

Z existujícího HTML přímo převedena původní osmiboká kašna, vodní plocha a čtyři statické pramínky, Mariánský sloup, tři lavičky a čtyři historické lampy. Devět objektů, 17 546 trojúhelníků a 17 materiálových povrchů; původní barvy, průhlednost a PBR, správná transformace normál včetně neuniformního měřítka. 48 pohyblivých kapek původního HTML zatím nepřeneseno. Pozice X/Z nezměněny; výška dosazena podle současného terénu (posun nejvýše 7,5 cm). Všech devět objektů má kolize a lampy používají stávající omezený pool světel. Ověřená skutečná chůze a kontakt s kašnou/sloupem při 30/60 Hz, původní průchozí trasa 337,3–337,4 m kolem nových objektů s pěší i automobilovou NPC dopravou bez NPC kolizí. Stávající pěší trasa má tři odpovídajícím způsobem přemístěné body, stále stejných 17 bodů, 9 kontrolních bodů a původní odměnu. Žádné nové mise ani rozšiřování mapy. Godot 4.7.2 import, hlavní CHECK true. Diagnostické rendery v Blenderu nezastupují Windows GPU a výkon. Reprodukce: `tools/capture_mistek_furnishings.py`, `tools/import_mistek_furnishings.py`, `tools/test_mistek_props.gd`, `tools/mistek_props_qa.json`.

## Etapa 34.1 – další původní exteriéry

Přímý převod dvou zdrojových exteriérových fasád ČSOB (T.G. Masaryka 492 ve Frýdku a J.V. Sládka 41 v Místku), 984 trojúhelníků a původní nápisy a barvy; šest fyzických testů volné viditelnosti nápisů úspěšných. Dále původní model okresního soudu 3206, včetně původních instancovaných vikýřů, 3 462 zdrojových trojúhelníků. Při kontrole odstraněn původní překryv 101 m² koplanárních ploch terasy a 16 zjevně vyčnívajících linií na kupoli přizpůsobeno přesnému původnímu tvaru kupole; 3 683 výsledných trojúhelníků. Zachován původní právní mapový objem a jeho původní kolizní síť (zdrojové HTML rovněž používá katastrální obrys), šest fyzických průsečíků na stěnách ověřeno. Venkovní terasa zatím nemá samostatnou fyzikální podporu; pouze veřejný exteriér. Nejde o nové zaměření reality. Windows/GPU a 30 FPS stále neověřeny.

## Etapa 35 – 14 domů náměstí Svobody

Z původního fungujícího HTML přímo převzato **14 již detailně zpracovaných fasád a střech** severní, východní a jižní řady náměstí Svobody. Skutečné původní mesh díly podle mapových vlastníků (68 zdrojových meshů, 20 190 trojúhelníků, 54 texturovaných povrchů, 8 sdílených přesných původních PNG), nikoli nové odhadované fasády. Půdorysy 96,5–99,3 % IoU vůči stejnému mapovému zdroji, bez ztracené mapové plochy, základy již pod skutečným terénem. Čtyři původní fallback bloky zůstanou bytově shodné, jen maska konkrétního vlastníka se přepne při načtení jeho detailu. Zachována původní kolizní síť. Celkem 917 detailních objektů v registru (14 nových z již fungujícího HTML; nejde o další Daisy podklady). 28 kolizních paprsků a 14 skutečných zastavení chůze při 30 i 60 Hz, načtení/odnačtení/opětovné načtení každého domu, všech 8 sdílených obrazových textur ověřeno na stejných runtime texturách. Průchozí podloubí, kterým náleží zbývající domy, vyžadují zvláštní fyzikální převod, zatím nejsou přenášena slepě přes uzavřenou kolizní hmotu. Reprodukce ze zdroje etapy 34: `tools/capture_mistek_square_buildings.py`, `tools/prepare_mistek_parity_masks.py`, `tools/import_mistek_square_buildings.py`, `tools/test_mistek_square_buildings.gd`. Diagnostické rendery jsou z reálných přenesených dat, nikoli Windows/GPU render.

## Etapa 36 – Jiřího z Poděbrad 714 a 715

Dvě existující veřejné studie Daisy přeneseny atomicky, s původní přesnou společnou spárou, geometrií a materiály. Zde se starý mapový půdorys neshodoval (IoU 79,65 % a 90,88 %). Místo zachování chybného kolizního kvádru jsou odstraněny výhradně původní kolizní trojúhelníky těchto dvou vlastníků, vloženy skutečné zdrojové externí kolizní plochy a nízká hranice legálního půdorysu. Nezměněná kolizní geometrie všech ostatních budov v bloku byteově shodná v pořadí trojúhelníků. Ověřená původní veřejná studie a právní hranice, 220 vzorků bez konfliktu s mapovanou silnicí či vodou; dva nové body fyzicky funkční i tam, kde chyběl dřívější proxy půdorys. 2 293 detailních vizuálních trojúhelníků, celkem 919 detailních objektů v registru. Při 30/60 Hz čtyři skutečné kolizní dotazy a dvě chůze proti zdi, společné načtení/odnačtení. Zdrojové GLB beze změny. Windows/GPU a 30 FPS stále neověřeny.

## Etapa 37 – Dobrovského 1950

Veřejná existující samostatná pracovní studie Daisy, zdrojový GLB a gzip shoda SHA; zachováno 11 původních textur a sklo s původní roughness .23. Vizuální geometrie 430 trojúhelníků. Původní mapový proxy půdorys měl shodu IoU 91,24 %, proto je použit stejný přesný selektivní mechanismus jako u 714/715: pouze vlastní kolizní trojúhelníky nahrazeny 464 trojúhelníky zdrojového exteriéru a nízké obrysové hranice. 132 zdrojových kontrolních vzorků bez konfliktu s mapovanou silnicí či vodou, žádný překryv jiného mapového domu, kolizní geometrie ostatních vlastníků beze změny. Fyzický dotaz na střechu v oblasti chybějícího původního proxy, dotaz na zeď i skutečné zastavení chůze ověřeny při 30/60 Hz. Celkem 920 detailních objektů. Další dva modely ze stejného zdrojového manifestu jsou zadržené a nebyly importovány. Windows/GPU a 30 FPS neověřeno.

## Etapa 38 – původní tři domy s podloubím náměstí Svobody

Převzaty tři původní domy s ověřenou průchozí arkádou: východní řada č. 3 a 7 a jižní řada č. 14 (mapové ID OB.47678290, OB.47678336, OB.47658510). 2 145 přesných zobrazovaných i kolizních zdrojových trojúhelníků, zachované originální barvy, textury a průchozí otvory. Nahrazeny výhradně původní uzavřené kolize těchto vlastníků, okolní domy a terén zachovány. 6 skutečných vstupů a 6 souvislých průchodů podloubím včetně zpátečního směru po odnačtení a opětovném načtení ověřeny při 30 i 60 Hz. Celkem 923 detailních objektů. Zdroje západních 12 domů jsou skutečně připravené, ale průchod čeká vlastní fyzikální kontrolu.

Při chůzi nyní funguje i bezpečný malý práh: pouze při chůzi na zemi, fyzikální test úplné kapsle nahoru, dopředu a ke skutečné podpěře; maximální stoupnutí 0,32 m, dopředná zkouška omezena na 0,25 m. Nejde o přeskočení stěny, nepoužívá se ve vzduchu ani ve vozidle. Zkušební obrubník 0,24 m překonán, vysoká stěna 0,70 m a nízký strop průchod blokují při 30/60 Hz. Stávající skok, kolize a mise zachovány. Windows/GPU a 30 FPS neověřeno.

## Etapa 39 – západní řada náměstí Svobody

Přímý převod dalších 12 původních historických domů, 51 zdrojových meshů a 23 366 trojúhelníků. Pouze střecha Tržní 25 byla přesně oříznuta k půdorysnému vlastníkovi, aby odstranila 35,18 m² překrytí sousedních střech, se zachováním původní roviny, textury a UV. Výsledných 23 370 zobrazovaných i kolizních trojúhelníků; všech dvanáct modelů po korekci 98,2–99,5 % shody s původním mapovým zdrojem. Přidána jedna nová sdílená původní textura (celkem 10 pro řady náměstí). Nahrazeny výhradně původní uzavřené kolize těchto 12 vlastníků, zachována ostatní zástavba. Celkem 935 detailních objektů, 174 přesných veřejných Daisy modelů; 29 původních detailních domů náměstí Svobody přeneseno z HTML.

24 původních obloukových vstupů a výstupů skutečně fyzicky průchozích; souvislý severnější úsek západního podloubí zhruba 118 m skrze 11 domů, včetně opačného směru po odnačtení a opětovném načtení. Samostatný jižní dům č. 23 má ověřený vstup/výstup; spojovací část u Tržní 24 zatím nepopsána jako souvislá, vyžaduje samostatný převod původního sousedního domu. Zdrojové testy používají skutečnou chůzi a automatické streamování terénu. Skutečné Windows GPU, zvuky uživatele a min. 30 FPS zůstávají neověřené.

## Etapa 40 – propojení Tržní 24

Původní základní geometrie domu Tržní 24 přenesena přímo z HTML (42 trojúhelníků). Původní zdrojová veřejná pěší cesta 48246464 má šířku 3 m a v původním HTML bylo 29/29 vzorků průchozích; nově fyzicky vyříznuto přesně 18,69 m² zdrojových stěn v této veřejné trase, doplněna neutrální náhrada stěny a stropu dle zdrojového rozsahu 3×3,1 m pouze uvnitř původního vlastníka. 58 runtime vizuálních/kolizních trojúhelníků. Původní dodatečný dekor fasády ponechán mimo hru, protože zasahuje 16,44 m² do sousedního vlastníka. Nejde o zaměřený skutečný interiér; pouze průchozí veřejné podloubí. Souvislý skutečný fyzický průchod nyní zhruba 133 m v obou směrech včetně spojovací části přes Tržní 24, po streamovacím odnačtení a načtení, 30/60 Hz. Ověřená vedlejší stěna zůstává uzavřená. Celkem 936 detailních objektů; žádné nové mise ani rozšíření.

## Etapa 41 – původní motorka a jezdec

Přímý převod původního HTML `fm-data/moto.js`: 6 přesných dílů (11 652 trojúhelníků, rozvor 1,421 m, poloměr kol 0,3335 m), originální barvy, normály, materiál a obě světla; kontrola odhalila obrácený směr téměř všech zdrojových trojúhelníků proti původním normálám, opraveno pouze pořadí indexů, nikoli tvar či počet ploch. Sedící výchozí postava je skutečná původní r97_13 se zdrojovou obrazovou texturou a zachycenou původní pozicí animace `drive` (1 648 dalších trojúhelníků a zdrojové umístění .97). Obojí je registrováno se SHA-256 jednotlivých zabalených dílů. Je to první jízdní model, nikoli nová minihra: u stojícího auta nebo přímo v něm stiskni B pro výměnu v jednom parkovacím místě, E nastoupit/vystoupit, WASD řízení, mezerník brzda. Zpět B při stání; pokud není prostor pro širší auto, výměna se neprovede. R/mapový přesun obnoví auto. Dvě zaoblené fyzické podpěry kol a vlastní úzký kolizní obal, samostatné řízení, plynulé rychlostní omezení zatáčení, brzdění, náklon a natočení přední vidlice; aktuální limit 97 km/h. Izolovaná skutečná jízda na mapové Pekařské, přední/zadní pohyb, řízení, zastavení, odmítnutí výměny při překážce, fyzický náraz do zkušební stěny, skutečné B/E, návrat do auta ověřeny při 30/60 fyzikálních Hz. Při 2 s akcelerace ujede cca 17,4–17,5 m bez boční kolize. Zatím pevným posedem a vizuálním náklonem, nikoli plná simulace pádu, skoku či dynamické animace rukou, samostatné trvale zaparkované vozidlo nebo originální motorový zvuk. Windows/GPU a min. 30 FPS neověřeny.

## Etapa 42 – striktní zóna Zámecké náměstí, zámek a okolí 250 m

Od 21:54 platí pořadí uživatele: nejdřív kompletní Frýdecké Zámecké náměstí se zámkem a pásmem 250 m, potom stejný rozsah náměstí Svobody v Místku, potom všechna sídliště (Slezská, Novodvorská, ČSA, Riviéra, Anenská a ostatní). Nevytváříme další mise, nezvětšujeme mapu a nepokračujeme v ladění vozidel, dokud není město dotažené. Existující hratelná motorka zůstává.

Reprodukovatelná inventura původního polygonu náměstí a právního půdorysu zámku, sjednocených a rozšířených o 250 m. Zahrnuty všechny intersectující mapové objekty, nikoli jen centroidy: **163 objektů, 135 registrovaných detailních modelů (před blokem 133), 28 zástupných objektů**. 31 původních detailních domů náměstí včetně zámku již bylo v registru, ale registrace není důkazem vizuálního dokončení. V právě kontrolovaném veřejném indexu 390 Daisy studií nebyl pro zbývající vlastníky této zóny nalezen přesný mapový ID; zbývající 28 proto vyžaduje samostatnou dohledanou zdrojovou geometrii nebo novou exteriérovou studii, ne slepé přejmenování jiné stavby.

Přímý převod dvou skutečných původních HTML objektů: Kaufland na Revoluční 3470 a Hruška na Růžovém pahorku 547. 2 019 původních trojúhelníků, 30 sdílených zdrojových textur včetně nápisů a transparentního prvku, půdorysné IoU 99,66 % a 99,42 %, žádný překryv jiného vlastníka. Opraven také původní nadměrně vysoký kolizní strop: skutečné původní střešní roviny a právní ring; odebrány pouze vlastní staré kolizní plochy, všech 448 sousedních trojúhelníků byteově shodných. Čtyři fyzické paprsky, dvě skutečná zastavení chůze a opětovné načtení ověřeny při 30/60 fyzikálních Hz. Interiér ani samostatné malé střešní detaily s kolizí nejsou součástí tohoto kroku. Windows/GPU a 30 FPS dosud neověřeny.

Samostatná fyzikální kontrola celé zóny skutečně načetla všech 135 detailních meshů (1 698 788 trojúhelníků a 139 texturovaných povrchů; souhrn, nikoli současné vykreslení všech modelů). Zámek samotný je stále původní 125 137trojúhelníkový model včetně původních barev a tagů. První fyzický test veřejného zámeckého průchodu odhalil nízký kolizní práh při konci původní vstupní trasy. Opravena pouze 3,04m zdrojový veřejný otvor, selektivně 24 kolmých podzemních základových trojúhelníků (6 zachovaných fragmentů mimo otvor); vlastní vizuální model a ostatní stěny beze změny. Skutečná původní trasa cca 15,1 m oběma směry po odnačtení a načtení, nikoli otevření neveřejných prostor.

Podrobný rozsah a přesná vlastní ID: `tools/zamecke_zone_qa.json`, zdrojový převod `tools/zamecke_retail_qa.json`; další práce v této zóně pokračuje, žádné prohlášení o dokončeném 250m území.

## Etapa 43 – zámecká zeď a ověření vlastních zdrojů

Přímý převod skutečné původní `zam229Wall()` podél Zámecké: 19 úseků, 59,4 m původních staničení (61,94 m podél skutečné zdi), 771 kamenných čel, 279 železných prutů, 5 941 zdrojových trojúhelníků a původní barvy. Fyzický obal vychází přímo ze zdrojové bariéry ±0,32 m; odstup jeho hrany od osy silnice nejméně 3,408 m, bez zásahu do cizího mapového domu. 19 skutečných kolizních paprsků, tři zastavení skutečné pěší postavy a fyzická jízda autem cca 64,4 m tam i zpět bez boční kolize při 30/60 fyzikálních Hz. Původní kamenná zeď se již nevydává za pouhou plánovanou práci.

Dodatečně prověřený uživatelův původní balík pracovních modelů z 19.–22.12. V aktuální zóně **113 z 113 odpovídajících modelů již bylo skutečným zdrojem aktivních modelů**; shodné model ID i počty trojúhelníků. Všech 61 texturovaných povrchů (69 974 texturovaných trojúhelníků) má v zabalených datech přesně stejné zdrojové obrazové bajty jako původní GLB. U těchto 61 povrchů s jednoznačnou zdrojovou identitou obnoven přesný původní roughness/metallic; ostatní zasklení a materiálové vlastnosti zůstávají zatím samostatná kontrola. Žádné privátní zálohy nebyly vloženy do repozitáře. Reprodukovatelná kontrola `tools/zamecke_source_archive_qa.json`, `tools/test_zamecke_source_archive.gd`.

Počet budov v zóně se nemění: 135/163 detailů, 28 stále zástupných. Zeď je samostatný krajinný prvek. Pokračujeme pouze v této zóně, dokud není dotažena, bez dalších misí či změn rozsahu. Windows/GPU a min. 30 FPS stále nejsou ověřeny.

## Etapa 44 – Na Půstkách, park a terasové parkoviště

Přímý převod skutečné původní HTML funkce `pusPark18()`: 212 zdrojových meshů, 7 510 trojúhelníků, původní pergola, opěrné zdi, výsadba, lavičky, kontejnery, dvě úrovně parkování, rampy, žulové povrchy a nápadné konstrukční prvky. Nejde o nový odhad nebo samostatnou minihru. Odkryté obvodové okraje doplnilo 198 neutrálních kamenných trojúhelníků přesně od původní hrany po stávající terén; vršek ani průchozí plochy se nemění. Místní původní fyzický povrch je v části teras až 2,64 m nad starým výškovým rastrem Godotu, proto byly zavedeny 2 650 skutečných zdrojových podlahových trojúhelníků a 5 330 fyzických kolizních trojúhelníků (přesná podlaha, opěrné/ochranné prvky, zdrojové bariéry). Původní strom kolidující s novou terasou přesunut přesně podle starého HTML, žádné nové neověřené stromy. Výšková funkce se na těchto plochách používá i pro postavu, bezpečné umístění a výšku kol vozu; mimo terasy je stávající terén beze změny.

72 skutečných fyzických výškových paprsků, maximální odchylka 0,01843 m od původní analytické zdrojové plochy. Pěší smyčka kolem obou ramp 129 m tam i zpět, skutečné zablokování u opěrné zdi, jízda vlastní Octavií po obou rampách v obou směrech (cca 12,5–12,6 m na směr), ověřeno při 30/60 fyzikálních Hz. Source geometrii, textury a fyziku dokládají `tools/zamecke_pustky_qa.json` a `tools/test_zamecke_pustky.gd`. Zámecká oblast stále 135/163 detailních budov, 28 zástupných; park je samostatný krajinný prvek. Pokračuje se v této oblasti, bez rozšiřování mapy či nových misí. Windows/GPU a min. 30 FPS zůstávají neověřeny.

## Co vyzkoušet nejdřív

- **M → F:** přímo Pekařská, mezi novými modely na J. Božana, Pekařské, Josefa Kavky a Novodvorské. Bez úkolu či bodování; volná jízda a chůze.
- **M → U:** náměstí Svobody v Místku, pěšky k autu. **M → 6:** Dobrá nádraží.
- **M → 9:** vlak Frýdek-Místek ↔ Dobrá. **M → Y:** pilot MHD 309; Tab v mapě, poté Y: 310 zpět. E nástup/výstup, V interiér autobusu. Pro body zůstaň uvnitř celou jízdu a vystup v cíli.
- **B:** u stojícího vozidla přepíná auto/motorku. **M → 0:** Frýda Drift. **WASD:** pohyb/řízení, mezerník skok pěšky nebo brzda ve vozidle. R návrat, Backspace vyproštění vozidla.
- **F10:** pauza/nastavení, F3 výkon, F4 úsporná grafika, F5 úkoly, F6 mute, F7/F8 hlasitost, F9 zaznamená 30 aktivních sekund FPS do CSV.

Pokud chceš testovat souvislou trasu bez zácp, v F10 vypni „Živý provoz a chodci“; vlastní auto, vlak a pilotní autobus zůstávají. Výchozí režim je normální živé město.

Mapa má zmrazený rozsah 33,62 km²; nejde o celé správní území. Testovací ZIP z 18:00 má 18 originálních herních zvuků, čtyři transportní úkoly (600 bodů) a dva zkušební úseky MHD. Novější zdrojová větev má navíc tři ověřené pilotní úseky MHD celkem, dva automobilové a dva pěší úkoly (až 1 350 bodů), volitelný řídký provoz, F12 ruční snímky a další vylepšení popsaná níže. Vlak je funkční v obou směrech. Některé budovy mají pouze zástupné fasády. Celá silniční cesta mezi Místkem a Dobrou funguje bez NPC, s živým provozem v opačném směru a při některých fyzikálních frekvencích zůstávají zácpy. Aktuální výsledek min. 30 FPS na tvém PC ani grafika Windows nejsou ještě ověřeny; F3/F9 jsou tu právě pro tento test. Podrobnosti viz [ROADMAP](ROADMAP.md) a [kontrola vydání a návod k playtestu](RELEASE-2026-12-30-1800.md).

## Vývoj po checkpointu 18:00 • etapa 19

Stabilní testovací checkpoint z 18:00 zůstává reprodukovatelný.
Ve vývojové větvi přibyly dva **autem absolvované výlety**:
M → 3 (Místek Riegrova) nebo M → 6 (Dobrá nádraží) aktivuje příslušný směr, tyrkysová trasa a další bod se zobrazí v mapě. Projdi postupně kontrolní body skutečnou jízdou a bezpečně zastav u cíle; přeskok mapou a opuštění auta úkol ruší. Za každý směr 250 bodů a 100 bonus za oba, dohromady až 1 200 bodů ze všech šesti úkolů. Nové automobilové úkoly mají oddělený místní profil, aby původní 18:00 verze dál přečetla svůj starší transportní profil. Pro test bez zácp lze v F10 vypnout NPC. Ukazatel v HUD míří k nejbližšímu pokračování vyznačené trasy, ne k přesným dopravním odbočkám; při vzdálení zobrazí „Mimo trasu“, v cíli vyzve k zastavení. Důvod přerušení jízdy zůstane krátce v HUD.

Po mapovém přesunu pěšky/autem se krátce zobrazí načítání okolí. Výslovný fyzikální dotaz připraví novou kolizní oblast před obnovením pohybu, bez dalšího přesunu hráče, bez běhu dopravy nebo bodů po dobu načítání. Záměrné mapové načítání není aktivní herní FPS; F9 jej nezapočítá; měření obnoví až první běžný fyzikální krok, i při 30 Hz s více vykreslovacími snímky mezi kroky.

## Vývoj po checkpointu 18:00 • etapa 20

**M → H**: třetí ověřený pilot MHD, linka 310 od Krytého bazénu k Anenské (537 m). Je to samostatný zkušební úsek, ne úplná linka, bez bodů a bez změny starého postupu; stávající M → Y a Tab/Y zůstávají. Dveře, nastoupení/vystoupení, interiér a fyzikální jízda s živými NPC ověřeny při 30 i 60 Hz. Opačný úsek 309 Anenská → Krytý bazén zůstává mimo hru: tvar projde, ale živá doprava jej přibližně po 330–343 m zablokovala.

Úplný audit 22 archivních úseků 309/310 (17,165 km): 17 bez statického kontaktu, pouze tři splnily i zdrojové masky a křivost, dva už provozujeme. Nový 310 pilot je odvozen s malou ověřenou herní korekcí (15 vzorků, nejvýše 0,45 m). Zdrojové archivní trasy se nemění. Podrobnosti `tools/bus_full_leg_qa_summary.json`, reprodukce `tools/extract_bus_extra_pilot.py`, `tools/audit_all_bus_legs.gd` a `tools/bus_leg_mask_qa.py`.

Pro návrat zpětné vazby F9 je v nástrojích `python tools/fps_report.py cesta-k-CSV` (volba `--json`), odděluje režimy a skutečné rozměry okna, počítá minimum, 1% low, P95 a propady pod 30 FPS a odmítá vadná data. Jen naměřené snímky; netvrdí výkon mimo záznam.

## Vývoj po checkpointu 18:00 • etapa 21

**M → U:** pěší výlet na náměstí Svobody v Místku, Farním náměstím až k autu na U Staré pošty. Devět postupných bodů na fyzicky ověřené trase, zelený 3D ukazatel, zelená trasa v mapě a směr/vzdálenost v panelu F5. Běh i obyčejná chůze fungují; bod se počítá až na zemi a bez skoku po mapě. Za první skutečné dokončení 100 bodů, dohromady až 1 300. Oddělené `.walk` uložení zachová čitelnost dřívějšího profilu a automobilových bodů. Reset, přemístění nebo předčasný nástup úkol ruší. Mapa/F10 pauzuje.

Zdrojově označené body se shodují s dříve fyzicky prošlou trasou; při 30/60 Hz se znovu prošlo 333 m s živými NPC (peak 14 aut a 13 chodců), nulový kontakt s NPC, funkční nástup do auta. Nejde o nové modely ani rozšíření mapy.

## Vývoj po checkpointu 18:00 • etapa 22

Oprava souběžného čtení sdílených textur při streamování: před úpravou se při zátěžovém testu čtyř dekódovacích vláken objevily tři nesouhlasící obrázky ze 768 načtení a varování nedokončeného JPEG. Čtení stejného souboru (seek/read) a slabá material cache jsou nyní uzamčené po krátkých kritických sekcích. Po opravě prošlo 768 přesných digestů 64 různých textur i 128 souběžných hlavních uploadů, bez změny zdrojových obrázků.

U 145 přesně auditovaných PBR ploch Daisy vznikají nyní jen tři shodné sdílené varianty materiálu (místo 145 samostatných objektů), s identickou drsností, metalicitou, alfa režimem, barvami a texturou. Slabé reference umožní uvolnění streamovaných objektů. Ověření 886 modelů, 4 723 texturovaných ploch, 22 výslovných průhledných ploch a 154 přesných Daisy modelů. Izolovaná tvorba těchto variant v headless testu klesla přibližně z 27–37 na 2–3 ms; nejde o měření celé scény, GPU ani výsledných FPS. Na mapě a modelech se nic prostorově nemění.

## Vývoj po checkpointu 18:00 • etapa 23

**Dobrá:** M → 6, bezpečně zastav a E vystup; poblíž ověřeného přístupu se nabídne pěší úkol na nástupiště. Zelené body vedou po veřejném přístupu a přes oba konce herní rampy; vyžaduje se skutečné dosažení horní úrovně nástupiště, nestačí běžet pod ním. Za první dokončení 50 bodů (celkem nyní až 1 350), oddělené `.station` uložení zachová dřívější postup. Úkol funguje i po reálné jízdě autem z Místku, bez přesunu vlaku ani umělého přeskoku k nástupišti. Kontrolní body pěších/automobilových úkolů používají krátké originální UI upozornění, respektuje F6 a hlasitost.

Fyzicky ověřeno 57 m od standardního mapového startu (při řízení podle ukazatele ~51 m) v živém městě; navíc spojitý výlet autem 6,93 km v klidném testovacím režimu, zabrzdění, normální výstup a dalších ~32 m pěšky se zapnutým provozem v Dobré. 30/60 Hz, žádné NPC kontakty, 250 + 50 bodů. Vlaková služba a velikost mapy beze změny. Tato nová funkce je zdrojová, nemění testovací vydání 18:00.

## Vývoj po checkpointu 18:00 • etapa 24

**F12:** ruční uložení skutečného snímku herního viewportu do `user://fm-screenshots/` (PNG + malý JSON s herním režimem, polohou, kamerou, časem a rozlišením). Žádné automatické snímání plochy ani upload. V Godot editoru Project → Open User Data Folder. F9 během záměrného zachycení a ukládání snímku nezapočítává tuto operaci. Headless žádný herní screenshot nevytváří; hlásí omezení. Ověřen zámek proti přepsání, formát a metadata na syntetické testovací fixture i skutečná F12 headless větev; grafické zachycení na Windows ještě vyžaduje playtest.

## Vývoj po checkpointu 18:00 • etapa 25

**Historický režim, zrušený na žádost hráče 19:39 CET:** Q → T byla volitelná časovaná arkáda NEON 45 s čistě abstraktními svítícími kruhy na obrazovce, konec kola po 45 sekundách a nejlepší skóre uložené místně až po úplném kole. R volná hra, T opakování, Q/Esc návrat. Dva původní fiktivní efekty zůstávají, žádné NPC ani skutečný svět nejsou cílem minihry; čas i fyzika města jsou pozastavené. F6/F7/F8 fungují i v arkádě, F12 je ruční snímek viewportu pouze s dostupným rendererem. Časovka, neúplné a volné kolo, blokace po skončení, nové maximum, obnova zálohy i skutečný městský pause/resume prošly kontrolou. Grafický výstup na Windows ještě není ověřen.

## Vývoj po checkpointu 18:00 • etapa 26

Nativní malý rychloměr při jízdě vlastním autem: skutečná rychlost z fyziky v km/h, D/N/R podle směru pohybu, indikace brzdy a grafický pruh. Nejde o změnu rychlosti, mechaniky vozidla nebo převodovky. Automaticky se skryje pěšky, v MHD/vlaku, driftu, mapě, pauze a arkádě. V logickém viewportu 1280×720 nepřekrývá ovládací text a nevstupuje do myši; skutečný zobrazený vzhled na Windows čeká na test.

## Vývoj po checkpointu 18:00 • etapa 27

Nenápadná pomoc s výkonem: jestliže dvě po sobě jdoucí pětisekundová okna skutečné aktivní hry obsahují alespoň 20 % snímků pod 30 FPS, zobrazí se jednou krátká rada F4 (v úsporném režimu F9). Jediný zásek, pauza, mapový přesun ani změna režimu/rozlišení radu nespustí. Hra nikdy sama grafiku, stíny ani NPC nemění. Není to záruka 30 FPS; po měření lze analyzovat F9 CSV. Test injektovaných intervalů a skutečného HUD v Godot headless prošel, fyzické Windows FPS ještě neověřeny.

## Vývoj po checkpointu 18:00 • etapa 28

**F10 → Méně aut a chodců:** volitelně přibližně poloviční limit NPC (běžně 14/13 → 7/7, úsporná grafika 7/6 → 4/3), i v menších místních zónách, bez změny fyziky, vlaků, autobusů nebo zdrojové mapy. Výchozí režim zůstává původní běžný provoz. Stále lze vypnout NPC úplně pro samostatný test silnic. Kliknutí, uložení a návrat výchozího nastavení ověřeny.

V řídkém provozu projel Místek → Dobrá celý 6,95km postup při 30 i 60 Hz bez NPC/bočních kontaktů, 7 aut ve špičce. Zpáteční testy nadále uvízly bez kontaktu, podle rozložení NPC u Dobré nebo v okolí Slezské. Není to vyřešení všech dopravních zácp ani garance FPS. Reprodukovatelná diagnostika `tools/test_mistek_dobra_drives.gd -- --live-traffic --sparse-traffic --physics-hz=30` (nebo 60).

## Vývoj po checkpointu 18:00 • etapa 29

Když hráč drží plyn alespoň 2,5 s, prakticky stojí a skutečná pozice jiného herního vozidla zasahuje do konzervativního prostoru vpředu, zobrazí se nenápadná rada ke couvnutí nebo snížení provozu (F10). Žádné automatické řízení, odsunutí, skok ani změna NPC; rada není tvrzení, že je celá zácpa vyřešená.

Audit `tools/audit_npc_lane_masks.py` pro základní runtime NPC dráhy: 242 smyček / 192 528 bodů, žádný střed mimo silniční masku, 4 189 hraničních vzorků obálky pro další prověření. V obou konkrétních oblastech zácpy u Dobré mají dotčené NPC trasy všechny kontrolované vzorky na silniční masce. Nejde o geometrické potvrzení skutečných pruhů; další prioritou je dynamické řízení křižování, nikoli naslepo měnit zdrojovou mapu. Experiment s malou rezervací křižovatek neprošel regresí a není ve hře.

## Vývoj po checkpointu 18:00 • etapa 30

Dopravní zvuk nyní používá nejvýše dva stabilní prostorové zdroje, svázané s konkrétními živými NPC podle interního ID. Přibližně stejně vzdálená vozidla nepřehazují přehrávač každým fyzikálním krokem: při skutečné změně nejbližšího okolí původní zvuk ztichne před přesunem zdroje, nástup a výška tónu se plynule mění. Dva zdroje dohromady nepřekračují původní nominální zisk; poslech zevnitř autobusu tlumí okolí podle herního mixu. Stávajících 18 originálních efektů, hlasitost, mute a pauza zůstávají. V Godotu 4.7.2 ověřeny syntetické přechody, skutečné NPC v produkční scéně při 30/60 fyzikálních krocích, vypnutí a obnovení provozu, F6 a původní PCM/routing. Slyšitelný výsledek na Windows zůstává k ověření. Z izolovaného testu Frýda Drift odstraněn skutečný únik jednoho prázdného uzlu zobrazení; uzel je nyní vlastněn scénou již při jejím vytvoření.

## Etapa 30 • nové detailní exteriéry Daisy

Do samotného Godot projektu přibylo **14 nových modelů (900 detailních objektů celkem, z toho 168 přesně spárovaných Daisy modelů)**:

- J. Božana 3129/3130 a 3131/3132/3133 (2 právní modely).
- Pekařská 3125/3126, 3127/3128, 3123/3124, 3120/3121/3122 (4 modely).
- Josefa Kavky 3115 a Pekařská 3116, 3117 (3 modely).
- Novodvorská 3053, 3054, 3055, 3057, 3058 (5 modelů).

243 texturovaných povrchů, 107 771 zdrojových trojúhelníků, zachované zdrojové materiály (texturované .84, hladké .32 roughness, metallic 0), stávající texturový limit 384 px a mipmapy. Žádné sloučení nezávislých právních objektů, žádná simulace neověřených interiérů. Ověřená mapová shoda půdorysů 94,55–96,65 % IoU; společné skupiny mají společný terénní datum a současně přepínají vizuální fallback. Regenerace všech 376 původních stavebních bloků pro ověření vlastnictví zachovala geometrii byte-for-byte; upravené jsou pouze příslušné maskové rozsahy sedmi bloků. Dosavadní geometrické kolizní hmoty zůstávají (nejde o kolizi každého detailu balkonu nebo vikýře), bez dvojitých kolizních těles. Ve skutečné scéně Godot ověřeno všech 14 modelů, jejich 14 střech, 14 bočních paprsků, fyzické zastavení postavy na 14 stěnách, pět atomických skupin, odnačtení a opětovné načtení při 30 i 60 Hz. Nové zdroje nebyly deformovány mimo nutné prodloužení základů; při vzdáleném pohledu přecházejí na původní fallback. Nepodařilo se bezpečně odstranit další malou geometrii bez zásahu do texturních komponent, ponechány všechny zdrojové trojúhelníky. Grafické QA na Windows ještě vyžaduje playtest. Neznámé zadní strany zůstávají neutrální a nelze je prohlásit za přesný zaměřený exteriér.

Veřejný zdrojový index obsahuje 390 studií, 154 již bylo integrováno před touto dávkou. Z 20 zbývajících nezablokovaných kandidátů bylo ručně vybráno 14 vnitřních mapových objektů s jednoznačnou vazbou a obnovitelnými kontrolami sousedních modelů. Šest vnějších kandidátů, blokované/částečné studie a soukromé zálohy se do hry automaticky nepřenášejí. Rozsah mapy se nemění. Podrobná kontrola v `tools/daisy_import_batch_qa.json`, generátor `tools/import_daisy_inner_batch.py` a explicitní [výběr veřejných zdrojů](tools/daisy_import_selection.json).

Od 19:07 je další vývoj misí a bodování pozastaven. Nejdříve dokončujeme vzhled stávajícího města a bezpečnou integraci domů, potom fyziku postavy, auta, motorky, arkádového letu a padáku. Motorka je v první funkční verzi etapy 41; vrtulník, fiktivní stíhačka a seskok padákem zatím nejsou přenesené z HTML prototypu. Stávající úkoly zůstávají zachovány, ale nejsou prioritou.

## Etapa 31 • opravy skutečného Windows playtestu a přímý převod HTML

- **Pruhy na fasádách:** dosavadní Godot shader odhadoval sklo z barvy a přidával do něj světla z prostorové mřížky, která mohla rozsvěcet bloky na zdech. Tento odhad a periodické pruhy zrušeny. Z původních souborů HTML `square-gfx-ao.js` a `square-gfx-glass.js` přeneseno všech 31 odpovídajících modelů náměstí: **1 038 988 přesně spárovaných vrcholů, 6 728 původně označených skleněných vrcholů**, původní AO, barvy a gradace skla. Ověřena shodná topologie, indexy, normály, souřadnice a původní barvy. Okna svítí jen podle původního klíče konkrétního okna, nikoli náhodných světových polí na fasádě. Ostatní neoznačené fasády se nevydávají za sklo. Skutečný Windows obraz po opravě čeká na opětovný playtest.
- **Rubikovka:** v headless Chromiu spuštěny původní funkce HTML `streetWorld()` a `buildRubikInterchange()` a zachyceny jejich skutečné materiálové/geometrické skupiny. Původní přesná horní plocha, spodní stěny, opěrné konstrukce, svodidla, zábradlí, obruby a označení, nikoli nově odhadnuté pásy. 50 802 portovaných trojúhelníků, horní plocha 2 469 m². Původní zjednodušené horní pásy jsou v překryvu odříznuté, spodní jízda a okolí jsou zachované. 21 138 trojúhelníků skutečných stavebních kolizí a odstraněný odhadnutý pilíř zasahující do dolní komunikace. Dvě spodní jízdy a jedna horní (cca 161 m v každé frekvenci) skutečně prošly při 30 i 60 Hz bez bočních kontaktů; 57 dosavadních mostních kontrol prošlo. Navazující dlouhý návrat Dobrá → Místek odhalil kontakt s vrchním okrajem spodní zdi, kterou původní HTML při jízdě na horní ploše ignorovalo. Pouze 166 vrcholů kolizní spodní stěny bylo sníženo pod skutečnou horní plochu, beze změny jejího viditelného modelu. Po opravě oba skutečné zpáteční testy 6,597 km při 30/60 Hz bez bočních kontaktů; vpřed před toutéž lokální opravou prošlo 6,937 km při obou frekvencích.  Grafický výstup na Windows ještě neověřen.
- **Ovládání auta:** jemnější reakce ve vyšší rychlosti; mezerník při zatáčení a pohybu vpřed krátký smyk maximálně 0,184 rad (20 % z limitu dosavadního speciálního driftu), následná stabilizace a stále přímé brzdění do zastavení. Doložena fyzická jízda ve 20 m/s, ruční brzda, návrat ze smyku a přímé zastavení při 30/60 Hz. 
- **Zvukové provizorium:** potlačen původní bílý šum a kovově působící sinusové údery kroků, samostatné tlumené běh/chůze na tvrdém nebo měkkém povrchu, měkčí klakson, nižší zisk. Celkem 20 původních klipů; uživatel později dodá vlastní licenčně použitelné zvuky. V dummy audiosystému ověřen PCM, routing a trigger, nikoli kvalitativní poslech.
- **Zrušený režim:** izolovaný trénink Q/NEON/laser odstraněn z runtime, ovládání a testů. Bez náhrady minihrou. Normální městská hratelnost, mapa, zvuk, vlak a drift zůstávají. Normální herní zbraně zatím čekají na samostatný návrh mimo tento blok.

Nový cíl z konkrétního feedbacku: přímá vizuální a funkční parita s fungujícím HTML prototypem, nikoli další nezávislé zjednodušování nebo mise. Magistrát Radniční 1148 je v revizi dle veřejné fotodokumentace a potvrzení sochařské výzdoby; vstup, nápis a plastiky zatím nejsou hotové.

## Etapa 31 • Novodvorská za hranicí vnitřního výřezu

Tři samostatné již existující veřejné modely Novodvorská 3061, 3062 a 3064 jsou nově skutečně vloženy do Godotu v odpovídajících geografických vnějších mapových objemech. Přibylo 41 texturovaných povrchů a 21 803 trojúhelníků; celkem 903 detailních objektů, 171 přesných Daisy modelů. Půdorysy odpovídají 96,25–96,59 % IoU, žádný cizí mapový objem nepřekrývají. Zachovávají existující vnější kolizní proxy, vlastní vizuální fallback masky a zdrojové materiály. Nevyměňují lepší legacy modely. Podklady ze stejné veřejné větve ověřeny SHA; nová plocha mapy nevznikla. Vývoj pokračuje v `godot-development`, testovací checkpoint s 14 předchozími modely z 19:29 zůstává reprodukovatelný.

## Vývojová větev 14 • Jižní a západní rozšíření

Tato pracovní verze v `godot-development` rozšiřuje souvislý výškový terén o 1 024 × 768 m (0,786 km²) na jihu východního výřezu. Podkladové silnice, chodníky, voda a mapa navazují na původní hranici. Pěší postava i auto v automatizovaném fyzikálním testu projely hlavní silniční napojení tam i zpět; samostatnou mapovou pěší cestu lze projít přes hranici. Druhá krátká obslužná větev končí u hranice, není průjezdnou silnicí. Nedokončené okraje zastaví hráče místo přechodu do prázdna. Podrobná kolizní a zobrazovací síť se načítá v nejvýše devíti okolních dlaždicích; levnější vzdálené sítě mají shodné 2m okraje. Přibylo 360 jednoduchých prostorových objemů se skutečným mapovým půdorysem a výškou z existujícího zdroje, nikoli nových ručně ověřených modelů Daisy. Čtyři přesahující půdorysy čekají na další terén. Fasády, okna a ploché střechy jsou dočasné stylizace. M → P tě přesune autem do nového výřezu na existující obytnou komunikaci. V novém bloku je 259 zástupných stromů z původní mapy, tři okruhy aut (1 138 m) a 15 pěších tras (2 326 m). Kvůli krátkým částečně společným okruhům je jižní provoz omezen na šest aut a devět chodců, v úsporném režimu tři a pět; mimo výřez zůstává původní rozpočet. Nejde o reálný jízdní řád ani přesně ověřené jednotlivé dřeviny. Celkový pokrytý terén je nepravidelný celek 25,36 km², nikoli celý Frýdek-Místek a Dobrá.

Vývojová větev také přidává pěší skok mezerníkem, 18 původních zvukových efektů (F6 vypnout, F7/F8 hlasitost, H klakson; ve vlaku interiérový ruch, dveře a brzdění; v MHD motor, dveře a vzduchová brzda) ; někdejší izolovaný režim Q byl na žádost hráče zrušen. V autě mezerník stále brzdí. Stávající vlak Frýdek-Místek–Dobrá prošel celým 10,56km testem obou směrů s nástupem a výstupem na obou koncích; nové koleje na Riviéře zůstávají pouze vizuální. Testy běží bez grafického okna; vizuál, kvalita zvukového mixu a 30 FPS na cílovém PC ještě nejsou ověřeny. V průběhu zdrojového vývoje zůstávala hratelná větev na prototypu 12; další ověřený checkpoint je etapa 18. Ve zdrojové verzi je ověřeno 360 střešních a 360 bočních fyzikálních průsečíků i zablokování postavy na skutečné generované stěně. Čtyři mapové trasy byly dokončeny oběma směry při 30 i 60 fyzikálních krocích/s (2 032 m v každém režimu); Po úpravě spodních hran kolizního obalu auta proběhly všechny nové trasy při 30 i 60 Hz bez bočního kontaktu; několik příznaků stěny odpovídalo téměř svislým podlahovým normálám. Ověřen je také skutečný náraz do stěny, který zastaví auto. Toto není měření FPS ani dokončené vizuální QA.

Západní výřez v Místku rozšiřuje souvislý terén o dalších 1 024 × 768 m (0,786 km²); celkem nyní 26,15 km² v nepravidelném obrysu. Západní hranu původního terénu propojuje 385 shodných výškových vzorků, 14 párů silničních a osm pěších průřezů mapové masky. M → Z přenese auto na Vojtěcha Martínka v novém západním bloku. Ověřeny byly Vojtěcha Martínka, Kvapilova, dvě jednosměrné větve Beskydské a Příborská ve zdrojovém směru (7 průjezdů / 1 899 m při 30 i 60 Hz bez bočních kontaktů). V západním bloku je dalších 312 zástupných mapových objemů, 17 přesahujících hranici čeká na další terén. Pěší a automobilové kolize a 624 střešních/bočních průsečíků ověřeny v headless. Jde o geometrické podklady, ne ověřené fasády; západní výřez má 89 zástupných stromů, 59 pěších tras (5 244 m) a jeden první automobilový okruh (366 m). Druhý kandidátní okruh je zadržen kvůli koliznímu konfliktu na sdíleném uzlu, proto max. dvě současná auta; detailní mosty a úplný provoz dosud chybějí. Mapa automaticky přepočítá měřítko pro obě rozšíření.

Severně od západního výřezu přibylo dalších 0,786 km², celkem 26,94 km² terénu. Nový blok je připojen ke starému městu i k západnímu výřezu, s 898 shodnými výškovými vzorky; společné normály sousedních 2m/8m sítí jsou ověřeny v datech. M → X přesune auto na ulici 17. listopadu. Ověřeno 12 jízd po zdrojových komunikacích 17. listopadu, Raisova, Kollárova a dvě větve Beskydské, 3 495 m při 30 i 60 Hz bez bočního kontaktu. V novém výřezu je 163 dočasných prostorových objemů; 14 využívá vnitřní mapové půdorysy BU v centimetrové přesnosti, dvě překrývající se vnější náhrady zůstaly mimo. 326 kontrol střešních a bočních průsečíků i pěší/automobilová kolize prošly. U jediného společného rohového texelu atlasu přetrvává rozdíl barev; terénní výšky a kolize jsou na obou hranách přesné. Poslední blok má 51 stromů, 68 pěších tras (5 549 m) a první spojitý okruh aut 908 m na ulici 17. listopadu propojující oba západní výřezy. Jeden bezpečný okruh je potvrzen skutečným pohybem NPC i hráčovým průjezdem s provozem při 30/60 Hz; další křižovatky a úplná dopravní logika zatím čekají.

Jižní blok Stará Riviera přidává další 0,786 km², celkem 27,72 km². M → C přesune auto na Stará Riviera. 513 výškových vzorků navazuje přesně na původní terén; sedm silničních a tři vodní průřezy masky jsou spárované. Čtyři existující komunikace (Stará Riviera, 28. října, Říční a Jamnická) prošly osmi jízdami v obou ověřovaných fyzikálních frekvencích (1 512 m v každé, bez bočních kontaktů). Přibylo 276 jednoduchých mapových objemů; dalších 16 přesahuje hranici. Celkem 1 111 nových zástupných objemů v rozšířeních, nikoli nových detailních modelů. První železniční audit potvrzuje zdrojovou osu délky 680,74 m přes starý a nový terén, ale mosty, křížení a skutečný výškový profil ještě čekají na ověření; V terénu a šedě na mapě je zatím 979,74 m pouze vizuálních úseků, čtyři oddělené části mimo neověřená křížení. Nejde o provozní trať; původní vlak Frýdek-Místek–Dobrá zůstává beze změny. Na Riviéře přibylo 212 stromů a 41 pěších cest (4 774 vzorků), ověřených průsečíky a pohybem chodců; 192 směrových silničních segmentů zatím neposkytuje žádný bezpečný uzavřený okruh. Místo umělého místního okruhu je nyní část Riviéry obsluhována skutečným zdrojovým okruhem přes sousední výřez Nová Skotňa.

V pátém výřezu východně od Riviéry je dalších 0,786 km², celkově 28,51 km². M → V spustí auto na Nové Skotni. Nová Skotňa, Jamnická, Pod Křížovou a Pod Hůrkama jsou napojené přes původní terén i přes Riviéru. Devět jízd po existujících zdrojových komunikacích (2 208 m v každém režimu 30/60 Hz) proběhlo bez bočního kontaktu, jednosměrka respektována. Přibylo 144 zástupných mapových objemů, 9 přesahů je zadrženo; celkově 1 255 nových zástupných objemů. V pátém výřezu je 73 stromů a čtyři pěší cesty. Zdrojový okruh 1 066 m spojuje Riviéru a Novou Skotňu, využívá pět existujících řad (včetně Pod Hůrkama) bez umělých otoček. Dvě současná NPC auta, v úsporném režimu jedno, a nejvýš devět/pět chodců; 496 m skutečné hráčovy jízdy s provozem při 30 i 60 Hz bez kontaktu.

Šestý výřez směrem na jihovýchod přidává 0,786 km², celkově 29,29 km². M → B spustí auto na existující zdrojové silnici třetí třídy bez uvedeného názvu. Přibylo 13 zástupných mapových objemů, dohromady 1 268 v rozšířeních. Čtyři kontrolní průjezdy (1 661 m při 30 i 60 Hz) po zdrojové silnici a dvou souběžných hlavních komunikacích bez bočních kontaktů. U souběžných řad je test pouze ve zdrojovém směru, nikoli nová právní klasifikace jednosměrek. Přibylo 258 stromů, osm pěších cest a jeden místní 677m automobilový okruh, jeho druhá překrývající se varianta je zadržena. V živém 496m průjezdu s NPC při 30 i 60 Hz nebyl kontakt. Mosty a další křížení mimo ověřené úseky dosud čekají.

Sedmý, poloviční výřez uzavírá mezeru mezi jižním středem a starším jihovýchodním blokem: spojitý jižní pás má 4 608 × 768 m, celý terén 29,69 km². M → N spustí auto na skutečné rezidenční komunikaci. Západní a východní silnice ověřeny ve čtyřech jízdách (1 080 m při 30 i 60 Hz), severní mapová pěší cesta ověřena tam i zpět. Přibylo 43 zástupných mapových objemů, jeden přesah zadržen; celkem 1 311 nových zástupných objemů. Pěší cesta není vydávána za silnici. V novém výřezu je 146 stromů, pět pěších tras a jeden bezpečně odvozený místní okruh 419 m (jeden konfliktní kandidát zadržen), 396 m živé jízdy s NPC při 30 i 60 Hz bez kontaktu.

Osmý výřez rozšiřuje severní část západního Místku, celkem 30,47 km² pokrytého terénu. M → J je start na Selské. Přibylo 367 jednoduchých prostorových objemů včetně sedmi přesnějších BU půdorysů; dvě překrývající se vnější náhrady byly zadrženy. Celkem 1 678 nových zástupných objemů. Selská a Ondrášova prošly osmi kontrolními jízdami (1 772 m při 30 i 60 Hz bez bočního kontaktu). Nový výřez má 17 stromů a 28 pěších cest. Samostatný ani společný bezpečný automobilový okruh v dostupných zdrojových segmentech nevznikl, takže nově přidaná lokální NPC auta zatím nejsou.

Devátý výřez severně od Selské přidává další zástavbu kolem ulic J. Šlosara, Do polí, Krátké, Na drahách, Křižíkovy a Ostravské. Celkem 31,26 km². M → L spustí auto na J. Šlosara. Přibylo 628 zástupných mapových objemů včetně 7 přesnějších BU půdorysů; celkem 2 306 nových objemů v rozšířeních. Ověřeno 14 jízd (3 112 m při 30 i 60 Hz bez bočního kontaktu). 52 stromů, 16 pěších tras a tři bezpečněji odvozené jízdní okruhy celkem 1 615 m. Příliš ostré kandidáty zadrženy po praktickém testu; 1 603 m průjezdu hráče s NPC při 30 i 60 Hz bez kontaktu.

Desátý výřez k severozápadu uzavírá západní pás po celé původní délce 3 840 m. Celkový terén 32,05 km². M → K je start na Křižíkově. Přibylo 175 dočasných mapových objemů, dohromady 2 481 v rozšířeních. Pod Šimlem a Křižíkova byly projeté ve čtyřech testech (898 m při 30 i 60 Hz bez bočního kontaktu). Pěší průchod po Křižíkově ověřen oběma směry. Přibylo 131 stromů a tři pěší cesty; zdrojový graf zde zatím neposkytuje bezpečný uzavřený automobilový okruh, takže další NPC auta nepřidáváme.

Jedenáctý výřez rozšiřuje východní stranu Dobré (Vrchy); mapa má 32,83 km². M → O spustí auto na skutečné zdrojové komunikaci Dobrá - Vrchy. Přibylo 42 jednoduchých objemů, dohromady 2 523 v rozšířeních. Přes společnou hranici je ověřena obslužná komunikace bez uvedeného typu povrchu, pěšky i autem; tři další zdrojové komunikace ve výřezu včetně Dobré-Vrchů. Osm jízd / 3 484 m v každém režimu 30/60 Hz bez bočního kontaktu. 428 zástupných stromů podle zdrojových poloh. Graf 96 směrových silničních segmentů nemá bezpečný uzavřený okruh; zdroj nemá samostatné vhodné pěší trasy. Nový výřez proto nevkládá umělé NPC.

Dvanáctý výřez severně od východní Dobré propojuje Druhou část Vrchů s předchozím výřezem i hlavním městem. Celkem 33,62 km². M → I spustí auto na Dobrá - Vrchy. Přibylo 59 zástupných mapových objemů, dohromady 2 582 v rozšířeních. Dvě napojení a dvanáct jízd / 3 656 m při 30 i 60 Hz na skutečných komunikačních řadách; pěší průchod po Dobré-Vrchách přes sousední hranu ověřen. Přibylo 180 stromů podle zdrojových poloh a jedna pěší cesta (152 vzorků). Nejvýše tři chodci (dva v úsporném režimu); 146 místních a 248 společných směrových segmentů nedává bezpečný automobilový okruh, takže další NPC auta nepřidáváme. Všechny 12 silničních jízd opakovány po přidání stromů bez bočních kontaktů.


Při načítání rozšíření se zrychlila kontrola překryvů mapové zástavby. Prostorový index nemění výběr ani geometrii: u 2 582 objemů se shodují záznamy, zadržené kandidáty a všechna pole sítí. Ve dvou izolovaných měřeních načtení scény bez vykreslování trvalo 5,66–5,68 s před změnou a 4,81–5,20 s po změně. Nejde o měření FPS.

Mapa M má nově klikatelné značky i názvy všech 12 rozšíření a 16 městských startů, vlak, drift a přepínání stran. Klávesy zůstávají stejné. Během mapy je simulace pozastavená; ovládání myší se obnoví podle stavu před otevřením. Rozložení, přesuny i vstup přes Godot viewport jsou ověřený headless test, skutečný Windows/GPU render ještě ne.

**Místek a nádraží Dobrá.** Souvislá zkouška od Riegrovy v Místku až k nádraží v Dobré a zpět prošla 13,57 km při 30 i 60 fyzikálních krocích/s bez bočních kontaktů; jde o jízdy bez NPC. Vlak prošel 10,56 km tam i zpět. U Dobré je možné vystoupit z auta, projít po zdrojové pěší cestě a novém herním přístupu na nástupiště, nastoupit, vystoupit a vrátit se k autu. Opravena mylně plná výplň mapového přístřešku [OSM 321008766 (building=roof)](https://api.openstreetmap.org/api/0.6/way/321008766.json), zachována jeho střecha a okolní budovy. Herní rampa je funkční interpretace, nikoli zaměřený skutečný detail. Žádné nové plošné výřezy mimo požadované části.

**M → U Místek centrum:** pěší start přímo na náměstí Svobody, auto na U Staré pošty. [OSM 26582889](https://api.openstreetmap.org/api/0.6/way/26582889/full.json) dokládá přesnou hranici náměstí a dlažbu sett (4 537,71 m²). Procedurální kamenná plocha sleduje původní terén, fyzická procházka 333 m přes náměstí a Farní náměstí k autu, nástup a rozjezd ověřeny při 30 i 60 Hz. M → 6 označuje Dobrá nádraží. Hlavní mapa zůstává na 33,62 km²; další plošné rozšíření se pozastavuje. Primární zástavba v Místku stále obsahuje zástupné fasády. Další cíl: kvalita a průjezdnost, zejména NPC křižovatky a neprůchodné západní pěší spoje náměstí. V první dopravní regresi nová rezerva pohybu předvídá příjezd hráče: Slezská i následující klesající křižovatka jsou opravené. Celý směr Místek → Dobrá s živým provozem (6,95 km, 14 NPC, žádný kontakt při 60 Hz) prošel. Při 30 Hz a v opačném směru zůstávají blokace bez nárazu; nejsou deklarovány jako plně průjezdné.

**MHD – pracovní podklady:** přenesený model autobusu z původního projektu má blízký a vzdálený detail (2 592 / 1 116 trojúhelníků). Podle archivovaného GTFS v repozitáři jsou zastávky linek 302, 309 a 310 uvnitř zmrazeného rozsahu; 306, 307 a 320 mají části mimo něj. Pro 309 a 310 jsou odvozené smyčky 8,46 a 8,68 km na zdrojových silnicích, nikoli oficiální GTFS tvary. Kvůli ostrým zatáčkám jsou zatím zadržené, 302 zatím nemá ověřený uzavřený okruh. Tři přímé úseky mezi zastávkami (1,52 km) už prošly prostorovou kontrolou 12m autobusové obálky proti skutečné scéně bez kontaktu. Celé linky nejsou aktivní a archivovaný itinerář není aktuální jízdní řád. **M → Y MHD pilot:** strana mapy 1/2 = 309 Frýdlantská → Ostravská (499 m), TAB na 2/2 = 310 Ostravská → Frýdlantská (500 m). Oba zvlášť zmrazené úseky používají ověřené zdrojové dráhy, funkční posuvné dveře, nástup/výstup E ve stanici, V pohled z interiéru, pauzu M a živé NPC v okolí. Oba směry prošly při 30 i 60 Hz bez překryvu se 14 NPC; nejde o úplné linky ani aktuální jízdní řád.
**Místní úkoly (etapa 17):** dva první bodované úkoly MHD, 80 bodů za každý skutečně absolvovaný úsek a 40 bodů za oba směry. Klávesou F5 ve hře lze skrýt/přepnout panel úkolů. Jízda se započítá teprve při bezpečném výstupu v cíli; opakování, předčasný výstup a reset body nepřidají. Dokončené úkoly se ukládají do místního profilu Godotu (samostatný soubor a záloha). Dva další úkoly vedou vlakem Frýdek-Místek ↔ Dobrá: 150 bodů za směr, 100 za oba, celkem 400. M → 9 otevře vlak; mezerník zůstává rychlým přeskočením, ale bez odměny. Za všechny čtyři úkoly je nejvýše 600 bodů. Nejde zatím o ekonomiku ani kompletní příběhové mise.

**Nastavení a pauza:** F10 otevře panel, Esc/F10 nebo tlačítko Pokračovat jej zavře. Hlasitost, ztlumení, úsporná grafika, stíny, FPS/technické údaje, panel úkolů a volitelný testovací režim bez NPC se ukládají do samostatného místního profilu. Původní klávesy F2–F8 fungují dál. Otevření nastavení pozastaví simulaci města a zvuk; při návratu do mapy zůstává město pozastavené. Testováno skutečným klikáním přes viewport v headless Godotu, ne grafickým renderem.

**Měření výkonu na vlastním PC:** F3 zapne údaje o výkonu, včetně skutečných časů vykreslovacího procesu, minima FPS, 1% low a počtu snímků pod 30 FPS z posledních cca 10 sekund. F9 zaznamená 30 aktivních sekund (další F9 měření ukončí dříve) do CSV ve složce uživatelských dat Godotu. Pauza, mapa a arkáda se nezapočítávají; headless měření je vypnuté. V editoru otevři složku přes Project → Open User Data Folder, ve Windows obvykle %APPDATA%/Godot/app_userdata/MAČKEJ F-M 2.0. Funkce měří časy snímků, ne izolovaný GPU čas. Zatím není doložen výsledek min. 30 FPS na cílovém PC.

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

Začínáš na Zámeckém náměstí vedle kombíku. W, A, S, D ovládají postavu i auto. Myší se rozhlížíš. Shift zapne běh. Klávesou E nastoupíš nebo po zastavení vystoupíš. Mezerník v autě brzdí (ve vývojové větvi pěšky skáče). R tě vrátí i s autem na náměstí. Esc uvolní myš a kliknutí ji zachytí. F2 přepíná stíny a F11 celou obrazovku. Alt+F4 zavře hru.

## Rozsah

Vnitřní výřez 2 048 × 2 016 metrů je určený k ověření měřítka, viditelnosti, ovládání a kolizí. Obsahuje 152 modelů z verze Náměstí 6, včetně všech 31 budov Zámeckého náměstí. Dalších 2 642 půdorysů (2 639 identifikátorů budov) má generované fasády. Přibyly silnice, mosty, voda a koleje. U břehů a nájezdů na mosty může být vidět přechod povrchů. Okraje výřezu jsou nedokončené a po opuštění oblasti se vrátíš na start. Výšková mapa má krok jeden metr, mimo centrum je dopočítaná z dvoumetrových vzorků. Výšky domů vycházejí z měření ve WebGL. Godot používá zjednodušené kolizní plochy. Při přechodu mezi enginy se mohou lišit jednotlivé prahy, materiály a světlo.

Postava používá předpočítané pózy. Auto má jednoduché arkádové řízení. Toto je historický stav původního prototypu; vývojová větev obsahuje živý provoz a dílčí transportní úkoly s vlastním uložením. Plná ekonomika a příběhové mise zatím chybí. Přehled zdrojů a licencí je v credits.txt.

## Ověření a export

Po přípravě terénu a dat dopravy spusť tools/bridges.py a tools/road_test.py. V Godotu 4.7.2 spusť v adresáři projektu následující příkazy.

```
python tools/windows_paths.py
godot --headless --script tools/test_bridges.gd
godot --headless --fixed-fps 60 --script tools/test_controls.gd
godot --headless --fixed-fps 30 --physics-ticks-per-second 30 --script tools/test_drives.gd
```

Dlouhá zkouška používá běžné řízení, fyziku a načítání okolí bez dalších aut a chodců. Pět jízd vedlo ze Zámeckého náměstí do Dobré, z Lubojackého na Bezručovu, z Riegrovy na Nádražní, z Bezručovy na Slezskou a z Nádražní na náměstí. Průběh po trasách vzorkovaných po metru dal 16 759 m včetně společných úseků. Test toleruje odchylku do šesti metrů a končí do čtyř vzorků od cíle. Přepínač `-- --approaches` kontroluje dva kratší nájezdy. ZIP zkontroluje `python tools/windows_paths.py cesta-k-archivu.zip`.

Model kupé vytvoří tools/coupe.py z fm-data/camaro.js. Kontrolu bodování a lokálního rekordu spouští `godot --headless --script tools/test_drift.gd`. Celé kolo projede `godot --headless --fixed-fps 60 -- --check --lap`. Snímky ze startu pořizuje `godot -- --shots --racephotos`. Všechny testy s jízdou ponechají osobní rekord hráče beze změny.

Pro verzi 10 spusť tools/lights.py po přípravě mapy. Rozpočty světel kontroluje `godot --headless --script tools/test_lights.gd`, porovnání tří časů pořizuje `godot -- --shots --skyshots`.

Pro verzi 09 spusť postupně nástroje fleet.py, traffic.py a walkers.py z adresáře tools se stejnými zdroji jako pro mapu. Test provozu spustí `godot --headless --script tools/test_life.gd`. Záběry z ulice pořídí `godot -- --shots --streetshots`.

Z adresáře godot spusť s odpovídajícími exportními šablonami

```sh
godot --headless --editor --quit
godot --headless --script tools/test_assets.gd
godot --headless --script tools/test_terrain.gd
godot --headless --script tools/test_region.gd
godot --headless --script tools/test_neighborhood.gd
godot --headless --script tools/test_corridor.gd
godot --headless -- --check
mkdir -p build
godot --headless --export-release "Windows Desktop" build/MackejFM.exe
```

Herní soubory v world jsou hotové a k otevření projektu není potřeba Python. Nástroje pro převod pracují z kořene repozitáře. Použij Python s NumPy, Playwright a Chromium dle dev/check-city.py. Skript pack.py používá měření z Náměstí 6 uložená v tools/grades.json. Při změně geometrie proveď znovu kontrolu výšek. Scéna má počátek v bodě (1110, 41, 1070) původního světa.

```sh
python godot/tools/pack.py
python godot/tools/build_lod.py
python godot/tools/capture.py gd04 --qa-small-viewport
python godot/tools/land.py
```

## Prototyp 02

Stromy mají sdílený kmen a korunu. Jemné listy mizí po blocích za hranicí 66 metrů s rezervou 7 metrů. Kmeny mají kolizi. Tráva a dlažba používají oddělené stínování. Pro obnovu stromů z kořene projektu spusť `python godot/tools/trees.py`.

Kombík stojí na dlažbě. Kola sledují výšku terénu, přední pár zatáčí a otáčení vychází z ujeté vzdálenosti. Náklon karoserie při jízdě je vizuální. Kolizní těleso zůstává vzpřímené. Test `--check` ověřuje i pohyb kol a zatáčení.

Chůze a běh plynule interpolují 13 předpočítaných póz. Při zastavení se postava vrací do základního postoje.

## Prototyp 03 pro Windows 64 bitů

Historický prototyp 03 tehdy obsahoval MackejFM.exe; ten není součástí aktuálního ZIPu Godot projektu. Pro současné spuštění použij návod nahoře (import ZIPu v Godotu, F5). F3 ukazuje FPS, počet načtených domů a frontu. F4 přepíná režim Výkon. V něm se vypne MSAA, zkrátí dosah stínů na 48 metrů a detailních listů na 34 metrů. F2 samostatně vypíná stíny.

Při startu zůstává připravené celé náměstí se zámkem a nejbližší okolí. Další budovy do 188 metrů se načítají postupně podle vzdálenosti. Za 218 metry se uvolní jejich geometrie a kolize, sdílené textury zůstávají v paměti. Při prvním načtení se vzdálené domy mohou krátce doplňovat. U netexturovaných fasád se sklo odhaduje z barvy a sklonu povrchu. Odlesky vycházejí z oblohy a směru pohledu.

## Prototyp 04 pro Windows 64 bitů

M otevře mapu s polohou hráče a body budov. Nový výřez zahrnuje části Husovy, Mánesovy, Bruzovské i třídy T. G. Masaryka. Mezi dodanými modely zůstávají volná místa. Mapa zobrazuje povrch terénu a středy domů.

Celý den trvá 24 minut. Klávesou T posuneš čas o tři hodiny, takže ze startu v 15 hodin se dvěma stisky dostaneš do noci. Za soumraku se zapnou lampy na náměstí a při jízdě také světlomety. Rozsvícená okna se vybírají podle materiálu a polohy.

Řízení počítá s rozvorem 2,686 metru, rychlostí zatáčení kol, omezenou přilnavostí, odporem a sklonem. S při jízdě vpřed nejdřív brzdí a po zastavení zařadí zpátečku. Mezerník brzdí bez změny směru.

## Prototyp 05 pro Windows 64 bitů

Budovy se vyhledávají v sektorech po 96 metrech. Vzdálené varianty vynechávají drobné části podle původních dat hry. Blízké plochy terénu mají vlastní textury a načítají se na pozadí. Podrobnost se zvýší do 96 m od okraje dílu (62 m v režimu Výkon) a klesá s rezervou dalších 24 m. Mapa a vzdálené díly sdílejí menší přehledovou texturu. Fyzika používá stejnou výškovou mapu v obou režimech. Při obnově dat terénu vyžaduje land.py také SciPy a Pillow.


## Obnova dat 06 až 08

Z kořene repozitáře po přípravě původního centra použij také Shapely 2.1, SciPy a Pillow. Všechny výsledky potřebné pro hraní jsou součástí projektu.

```sh
python godot/tools/region.py gd06 --qa-mini-viewport
python godot/tools/transport.py gd06 --qa-mini-viewport
python godot/tools/district.py
python godot/tools/blocks.py
python godot/tools/transport_geometry.py
python godot/tools/bridges.py
python godot/tools/corridor.py
python godot/tools/east.py
python godot/tools/clearance.py
python godot/tools/streets.py
python godot/tools/neighborhood.py
python godot/tools/locations.py
python godot/tools/train.py
python godot/tools/unit.py
```

### Měření kolizí

Ve verzi 07 pracuje fyzika s okolními díly 32 × 24 metrů. Srovnávací běh použil stejné soubory světa a stejných sedm startů autem. Každý start měří 40 kroků funkce motion při pevném kroku 1/60 s. Godot 4.7.2 běžel bez vykreslování v pořadí malé díly, velké díly, velké díly, malé díly. Průměr dvou běhů vyšel na 1,16 ms pro díly 32 × 24 m a 3,78 ms pro 128 × 96 m. Čas neobsahuje vykreslování, přípravu oblastí ani kompletní fyzikální krok enginu. Celkové FPS na Windows nejsou změřené.


### Kontrola modelů 08

Převod ověřuje SHA-256 každé z 251 buněk a ukládá sdílené textury do maps.fm. Zdrojové soubory zůstávají beze změny. Pro hru se barevné textury zmenšují nejvýše na 384 pixelů po delší straně. Kontrola zahrnuje načtení všech 734 modelů, jejich 1 331 980 trojúhelníků a přepínání detailu. Patnáct kamer v screenshots/08/pred a po má stejné souřadnice a denní čas. Pohledy -1 a 666 byly ve verzi 07 mimo hratelný prostor.

### Průhlednost modelů (pracovní větev 13)

Po převedení zdrojů pomocí `pack.py` a `neighborhood.py` spusť
`python godot/tools/material_alpha.py` z kořene repozitáře. Zachová
výslovný režim BLEND/MASK a opacitu z `extraMaterials` ve
`world/material_alpha.fm`. Nemění geometrii ani obrazové textury.
`godot --headless --script tools/test_alpha_materials.gd` testuje
vlastnosti skutečných materiálů na vytvořených sítích; test
`tools/test_model_materials.gd` samostatně ověří UV, obrázky, indexy a LOD.
PBR mapy, které původní převod neobsahuje, nejsou automaticky doplněny.
Před zveřejněním nové hratelné verze zbývá vizuální kontrola v rendereru.
