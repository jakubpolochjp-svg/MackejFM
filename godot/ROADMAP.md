# MAČKEJ F-M 2.0 — vývojový cíl
30. 12. 2026: navazujeme na prototyp 12. Neopakujeme hotové části 06–11.
Cílem je souvislý hratelný Frýdek-Místek a Dobrá, skutečné výšky a návaznosti,
živá doprava, věrohodnější exteriéry a stabilní výkon.
 
**2. 1. 2027 – obnovený autonomní vývoj:** nejdřív zpracovat chybějící použitelné DOT modely ze skutečného katalogu (390/700 shoda ID ve verzi 115, 310 chybějících; 34 kolizí mapového vlastnictví zvlášť). Potom etapy 12 výkon (srovnání s verzí 98, 30 % a stabilních 60 FPS pouze na skutečně změřeném hardwaru), 13 vzhled, 14 komunikace/prostředí, 15 grafické profily a moderní grafika, 16 fyzika a vozidla, 17 postavy, 18 živé město, 19 hratelnost, 20 celá mapa FM/Dobrá. Etapa 116b: tři nové exteriéry, původní fyzika, identifikována a opravena příčina vlastních pruhovaných stínů na těchto třech, skutečný grafický a čistý ZIP test prošel. Etapa 117: Malé náměstí 93–95, tři nové exteriéry a skutečné nízké kolize místo původních 10,4 m; oba pěší průchody ověřeny. Skutečná grafická kontrola pěti shodných pohledů a čistý Godot ZIP prošly; předchozí modely i hlavní CHECK bez regrese. 396 evidovaných zdrojových ID z 701 ve hře; nehovoří o úplné 1:1 shodě ani všech modelech. Etapa 118: Na Vyhlídce 3601/3602, dva další zdrojové modely a skutečné stupňovité kolize, vzdálené LOD s 9 924 trojúhelníky oproti 19 320, 64 fyzických střešních paprsků, obě cesty mezi domy prošly. Šest skutečných pohledů a čistý Godot ZIP prošly; 398 z 701 evidovaných zdrojových ID v katalogu, zbylá modelová data postupně ověřovat. Etapa 119: Wolkerova 1534 s původními materiály, přesně přiřazeným vlastnictvím a výškami, 27 paprsků, oba průchody a okolní kolize ověřeny, Čtyři použitelné skutečné pohledy z pěti a čistý Godot ZIP prošly; 399 shodných zdrojových ID z 701. Etapa 120: Na Vyhlídce 3461–3463, 98 fyzických paprsků a čtyři volné průchody mezi domy, oprava úplné náhrady sole-owner bloků. Sedm skutečných pohledů a čistý Godot ZIP prošly; 402 zdrojových ID z 701 v katalogu. Etapa 121: Cihelní 577, Horymírova 370 a Černá cesta 3191/2874, celkem čtyři další adaptace s ověřenou fyzikou a původními sousedními kolizemi, bez nových překryvů jízdních drah. Dvanáct skutečných pohledů a čistý Godot ZIP prošly; 406 zdrojových ID z 701 v katalogu. Etapa 122: Jiráskova 487/457 a Jana Švermy 485/486/458/459, šest společně ověřených vlastníků s přesnými společnými hranami a stejným geodetickým offsetem. Třináct použitelných skutečných pohledů ze čtrnácti a čistý Godot ZIP prošly; 412 zdrojových ID z 701 v katalogu. Etapa 123: Střelniční 2554/2128/2818 a Malá 2764/2726/2736/2697, sedm samostatných adaptací bez nových záborů silnic a se zachovanými okolními kolizemi, 55 fyzických paprsků a 14 volných průchodů. Dvacet jedna skutečných pohledů a čistý Godot ZIP prošly; 419 zdrojových ID z 701 v katalogu. Etapa 124: Příkrá 3493 a Joži Uprky 2904, ověřených 44 fyzických paprsků a čtyři skutečné průchody při zachování okolních kolizí. Šest skutečných pohledů a čistý Godot ZIP prošly; 421 zdrojových ID z 701 v katalogu. Etapa 125: Nové Dvory-Hlíny 2256/510/3440/3656/1890, pět adaptací s ověřenými 138 fyzickými paprsky a deseti průchody podél budov. Na Výsluní 2793 ponecháno mimo hru kvůli nevyhovujícím střešním paprskům. Patnáct skutečných pohledů a čistý Godot ZIP prošly; 426 zdrojových ID z 701 v katalogu. Etapa 126: Třešňová 2784, Okružní 2876/2734/2858, Třanovského 444 a Jiráskova 2271; šest samostatných adaptací s dvanácti fyzickými průchody a zachovanou okolní kolizí. Osmnáct skutečných pohledů a čistý Godot ZIP prošly; 432 zdrojových ID z 701 v katalogu. Etapa 127: V Zahradách 2836/2952/2916/3021, Podlesní 2840, Jiřího Mahena 3195 a Na Výsluní 2793 (opravená klasifikace svislé lemovací plochy, čtyři skutečné paprsky na stěnu); sedm samostatných adaptací, 66 střešních paprsků a čtrnáct průchodů. Dvacet jedna skutečných pohledů a čistý Godot ZIP prošly; 439 zdrojových ID z 701 v katalogu. Etapa 128: Podlesní 2013/2953/2846/3800/3578/3360, šest samostatných adaptací, 61 skutečných střešních paprsků, dvanáct volných průchodů, zachování okolních kolizí. Osmnáct skutečných pohledů a čistý Godot ZIP prošly; 445 zdrojových ID z 701 v katalogu. Etapa 129: Jiřího Mahena 2156/2758/1763 a Nové Dvory-Hlíny 3527/2338, pět adaptací s 85 fyzickými střešními paprsky a deseti volnými průchody. Patnáct skutečných pohledů a čistý Godot ZIP prošly; 450 zdrojových ID z 701 v katalogu. Etapa 130: Bedřicha Václavka 1877 a Třešňová 3163/2845/3025/2842/2806, šest adaptací se 109 skutečnými střešními paprsky a dvanácti volnými průchody. Osmnáct skutečných pohledů a čistý Godot ZIP prošly; 456 zdrojových ID z 701 v katalogu. 


**Hratelná větev: kontrolovaná etapa88, ověřená orientace čtrnácti skutečných střech.** Předchozí etapa87: c39e9c6e2a8c8d8faa3f23526fbe540a3aa09269. Předchozí etapa86: b7002aa4b543d19e00c25b5f5b14b4eb0bbba1e3. Předchozí etapa85: 378212022130de84992c7608171dc7bf380d5585. Předchozí etapa84: c6a2e7ca53fc797a126daf640ad80741c1b09628. Předchozí etapa83: df46b41588a4f6d0be779920f579501d0d29e729. Předchozí etapa82: 0101bc9634c196755beb9631614db393635e95a7. Předchozí etapa81: b9c2f1d8d135f0ba17449bc5229237047e64f5f6. Přesný čistý ZIP a kompletní grafické/fyzické/zvukové kontroly; předchozí etapa80: b85bf93afdee014175328bcca44095d51ccf4806.

## Pracovní etapa 90c – dopracovaný přesný výřez NE příjezdu
Skutečné A/B etapy90b ukázalo, že původní označená plocha dlažby byla podstatně odstraněna, avšak malá trojúhelníková část před zebrou zůstala. Podle skutečného stejného záběru a registrovaného ortofota 0,125 m odstraněno dalších 3,825 m² výhradně v doložené vozovce; stávající asfalt pokrývá každý odstraněný fragment. Všechny kolize, jízdní trasy, původní značení a ostatní runtime bajty etapy90b kromě vizuálního povrchu shodné. Finální skutečné A/B následuje. Základní kontrolovaná větev je nadále 88.

## Pracovní etapa 90b – úzké spáry horních ramp a další místo od uživatele
Nejde dosud o kontrolované vydání. Hratelná etapa 88 zachována. První oprava chodníku přes koleje a přechodů z etapy 90a zachována.
- Nadále pouze lokální opravy: skutečný měřený úzký pás mezi původní podpíranou krajnicí a původním podporovaným asfaltem, žádná nová vozovka. 1 857 fyzických příčných řezů × 41 paprsků (76 137) na kroku 0,25 m podélně / 0,05 m příčně; 1 713 skutečných otevřených řezů, 1 711 sousedních spojek včetně dvou měřených uzavřených konců. Po přesném ořezu stávajících originálních podkladů přidáno 93,361 m² úzké plochy bez změny zdrojových silnic, zábradlí nebo tras, 6 663 vizuálních a 6 702 kolizních trojúhelníků. Sedm zjištěných numerických spár pod 0,05 mm dovařeno jen kolizně v celkové ploše 0,0063 m². Všech 7 515 cílených fyzických paprsků nyní bez propadu, max odchylka dolů 36,7 mm. 34 stanic × oba směry × 30+60 Hz = 136 skutečných hráčských průchodů PASS; úplná regrese a grafické A/B ještě probíhají.
- 11:04 CET uživatel označil příjezd k NE vnějšímu přechodu (dlažba místo asfaltu). Přesná krajní čára 45 C401.02 a začátek zebry 163, odstraněno pouze 8,843 m² starého vizuálního překrytí na skutečné vozovce; pod všemi úseky existuje původní asfalt. Původní chodník za krajní čárou, kolize a značení zachovány. Fyzický audit 4 455 skutečných paprsků uvnitř čtyř zeber, max rozdíl sousedních výšek 7,7 mm, žádný propad; nevnášíme změnu do fungující podlahy přechodu.
- Následuje grafické A/B přesného kandidáta a úplné fyzické regresní testy. Do té doby žádná změna godot-hrat, Windows/GPU/FPS neověřeny.

## Pracovní etapa 90 – cílené detaily Rubikovy po uživatelském testu
Uživatel 31.12.2026 10:38 CET potvrdil výrazný posun a označil pět zbylých míst. Kontrolovaná etapa 88 zůstává bezpečná hratelná verze. Bez plošné přestavby.
- Jihozápadní pěší chodník železničního mostu: nativní ortofoto a DMP doložily pokračování chodníku, 2 835 skutečných původních fyzických paprsků potvrdilo pokles až o 3,46 m v úzkém šikmém zakončení. Přidána jen původně nepokrytá část 22,539 m², 819 vizuálně-fyzických trojúhelníků, s vnějším lokálním zábradlím a návazností na stávající terén. Původní geometrie a všechny jízdní trasy zachovány. 30/60 fyzických Hz: 140 paprsků, 6 skutečných pěších průchodů oběma směry a 3 skutečné zkoušky zábradlí při každé frekvenci PASS; maximální krok 0,104 m, žádný propad. Viz tools/rubik90_south_walk_qa.json.
- Přechody NW_outer, NE_outer, SW_inner a SW_outer: 20,438 m² překrytí starého vizuálního obrubníku/dlažby uvnitř přesných CAD zeber oříznuto výhradně v místě, kde existuje původní asfalt pod nimi. Původní povrchy, kolize, CAD značení, trasy a ostatní indexy beze změny. Viz tools/rubik90_crossing_surface_qa.json. Skutečné grafické A/B, další detailní rampové závady a úplná regrese dosud probíhají. Nejde o vydanou etapu, Windows GPU/FPS neověřeny.

## Kontrolovaná etapa 88 – tři strmější střechy v téže jižní řadě
Záměrně ponechané č.p. 1255, 1256 a 1263 ověřeny odděleně: oficiální WFS právní půdorysy IoU 0,998967 / 0,999286 / 0,999605 vůči původním herním vlastníkům; ortofoto ČÚZK OSTR69 2024 a nativní 0,5m DMP. Původní hlavní texturovaná střecha medián odchylky 0,110/0,156/0,178 m, P90 0,386/0,583/0,353 m při přibližném datu; 1263 pouze 930/1252 hlavních vzorků, doplňkové objekty 1041/1252, tedy žádné tvrzení o kompletním modelu. Existující drážkovaná krytina 1255/1256 a tašky 1263 uchovány. 10 410 přesných průsečíků na kroku 0,25 m bez dvojité vrstvy, žádná sdílená konfliktní geometrie. Tři zdrojové plochy: 3 360 obrácených vykreslovacích trojúhelníků / 10 057 normál, 650,507 m²; u 1263 svislé/smíšené plochy vynechány. Celkem 14 již existujících střech v jižní řadě, 16 385 trojúhelníků/48 905 normál. Zdrojové pozice, UV, textury, materiály, kolize a ostatní vlastníci nezměněny. Zámek oddělen kvůli složité smíšené geometrii. Viz tools/zamecke_steep_roofs_evidence.json. Skutečné grafické A/B (10 záběrů X11 Mesa llvmpipe) doložilo výrazné odstranění trojúhelníkových artefaktů na hlavních plochách 1255/1256; u 1263 zůstávají nepravidelnosti na dalších smíšených plochách. Kontrolní dlažba 256 000 pixelů bitově shodná v A/B. Původních 21 388 kolizních trojúhelníků přesně zachováno při 30/60 fyzických Hz. 66/66 čistých skupin, 56/56 živých tras Rubikovy (20248.21 m), 2× 16 759 m široké jízdní kontroly, bez kontaktů, porušení signálu či pěších překryvů. Čistý kandidát 4745 souborů, CRC, strom, názvy Windows, žádné EXE/cache, import a hlavní CHECK PASS. Viz tools/zamecke88_visual_qa.json. Neověřen běh na fyzickém Windows GPU/FPS; zámek, ostatní fasády a 1263 zbývající smíšené plochy stále otevřené.

## Kontrolovaná etapa 87 – oprava střešních orientací v řadě zámeckých domů
Samostatná skutečná diagnostika č.p. 1257 potvrdila, že skvrnitá střecha není špatná krytina: v původním ověřeném mesh jsou 1 106 téměř vodorovných trojúhelníků se zdrojovou normálou obrácenou dolů, každý s jednoznačnou vnější plochou. Vyšší přesnost hloubky stínů, změna biasu ani reverse-cull globálně problém nevyřešily. Obrácení pořadí indexů i normál současně v lokálním A/B odstranilo trojúhelníkové stínové artefakty na č.p. 1257, skutečné stíny sousedů a mobiliáře zůstaly. Původní zdrojové soubory neměněny. Audit všech 31 původních detailních modelů náměstí: 15 s vysokými texturovanými kandidátními plochami, u 11 z nich doložena jediná vnější střešní vrstva (42 965 kontrolních průsečíků na kroku 0,25 m bez dvojitého průsečíku, žádné konfliktní sdílené vrcholy). Č.p. 1248, 1249, 1250, 1251, 1253, 1254, 1257, 1258, 1259, 1260, 1262: 13 025 obrácených vykreslovacích trojúhelníků / 38 848 přesně vybraných normál na existujících střešních plochách 2 684,795 m². Žádné změny poloh, textur, UV, barev, kolizí, fasád, právních půdorysů ani globálních stínů. Ostatní nejednoznačné plochy ponechány. Nejde o nový či hotový dům. Viz tools/zamecke_roof_orientation_evidence.json. Skutečné grafické A/B (10 záběrů X11 Mesa llvmpipe, všech 11 skutečně načtených objektů v každém z pěti pohledů) potvrzuje odstranění trojúhelníkových artefaktů na hlavních plochách a skutečné stíny zachovány. Kontrolní dlažba 256 000 pixelů v reálném pohledu hráče: falešné světlé fleky (jas >115/255) 16 556→0, směrodatná odchylka jasu 17,090→8,013. Původních 16 429 fyzických kolizních trojúhelníků všech jedenácti modelů přesně zachováno při 30/60 fyzických Hz; všechny původní obrazové materiály shodné. 66/66 čistých skupin, 56/56 živých tras Rubikovy (20247,30 m) a 2× 16 759 m široké jízdní kontroly; bez kontaktů, porušení signálu či pěších překryvů. Čistý kandidát 4741 souborů, CRC, strom, názvy Windows, žádné EXE/cache, import a hlavní CHECK PASS. Zbývají tři strmější či smíšené střešní plochy 1255/1256/1263 a samostatný složitý zámek; nikoli celá fasáda/zóna hotová. Viz tools/zamecke87_visual_qa.json. Neověřen běh na fyzickém GPU Windows a FPS.

## Kontrolovaná etapa 86 – doložený druhý vstup Zámecké náměstí 1257
Ve skutečném stávajícím modelu je druhý otvor černá plocha, přestože ověřený veřejný vnější snímek 10.06.2024 (datum EXIF, přesná adresa) a projektový pohled 1:75 z 09/2017 prokazují druhé zapuštěné dřevěné dveře. První původní dřevěný vstup ve stejné hmotě je zachován a používá se jen jeho doložený vizuální prvek: 172 zdrojových trojúhelníků / 308 vrcholů, 4 přesné skleněné tagy. Všechny nové vrcholy jsou uvnitř stávajícího druhého otvoru, 15 mm před původní tmavou plochou; celý původní model 11 498 trojúhelníků a kolize zůstávají beze změny. Žádné interiéry ani fotografie v runtime. Skutečné diagnostické záběry ukázaly, že svislé pruhy přetrvaly bez slunečních stínů i v nezastiňovaném původním vertex color; s jednotným materiálem zmizely. Pouze 1 039 nesdílených vrcholů 863 ověřených trojúhelníků hlavní frontální roviny (61,166 m²; 10 sdílených vrcholů vynecháno) dostává jednotný skutečný medián původních barev RGB 233/232/226. Původní zdroj, střecha, rámy, sklo, kolize a sousední domy neměněny. Drobné nepravidelnosti střešních stínů jsou odlišná závada; vypnutí stínů je odstranilo, ale není řešením, globální stíny zůstávají. Viz tools/zamecke_1257_exterior_evidence.json. Skutečné grafické A/B (6 záběrů X11 Mesa llvmpipe) potvrzuje odstranění svislých pruhů ověřené hlavní čelní roviny a druhé dřevěné dveře. Odchylka sloupcového jasu v pásu nad okny 3,139→0,0 a ve středním pásu 4,396→0,061; mimo kontrolovaný objekt 612 489 pixelů, nula rozdílů RGB přes 12/255, průměr 0,124/255. 981 skutečně změněných vertex barev, všechny chráněné zdrojové barvy i střecha shodné. 62/62 čistých skupin, 56/56 živých tras Rubikovy (20 247,47 m) a 2× 16 759 m široké jízdní kontroly při 30/60 fyzických Hz; bez kontaktů, porušení signálu či pěších překryvů. Čistý kandidát 4726 souborů, CRC, strom, názvy Windows, žádné EXE/cache, import a hlavní CHECK PASS. Audit střechy (veřejný DSP+DPS 2021 a ortofoto/DMP 2024) potvrzuje již přítomnou červenohnědou drážkovanou krytinu, 828 nativních hlavních střešních vzorků, medián odchylky 0,081 m, P90 0,300 m při přibližném výškovém datu. Střešní stíny zůstávají samostatná závada; test vyšší přesnosti a biasu ji neodstranil, globální nastavení neměněno. Viz tools/zamecke86_visual_qa.json. Neověřen běh na fyzickém GPU Windows a FPS; nepovažovat za hotovou celou fasádu.

## Kontrolovaná etapa 85 – návrat k Zámeckému náměstí a severnímu podzámčí: Na Štěpnici 1265
Po ověřené dopravní a fyzické opravě Rubikovy (etapa84; 56/56 živých tras, 43 čistých skupin, denní i noční skutečná grafika) pokračujeme v dříve přerušeném územním bloku Zámecké náměstí, zámek a okolí 250 m. Bez skoku na jiné sídliště. Na Štěpnici 1265, BU.29274926 / RÚIAN 20194561, oficiální WFS BU.2443503: právní plocha 294,255 m², herní půdorys IoU 0,999275, největší reziduum párových vrcholů 10,51 mm, nula průniku s jinými mapovými vlastníky. Znovu nezávisle zpracováno nejnovější veřejné DMP OK 2024 (0,5 m), DMR 2 m a ortofoto OSTR79 2024 (metadata 29.04.2024, nativní 0,125 m); přesné veřejné odkazy a hash v tools/zamecke_stepnice_1265_evidence.json. Sedm střešních rovin, tři oddělené výškové objemy v jednom uzavřeném půdorysu: severní sedlo 206/302 do 20 cm / 258/302 do 35 cm, jižní valba 508/658 do 20 cm a 592/658 do 35 cm (sedlová alternativa 389/658 do 20 cm; P90 1,065 m oproti 0,348 m), nízký střední krček dominantně Bpv 313,220, 73/99 vzorků do 20 cm; ostatní odbočující nativní návraty nejsou zamlčeny. 681 skutečných herních vzorků terénu, minimální zakrytí základny 0,45 m, nejmenší střešní odstup od terénu 3,231 m. Uzavřená obálka 112 trojúhelníků, 168 hran použitých každá přesně dvakrát. Čtyři vlastní měřené obálky dosud čekají na fasády. Nahrazuje jen 43 původních zbývajících trojúhelníků výhradně v ověřeném dvou-vlastnickém bloku block_9_10; jeho bajty zachovány, původní měřený objekt 2138 vedle zachován včetně přesného modelu a kolize. 30/60 Hz vždy 7 skutečných střešních raycastů, max chyba 0,000049 m, skutečný původní 2138 paprsek, stěnový paprsek a fyzicky zastavený pěší průchod. Žádné domýšlené okno, dveře, průchod ani interiér; nejde o hotový dům. 135 detailních skutečných vlastníků ze 163, zbývá 28 fasád (4 přesné měřené pracovní hmoty, 24 ostatních zástupných). Skutečné grafické A/B (6 záběrů X11 Mesa llvmpipe) potvrzuje odstranění chybné vysoké ploché zástupné hmoty; fasáda zůstává neutrální a nedokončená. 60/60 čistých testových skupin a 56/56 živých tras Rubikovy (20 247,60 m; nula kontaktů, porušení signálu a pěších překryvů), 2× 16 759 m obecné jízdy při 30/60 Hz bez selhání. Čistý kandidát 4714 souborů: CRC, přesný strom, názvy Windows, žádné EXE/cache, import a hlavní CHECK PASS; runtime bitově shodný s lokálně testovaným. Viz tools/zamecke85_visual_qa.json. Neověřen běh na fyzickém Windows GPU ani FPS; neuplatňovat jako hotovou fasádu.

## Kontrolovaná etapa 84 – pět skutečně viditelných čar na severním pokračování
V aktuálním skutečném záběru etapa83 končí značení u hranice výkresu C401.02, ačkoli v ověřeném veřejném ortofotu OSTR69 (2024, nativní 0,125 m) je dále na sever vidět pět nezastíněných segmentů. Pouze tyto segmenty byly individuálně trasovány a laterálně upřesněny podle světelné špičky vůči oběma stranám (15 vzorků na segment, střední kontrast 19,36–34,16 RGB/255, nejméně 93,3 % vzorků nad 10/255). Přibližná šířka 0,23 m podle stávajících 0,25m CAD čar, nikoli odhad skutečného nátěru z rozmazané šířky obrazu; celkem 15,224 m / 3,502 m², nejmenší vzdálenost od stávajícího CAD polygonu 1,184 m. Žádné malování neviditelných úseků pod automobily nebo v hlubokém stínu. 100 skutečných paprsků existující podlahy, 100 vrcholů/90 trojúhelníků pouze vizuálního separátního meshe, 190 skutečných kontrol všech vrcholů a středů trojúhelníků, odchylka výšky nad podlahou 27,496–28,449 mm, nulové chybné kontroly, nulová odchylka skutečného X/Z. Původní CAD mesh, materiálová maska, kolize, terén, všechny trasy zachovány. Skutečné grafické A/B na stejných kamerách: všech pět viditelných čar, jednotlivě 115–128 zesvětlených pixelů nad 10/255 a 103–128 nad 20/255 v úzkém pásu zdrojové čáry; z 908 041 pixelů ve vzdálenosti alespoň 2 m od čar žádný rozdíl RGB přes 12/255, průměrná odchylka 0,186/255. Čistý kandidát 4703 souborů, CRC/strom/Windows názvy bez cache a EXE, skutečný hlavní CHECK true a přesný 190-raycast test z čistého ZIPu PASS. Další skutečný grafický běh přesného kandidáta: šest kontrolních snímků za dne i v noci; potvrzeny průběžné zdi a svodidla v tunelu, osvětlení a plynulý západní příjezd, okolní budovy stále jen zástupné. Všech 43/43 čistých fyzických/zvukových/runtimových skupin prošlo. Úplná skutečná živá regrese 56/56 při 30/60 Hz (20 248,52 m), žádné kontakty, porušení signálu ani pěší překryvy. Windows/GPU/FPS a přesný aktuální vzhled okolních budov nejsou ověřeny. Zdrojová data a fotografie nepublikována, nejde o zaměření současného provedení.

## Kontrolovaná etapa 83 – pokračování severní vozovky z ortofota
Ve skutečném opačném záběru etapa81 je za koncem společného C401.02 rozsahu vidět prudké zúžení generického asfaltového atlasu. Nový veřejný výřez ČÚZK ORTOFOTO (EPSG5514, načten 31.12.2026, oficiálně SM5 OSTR69, rok aktualizace 2024, pole datum aktualizace 29.04.2024, nativní pixel 0,125 m) ukazuje viditelný vnitřek vozovky; C201.02 nepokračuje dále na sever než C401.02. Konzervativních 186,88 m² materiálového překrytí v doloženém vnitřku z216–235, pixel 0,125 m; zastíněný obrubník a odbočka nedotčeny. Předchozí pokrytí nikdy nezmenšeno, 49 920 pixelů jižně od z235 přesně identických. Žádné fotografie v projektu, žádná změna geometrie, kolize, CAD čar, tras nebo dekorací. 95 skutečných raycastů bez chyb, max odchylka podlahy 0,01734 m a největší podélný krok 0,06830 m; skutečný shader načetl novou masku. Skutečný stejnokamerový A/B: ze 19 537 pixelů jádra dominující zeleň 4 610→0, při mírnějším prahu 4 973→0. Z 216 795 pixelů mimo vymezený pás a 2m odstup žádný rozdíl RGB přes 12/255, průměr 0,184/255; původní okolí a linie zachovány. 24 skutečných příčných hráčských zkoušek při 30 a 60 Hz (12 pěších a 12 autem), všech 24 prošlo, nulové boční kontakty, max pokles 3,88 mm pěšky / 3,31 mm autem. V aktuálním 110×145m bezprostředním uličním kontextu ověřeno 18 vlastníků půdorysů, žádný podrobný aktivní asset; z veřejného indexu 390 zdrojů 4 shodné, všechny mají zdrojové blokace (493, 1120, 1121, 1365), zatím neimportovány. Žádné tvrzení o přesném současném vzhledu fasád. Čistý kandidát 4687 souborů, editor + hlavní CHECK true, 42/42 fyzických/zvukových/runtimových skupin PASS; úplná skutečná živá regrese 56/56 (20 248,45 m) při 30/60 Hz bez kontaktů, porušení signálu nebo pěších překryvů. Windows/GPU/FPS nadále neověřeny.

## Kontrolovaná etapa 82 – stínování a skutečná vnitřní vložka vozidla
Skutečná grafická diagnostika původních osmi herních LOD modelů a protilehlého windingu: nadbytečné obrácení normály při cull_disabled potvrzeno (RGB vzdálenost 1,25782 → 0); odstraněno pouze ruční druhé obrácení ve sdíleném traffic shaderu, bez změny fyziky či geometrie vnějších modelů. Skutečné diagnostické JPEG prokázalo, že větší tmavý trojúhelník Octestate není samotné stínování: původní interiérová krycí vložka vystupovala před vlastní původní lakovací plochu. Pět původních kamerových paprsků na skvrně prokazatelně zasahovalo vnitřní vložku, po přesném měřeném zasunutí nyní zasahují původní lakovací trojúhelníky; samostatný skutečný tmavý prvek antény ponechán. Pouze 6 vnitřních vrcholů každé z obou LOD variant, odměřené 1cm průsečíky ze stávající vnější geometrie; vnější pozice/normály, původní barvy, UV, indexy, kola, skla a fyzický obal nezměněny. Skutečný headless runtime 4×2 variant, přesný původní kolizní obal i 14 spojek PASS. Skutečný nový renderer: cílové tmavé pixely původní interiérové vložky far 691→52 a near 337→0, silueta změněna pod 0,25 %. Čtyři nové skutečné běžící kamerové situace s živými NPC (3 jedoucí a 2 čekající nahoře, 3 skutečně přecházející chodci v pěší fázi, 1 jedoucí dole v bezpečné vzdálenosti od kamery), nulové porušení signálu a chodců. Úplná skutečná živá regrese 56/56 (20 248,34 m) bez kontaktů, porušení signálu a pěších překryvů. Čistý přesný kandidát 4680 souborů, CRC/strom/Windows názvy bez cache a EXE, hlavní CHECK true; 39/39 fyzických/zvukových/runtimových skupin PASS v čistém importu včetně 15 844 skutečně podložených NPC bodů, 128 pěších a všech 14 spojek.

## Kontrolovaná etapa 81 – severní příjezd na skutečném terénu
Skutečný detail etapy80 odhalil vnitřní zvýšenou hranu původního obecného mostového pásu 0,05–0,124 m napříč severní vozovkou. Nejde o reálný most M7: tři oddělené lokální původní pásy 140 trojúhelníků (289,22 m²) a tři příslušné viditelné nosníky 316 trojúhelníků jsou nejméně 19,04 m před půdorysem skutečné mostovky C401.02. Všechny 560/560 skutečných fyzikálních párů původního a nezávislého podkladu (max rozdíl 0,146 m) potvrzují existující terén bez otvoru; odstraněny výhradně tři celé izolované obsoletní pásy z původní viditelné i fyzikální sítě a příslušné tři nosníky. Původní zdroje zachovány, všechny jiné plochy ponechány bitově. 491/491 skutečných výškových párů pro 1077 vrcholů původního CAD značení a 111 bodů šesti NPC tras; změněna pouze výška na skutečný povrch +28/+24 mm, X/Z, šířky, indexy, všechny konce i 14 přesných spojek zcela shodné. Skutečné 1161 příčné paprsky: původní sousední výškový rozdíl 0,12445 m → 0,04792 m; všechny 560 výšky proti nezávislému předchozímu měření shodné do 0,001 mm, 1077/111 skutečných pozic shodných do 0,001 mm. 30/60 Hz vždy 6/6 pěších a 6/6 autem napříč bývalým pásem, bez bočních kontaktů či propadu; po ustálení auta max pokles na krok 0,00265/0,00135 m, pěší 0,00327/0,00164 m. Skutečný lokální hlavní CHECK true. Skutečný renderer ve stejné kameře potvrzuje, že starý šikmý vnitřní obrubník a tmavý odkrytý konec z etapy80 zmizely; ve dvou cílených výřezech skutečných pixelů tmavé artefakty 774→0 a 737→0, značení zůstává souvislé. Úplná skutečná živá regrese 56/56 (20 248,14 m) bez kontaktů, porušení signálu a pěších překryvů; 38 fyzických/zvukových skupin PASS, všech 15 844 skutečných NPC trasových vzorků podložených (max 0,091 m), šest N/S předání při obou Hz a osm E/W skutečných předání. Windows/GPU/FPS, přesné aktuální provedení a okolní budovy dosud neověřeny.

## Kontrolovaná etapa 80 – severní příjezd mezi skutečnými krajními čarami
Skutečný půdorysný záběr etapy78 odhalil zelené pásy UVNITŘ čtyřpruhového severního příjezdu T. G. Masaryka. 15 skutečných pixelových paprsků po načtení kolizí: podlaha existuje a u zelených vnitřních ploch je původní obecná silniční textura raster G=0. Ve skutečné veřejné situaci C401.02 jsou po obou stranách původní krajní čáry, registrované polygony13/45; společný doložený rozsah z=233–260 m, 216 měřených příčných profilů, vodorovná šířka mezi vnějšími okraji 13,72–15,91 m. Konzervativní 0,125m maska 372,71m² vážené plochy, lokální asfalt původní textury ROADKIT243 ze stávajícího herního povrchu. Bez změny geometrie, kolizí, tras či CAD značení, bez domýšlení pokračování za skutečné čáry. 135/135 skutečných podpůrných paprsků, všech 15/15 původních fyzických pixelových bodů shodných do 0,013 mm, lokální kompletní hlavní CHECK true. Skutečný grafický A/B na stejných kamerách prokázal zelenou plochu mezi čarami 1822→2 dominantně zelené pixely v půdorysném jádru; ve skutečném pohledu řidiče 103300→0 pixelů, stejná CAD značení. Vnější travní pás zůstává vizuálně zachován (968→976, střední rozdíl RGB 0,653/255). Úplná skutečná regrese 56/56 (20 248,19 m) bez kontaktů, porušení signálu a pěších překryvů, 33 fyzických/zvukových skupin PASS. V původním severním pásu ale zůstává stará vyvýšená vnitřní hrana/ráf 0,05–0,124 m, která byla vidět již před tímto materiálovým zásahem; její konkrétní fyzická a vizuální oprava následuje. Windows/GPU/FPS, přesné současné provedení a okolní budovy dosud neověřeny.

## Etapa 79 – živá vizuální QA (testovací podklady)
Skutečný běh stejného kontrolovaného runtime etapy78 s běžně vytvořenými NPC, nikoliv ručně umístěnými auty nebo chodci. Čtyři připravené reálné kamerové situace (půdorys v 5 s; horní pohled v 5,5 s s 3 jedoucími a 2 čekajícími auty, 3 chodci; pěší zelená v 96,5 s se 3 skutečně přecházejícími chodci a 3 čekajícími auty; dolní průtah v 3 s s právě jedoucím autem). Headless diagnostika skutečných stavů a frustum/přímé viditelnosti PASS, nulové porušení signálu či pěší fáze. Skutečný renderer X11 Mesa již dokončen: čtyři skutečné záběry s přirozeně běžícími NPC, stejné stavy jako diagnostika, nulové porušení signálu či pěší fáze. Půdorys, horní dopravní záběr a skutečný pěší stav použitelné; dolní diagnostický kamerový snímek je příliš těsně u projíždějícího auta, neprezentujeme jej jako reprezentativní hráčský záběr. Runtime etapy78 beze změny. Žádné změny fyziky, materiálů, vozidel či herního runtime. Hratelná etapa78 zůstává stejná.

## Kontrolovaná etapa 78 – lokální horní dlažba a zvukové přechody
V aktuálním skutečném severním záběru etapy77 zůstal zelený výstupek uvnitř červené dlažby; stejné skutečné kamerové paprsky ukázaly 5–9 mm vyšší terén oproti původním 1405 trojúhelníkům červené plochy rubik52_surface. Nová konzervativní maska 175,48 m² / 44 923 buněk po 0,0625 m, každý střed a čtyři rohy ve skutečné původní ploše a původní výškové kótě. Pouze zelený vykreslený terén −4 až +40 mm nad původním povrchem je vynechán, žádná změna geometrie, kolize, CAD značení ani skutečného travního pásu mimo masku. Skutečný grafický A/B dokončen. Současně městská zpráva 3.7.2020 dokládá akustickou signalizaci přechodů; dva krátké originální nehudební herní zvuky ve skutečných dvou existujících hlavách, dosah 18 m, potlačení spodního průtahu, pauza, mute, oddělené herní stavy čeká/jdi. Žádné skutečné řídicí intervaly ani autentická nahrávka. PCM 22 klipů, 17 emitérů, obecný mixer i skutečný 30/60 průchod zvukovým testem PASS. Skutečný grafický A/B ve stejné kameře potvrzuje odstranění zeleného fleku uvnitř červené dlažby: oba prahy 90/61→0/0 pixelů, skutečný travní pás přesně 1676/1574→1676/1574. Šest přehledů a čtyři detaily v X11 Mesa llvmpipe, shodné fyzické a grafické pozice všech 6 signalizačních stožárů, 20/20 SO401 a 40 kotev. Snímky spodního průtahu a tunelu bitově shodné s etapou76. Úplná skutečná regrese 56/56 (20 247,93 m) bez kontaktů, porušení signálu a pěších překryvů; 128 pěších, 140 průchodů živých NPC všech 10 přechodů, 8 E/W jízd, všech 32 fyzických/zvukových testových skupin PASS a opakovaný zvukový test bez původního přechodného upozornění při ukončení. Skutečný poslech/Windows GPU/FPS, přesné současné provedení a okolní budovy dosud neověřeny.

## Kontrolovaná etapa 77 – skutečné patky šesti existujících semaforů
Skutečná kontrola 6 stávajících viditelných signalizačních stožárů zjistila, že 4 nebyly fyzicky solidní a 3 měly patku 5–7 cm nad povrchem. Zachovány původní X/Z z uživatelské reference, pouze výška čtyř patek podle 9 skutečných paprsků na každou a shodný fyzický sloupek. Obě uživatelem zakázané středové pozice ostrůvků stále bez stožáru. Nezávisle znovu získáno 19 kruhových kandidátů veřejného C401.02 (18 aktuálně podložených; 1 vzdálený mimo kontrolu); několik dokumentových pozic přímo zasahuje stávající pěší trasy, proto žádný další nepřidán a nepředstíráme aktuální zaměření. Všechny 4 nové pevné stožáry minimálně 3,75 m od aktivních NPC jízd a 1,25 m od pěších NPC tras, od testovaných hráčských pěších tras min. 0,822 m. Skutečné fyzické testy 30/60 Hz: 6/6 stožárů, 288 horizontálních paprsků, 96 kontrol patek, 24 skutečných hráčských příchodů, bez průchodu stožárem či chyb. Kompletní skutečná regrese 56/56 (20 247,46 m) při 30/60 Hz, nulové kontakty, porušení signálu a pěší překryvy; 128 pěších průchodů, 140 průchodů živých NPC všech 10 přechodů, 8 E/W jízd a celkem 28 fyzických skupin PASS. Skutečný X11 Mesa renderer čtyři detailní záběry potvrzuje patky, všech šest viditelných stožárů a fyzické osy shodně (nulová odchylka); 20/20 SO401 a 40 kotev beze změny. Malý zelený výstupek v horní červené dlažbě odhalen k další lokální opravě; okolní budovy, přesný aktuální stav a Windows/GPU/FPS nejsou hotové či ověřené.

## Kontrolovaná etapa 76 – původní asfalt přes celý Rubikův nájezd
Etapa75 skutečné A/B bez zelených výstupků (473/155→0/0 ve dvou stejných výřezech), hladší značení; nově 180–230m přechod původní asfaltové textury ROADKIT243 namísto šachovnicového fallbacku u všech čtyř ramp. Skutečný renderer test 20 instancí/40 hlav, 6 skutečných záběrů a kontrolovaná QA. Úplná skutečná fyzická regrese: 56/56 živých jízd autem a motorkou při 30/60 Hz (20 248,96 m), bez kontaktů, porušení signálu a pěších překryvů; 128 pěších průchodů, 140 průchodů živých NPC všech 10 přechodů, 8 E/W jízd, 176 vnějších pěších zkoušek, 48 bariér mostu, 56 horních, 68 spodních a 16 západních bariér; všech 25 sériových kontrol PASS. Windows, cílové GPU/FPS a přesné nedoložené detaily skutečného exteriéru zůstávají neověřeny.
 
## Pracovní etapa 75 – skutečné rendery a materiálové mezery
Etapa73 úplný fyzický PASS 56 jízd a ostatní regrese, skutečné grafické záběry ukázaly zbývající zelené výstupky u spodní zdi a zubaté generické značení. Vnější rampy 220 řezů/3520 paprsků a 176 skutečných pěších pokusů bez propadu; žádný nový smyšlený násep. Materiálová maska přesných původních 234,083 m² spodních pásů a lokální vyhlazení pruhů; grafické A/B před vydáním.
 
## Pracovní etapa 73 – fyzický celoplošný re-audit
64 oříznutých přesných původních ploch mimo trasy, 15,126 m², 256 skutečných paprsků. 2,571 m² ve swept koridoru nepřidáno, protože 200 skutečných paprsků prokazuje již funkční podlahu. Nový úplný audit 792 spodních ploch/3168 paprsků bez nedostatku; opakovaný audit 2799 původních horních ploch/11196 paprsků má pouze tři překryté prokazatelně podpírané spodní plochy. 68 skutečných dolních bariér PASS. Nadále skutečná grafika a plná regrese, nepřeskakovat jinam.
 
## Pracovní etapa 72 – spodní pásy stěn
Skutečné spodní svodidlo 68/68 fyzických pokusů, 792 původních viditelných ploch/3168 paprsků. 137 přesných původních ploch/souhlasných kolizí 34,90 m² a 548 podpůrných kontrol bez výpadku. 30 blízkých trase stále drženo; cílený ořez po přesném prostorovém posouzení. Stožáry původní i nová krycí fyzika skutečně zkontrolovány, 160/160. Práce stále Rubikova.
 
## Pracovní etapa 71 – fyzická návaznost původních čtyř ramp
Audit 2799 ploch původního vizuálu, 11196 skutečných paprsků. 2760 přesně shodných kolizních trojúhelníků (1352,13 m²), bez dalšího viditelného modelu a bez změny zdrojového vizuálu, 11040 kontrol skutečného podkladu. Na původních okrajích dvě vady z 28 stanic (2× každá), následně po skutečném ověření 706 sousedních jízdních vzorků opraveny: všech 56 hráčských pokusů 30/60 prošlo, příčné paprsky skutečná zábradlí a boční kontakt zvýšené římsy. Tři překryté spodní plochy zatím drženy, dokončit jejich kontrolu a živé regrese, skutečnou grafiku; nepřecházet jinam.

## Pracovní etapa 68 – chybějící zádržné systémy a propad R2
42,144 m modrých a 39,319 m šedých chybějících svodidel, přesné původní navázání, 1300 skutečných fyzikálních paprsků PASS. První pěší test odhalil skutečný propad před železnou zábranou; doplněna měřená podpora chybějícího západního asfaltu a přesná fyzická podpora existující vizuální části. 16/16 nových pokusů, max pokles 4,8 mm oproti 334 mm; 345 skutečných podpůrných paprsků bez miss. Dále celý původní povrch10 podél zbývajících náběhů a skutečné grafické ověření, žádná nová zóna.

## Pracovní etapa 66 – 12 viditelných podjezdových svítidel
Všech 12 starých ilustrativních čoček zcela skrytých za skutečnou stěnou; přesné světelné kotvy na povrchu, 24 shodných kolizních boxů nad průjezdným profilem, potvrzeno 12/12 fyzických zásahů a 12/12 původních stěn. Všech 20 SO401 světel, 56/56 živých jízd po nových svítidlech. Skutečný grafický běh stále nedostupný.

## Pracovní etapa 65 – 20 fyzicky podložených SO401 bodů
Poslední přesný bod 59 na původní nerovné ilustrační římse: 1517 skutečných průřezových paprsků, doložená šířka 1,6m a příčný sklon, lokální drobná korekce jen v ploše patky. 288 přesně párovaných nových viditelných a kolizních ploch, původní solid stěny a zábradlí bitově beze změny. 20/20 stožárů, 40 hlav; fyzické testy patky prošly. Celá živá regrese a skutečný grafický běh před stabilním vydáním, pokračovat Rubikova.

## Pracovní etapa 64 – 2025 konkrétní obraz povrchu, fyzické regrese
Září 2025 potvrzuje svisle zvětralý neutrální beton a část velkého modrého nápisu; pouze změřená relativní barevná variace, vlastní procedurální materiál, žádné kopírování obrazových dat. GLES3 materiálový proužek a skutečný Godot main/kolizní test PASS, grafická scéna stále neověřena. Celá živá matice etapy63 56 jízd, 128 pěších průchodů a 8 dlouhých aktuálních E/W jízd ověřena. Poslední stožár59 stále nepodložen na schodovité římsové geometrii, nápis/znak bez ověření celého umístění a oprávnění k použití. Dále Rubikova, nejdřív skutečná grafika a přesnost římsy; žádná jiná oblast.

## Pracovní etapa 63 – chybějící západní ukončení R2/R3
Podle zeleného registrovaného půdorysu, souvislého koncového fragmentu a skutečných pohledů vytvořeny jen chybějící části 50,355 m², přesná shodná fyzická a vizuální geometrie. Dvě nově fyzicky podložené projektové lampy, celkem 19/20; poslední kořen59 ještě čeká na podloženou opravu nerovné římsy. Fyzické lokální testy a stará podpůrná regrese prošly; kompletní živé jízdy a skutečná grafika před stabilním vydáním. Rubikova stále priorita.

## Pracovní etapa 61 – 49 odvozených spár stěn z PDPS
Čtyři skutečné vektorové pohledy, 20mm projektová šířka spár, jemně hlazený beton, materiál pouze na doložených plochách 4/5. Nezávislý GLES3 compile/render materiálového proužku PASS; skutečný Godot vizuální běh zatím blokován. 49+98 skutečných fyzikálních paprsků bez miss. Fyzické regrese etapy60 56 jízd a 128 pěších průchodů PASS; tři stožáry podrženy. Nadále Rubikova, nejdřív grafické ověření, skutečné náběhy a případná přesná výmalba doložená aktuálními snímky.

## Pracovní etapa 60 – přesné stožáry a skutečné patky
SO401 D401-1/2/3: 20 projektových bodů dvouramenných 12m lamp, 17 bezpečně podepřených stávajícím vizuálním povrchem, 34 hlav, 3 pozice pozastaveny. Fyzický test všech nových stožárů a 136 paprsků patky, 5 starých generovaných lamp odstraněno, stejný omezený fond nočních světel. Vydání až po fyzické regresi a skutečné grafické kontrole; další Rubikova: tři nepodložené body, původní viditelná římsa, přesné pracovní spáry a nátěry podle doložených podkladů (nikoliv domy/nové zóny).

## Etapa 59 – všech 14 předání Rubikovy do města
Osm nových východních/západních předání do původních městských tras, šest N/S zachováno. Reálné podložené jízdní dráhy, skutečné předání i souběžné slučování NPC, hráčův fyzický průjezd dlouhých úseků, živá pěší síť ověřena. Pokračovat ověřením konečné jízdní matice a čistého samostatného ZIPu; další Rubikova: konstrukční a světelné detaily proti veřejným výkresům, doložené současné fotografie, nikoliv domy ani nové zóny. Přesná zakázka ŘSD nalezena, skutečná PDPS estakády ještě nezískána.

## Pracovní etapa 57 – živá pěší síť
Všech 10 skutečných přechodů, čtyři souvislé pěší trasy, dvě oddělené stopy na sdílených úsecích s fyzickým podložením a ověřeným odstupem. Samostatná simulovaná pěší fáze a skutečná kontrola obsazení před rozjezdem aut. Dva bezpečně přesunuté stožáry dle projektových symbolů s ověřeným podkladem. Po kompletní jízdní matici, grafickém běhu a čistém ZIP importu vydat hratelnou větev. Nově ověřena samostatná PDPS opěrných zdí Rubikovy z 11/2018: přesné geometrické výkresy pro registraci a nápravu výšek/povrchů proti současné scéně. Dále dokončit plynulé východní/západní napojení. Bez tvrzení o aktuálním reálném programu řízení, as-built přesnosti a FPS na Windows.

## Etapa 58 – ověřené půdorysy všech čtyř zdí a odstranění vizuálních úlomků
PDPS 11/2018, dva výkresy po 21 kontrolních křížích, 0,005 m RMS registrace vůči vlastní projektové mřížce. Čtyři plochy zdí 721,25 m² proti legendě 722 m². V reálném renderu nalezeny viditelné tmavé fragmenty starého podhledu vystupující nad vozovku: přesná identifikace povrchu 13, oříznuto 558 konkrétních ploch a jejich shodná kolize; čtyři skutečné grafické A/B pohledy, 11207 podpor, 57 mostních profilů, 128 procházek, 48 zábran, 56/56 živých jízd, 1200s populace při 30/60. Skutečné 40 příčné kontroly všech čtyř stěn v doložené šířce. Samostatně dokončit východ/západ provoz; před další zónou vizuální a fyzické kontroly.

## Etapa 56 – funkční řízení NPC na Rubikově
Deset stop čar z veřejného CAD, samostatný spodní průtah, čtyři oddělené simulované směrové fáze, skutečná kontrola uvolnění. Dlouhodobá regrese protisměrů. Dále přesnější fyzická poloha semaforů mimo chodníky, skutečné lokální pěší trasy se samostatnou bezpečnou herní fází, východní/západní napojení městského provozu. Žádné tvrzení o aktuálním reálném programu řízení.

## Pracovní etapa 55 – plynulé předání sever/jih
6 severních a jižních směrů propojených s původními městskými smyčkami přes totožné fyzicky podložené vzorky. Ověřit čisté vydání, vyřešit východní/západní napojení na skutečné navazující silnice bez skoků; následně pravidla světel a lokální pěší provoz.

## Etapa 54 – lokální živá Rubikova
Fyzicky doložené pokračování všech 14 NPC směrů, ověřený průjezd skutečného auta a motorky s živými vozy a skutečné osvětlení tunelu. Příští krok: přechod NPC do navazující celoměstské sítě, semaforové pravidlo a bezpečné lokální pěší NPC; pokračovat v přísné zóně až po kontrole Rubikovy. Výkon na uživatelově zařízení neprokázán.

## Pracovní etapa 53 – živé NPC přes skutečné nivelety
Ověřeno 14 fyzicky podložených tras; aktivace ve výchozím stavu čeká, dokud skutečná vozidla nemohou bezpečně navázat mimo spojité jádro. Dokončit NPC odbočení, potvrdit přítomnost na obou úrovních a průjezd hráče bez zablokování. Žádné smyčky skokem ani zakrytá mezera.

## Pracovní etapa 52 – kontrola materiálů Rubikovy
V reálném grafickém běhu porovnávat barvy chodníků a obrubníků s CAD a ortofotem; po fyzicky ověřené etapě 51 odstranit vizuální přesah dlažby do jízdního pruhu. Ověřit novou čistou verzi, noční osvětlení a živý provoz, nepřeskakovat jinam.

## Pracovní etapa 51 – návaznosti všech směrů a pěších tras Rubikovy
Celá fyzická matice 14 jízdních směrů/pruhů a přístupů, CAD směry zeber, souvislé pěší trasy, opravené zábradlí u jižního mostu. Po opakovaných regresích čistý ZIP import a skutečné grafické snímky; před vydáním ověřit, že nedošlo k regresím.

## Pracovní etapa 50 – dokumentace a fyzická kontrola Rubikovy
Prioritou jsou všechny směry na horní i dolní úrovni, skutečné odbočení, průjezdy automobilem a motocyklem, pěší přechody, souvislá kolizní podlaha, bezpečné zábradlí, portály bez děr a geometrie podle veřejné dokumentace M7. Stabilní větev až po úplné kontrole. Vyhledávat rovněž stavební dokumentaci estakády I/48 a dalších městských staveb.

## Etapa 49 – uživatelské referenční pruhy Rubikova
Cíleně opravit konfiguraci 4 → 3 → 2 na obou přístupech nad tunelem, výrazné ostrůvky, reálné přechody, oddělení odbočení, povrch a svítidla v tunelu. Bez změny rozsahu města či nových misí. Po ověření se vrátit k rozpracovanému domu Na Štěpnici 1265 v přísné zóně Zámeckého náměstí. 

## Etapa 48 – cílený návrat k Rubikově
Priorita dle uživatele: souvislá horní křižovatka, spodní průjezdný tunel, samostatný železniční most, ortofoto a skutečný grafický výstup. Po kontrole pokračovat v již domluvené systematické zóně Zámeckého náměstí; nepřeskakovat na mise ani další herní systémy.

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

**Checkpoint 18:00 dne 30.12.2026:** uživatel chce plnou aktuální
verzi pro vlastní Windows playtest; vývoj poté pokračuje odděleně
v godot-development. Před publikací čistý root ZIP, import a
funkční regresní scéna; pokud skutečný grafický renderer není
dostupný, jde výslovně o funkčně ověřený testovací checkpoint,
nikoli o potvrzení min. 30 FPS nebo dokončeného vizuálního QA.
Přesný commit zůstává reprodukovatelný i při dalších změnách.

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

### Úplná zkouška dosavadního výřezu
V Godot 4.8 headless s výslovně nastavenými 30 Hz, bez živého provozu,
prošlo všech pět původních dlouhých jízd: 5 706 + 3 092 + 2 633 +
3 767 + 1 561 = **16 759 postupových metrů**. Nejvyšší odchylka
2,441 m; dva kroky mimo podlahu na první trase. Včetně kontroly
57 mostních bodů, návazností terénu, 42 středových terénních dlaždic,
294 oblastních dlaždic, 2 639 generických budov ve vnitřní oblasti,
6 447 předměstských stop, trasy vlaku 5 630 vzorků, dvě stanice
se vzdáleností 5 282,3 m, testu světel a drifta. Test drifta má při
ukončení jeden varovný únik objektu (výsledek testu 0). Celkové
hraní s veškerým živým provozem či vizuální výsledek neověřeny.

## Etapa 14 / rozměrový audit podkladů
`python godot/tools/coverage_audit.py` přečte existující `fm-data/outer.js`;
výsledek tohoto zdroje je v `tools/coverage14.json`. Nepoužívá nový
mapový podklad. Obdélník Godot 24,576 km² pokrývá 6 331 z 13 680
centrů vnějších zdrojových půdorysů (7 349 mimo něj), 330,639 km
z 825,439 km zdrojových silničních linií, 11,552 z 46,060 km
kolejových linií a 51,052 z 188,992 km vodních linií. Jde o geometrický
průnik podkladů, nikoli délky ověřených průjezdných cest.
Dva nepojmenované hraniční prstence ve zdroji mají plochy 9,8521 a
41,6914 km²; výřez pokrývá 0,41 % a 37,56 % jejich plochy.
Identitu hranic je nutné ověřit před označením jako přesná správní území.
Jejich společný obal s rezervou 96 m, zarovnaný na stávající síť
128 × 96 m, činí cca 153,944 km² (uvnitř dostupného rastru).
Nelze jej rozumně načíst jako jediný existující atlas.
Další postup: přejít na parametrickou oblast a zónově dělené rastrové
textury/výšky, nejprve souvislá kapsa na jih od dosavadní trasy k Dobré,
pak západní a jižní Frýdek-Místek; uchovat přesné stávající spoje,
vymezit měkké hranice a vytvářet kolize jen v okolí hráče.
Průběžné testy: rasterové překryvy a společné okraje, vodní/železniční
kontinuita, navazující přístupové trasy, počty stop a zdrojové SHA.
Aktuální výřez zatím nezvětšen.

### První experimentální jižní výškový blok
`tools/patch_height.py fm-data/outer.js godot/world/outer.fm VÝSTUP`
generuje obdélník (5160, 3102) až (6184, 3870) ve zdrojové metrické
soustavě, přímo navazující na jižní hranu stávající oblasti směrem
k sídlu Dobrá. Rozloha **0,786432 km²**, 64 samostatných dlaždic
128 × 96 m, 2m interpolační mřížka z 10m zdrojové výškové mřížky.
Kontrola všech 112 společných hran dlaždic a 513 bodů starého severního
spoje: přesná numerická shoda. Před vyrovnáním se spoj lišil max
0,000059 m; 40m plynulý přechod. Potenciální zdrojový inventář
v obdélníku: 364 centroidů půdorysů a 12,076 km silničních linií.
Úplný manifest s kontrolními součty je v `tools/south_patch14_manifest.json`.
Tři analytické testy generátoru prošly. Jde o výšková data mimo běžící
hru; žádné nové domy, splavné řeky, sjízdné cesty ani rozšířená plocha
zatím nejsou implementované. Další krok je datově řízený loader a
kolizní napojení tile patch, následně povrchy a silnice.
Izolovaný test Godot `tools/test_patch_height_runtime.gd -- --patch-dir=...`
na vygenerovaných datech skutečně vytvořil 64 HeightMapShape3D a osm
navazujících existujících dlaždic. 312 fyzikálních paprsků ve středech,
společných hranách a starém severním spoji prošlo; max chyba
0,000000477 m. Nejde o nové osazení v živé scéně ani kontrolu renderu.
Připraven samostatný `height_patch.gd` loader: načítá pouze okolí
3 × 3 dlaždic (max. 9 collision buněk), kontroluje SHA-256 komprimovaných
i rozbalených dat, před změnou aktivních buněk ověřuje celý další
výběr a nepřevádí dotaz mimo rozšíření na hranici.
`tools/test_height_patch_stream.gd` projel středy všech 64 buněk
(64 raycastů, max chyba 0,000000477 m), otestoval uvolnění všech
collision buněk po opuštění a odmítnutí poškozeného souboru bez
zavedení části nové oblasti. Loader zatím **není připojen do city.gd**,
protože chybí povrchové textury, silnice, budovy a skutečné grafické
ověření nové oblasti.

## Rozšíření zadání / zvuk a arkádový trénink
Doplněno do vývojové scény: **12 originálních procedurálních zvuků**,
bez nahrávek, chráněné hudby a hlasů. Pět omezených prostorových
smyček (vítr, motor hráče, vozovka, vlak, nejbližší NPC auto), kroky
podle přibližné masky cest a skutečného posunu, brzda, klakson, náraz a
krátké UI/arkádové efekty. Tři vlastní audio sběrnice; F6 vypne zvuk,
F7/F8 změní hlasitost, H klakson. Mapa pozastavuje městský zvuk.
Zdroj generuje PCM 22050 Hz, 16 bit, s kontrolovanými smyčkami a
špičkami; nejvyšší z kontrolovaných špiček byla 16257 ze 32767.
`tools/test_city_audio.gd` kontroluje skutečné PCM, délky, smyčky,
pozice, změnu výšky motoru, události a směrování sběrnic.
Zvukový hardware ani poslechový mix v cloudové headless relaci
nejsou ověřeny.

Q na pěší postavě (mimo mapu, auto, vlak a drift) otevře první
izolovaný **fiktivní arkádový trénink** s pěti pohyblivými
geometrickými terči, dvěma stylizovanými energetickými režimy,
oddělenými kapacitami, dobíjením, skóre a animací záblesku.
1/2 vybere režim, F dobije energii, levé tlačítko vystřelí impuls,
Q/Esc vystoupí. Během tréninku stojí město i vlak. Žádné skutečné
zbraně, raycast proti NPC či herní střelba ve světě zatím nejsou
součástí tohoto modulu. `tools/test_arcade_range.gd` a
`tools/test_city_practice.gd` ověřily výběr, zásah, minutí, cooldown,
dobití, oddělené zásoby, reset, skutečný vstup do režimu z města,
pozastavení a návrat. Nejde o vizuální či poslechovou zkoušku.

### Materiálová kontrola zdrojů Daisy
Porovnání veřejného indexu Daisy (blob
`c07e36ff563cea3514a14a8286ee20aad00634eb`, 390 studií),
HTML stream registru a skutečného Godot neighborhood katalogu
našlo **154 shod ID modelu, mapového ID a SHA původního GLB**.
Šest má ve zdroji gate, již existují v katalogu; audit není nový
souhlas s importem. Ostatní zdrojové studie nejsou tímto aktivované.
`tools/audit_daisy_pbr.py` pro všech 154 rozbalil ověřené původní
GLB, ověřil SHA komprese i zdroje, 1 716 obrázků a 2 011 materiálů.
Skutečných 1 716 skupin s texturou mělo přesnou identitu obrázku po
stejném převodu do 384 px, 998 unikátních sdílených textur ověřeno
proti hashům. Žádné překreslování barev. Původní obrázkové materiály
mají drsnost 0,84 a metalicitu 0,0. Původní barevné materiály mají
drsnosti 0,23/0,30/0,32; 145 agregovaných barevných skupin prokazatelně
homogenních ve vlastních zdrojových modelech dříve používalo obecný
procedurální plášť. Nový `world/material_pbr.fm` pro ně obnovuje přesný
skalární PBR a barvu vrcholů, bez přidávání neexistujících map či
průhlednosti (všechny tyto zdrojové materiály jsou OPAQUE).
`tools/test_daisy_textures.gd` v Godot 4.8 headless ověřil všech 154
skutečně texturovaných modelů, 1 716 texturovaných ploch, 145 opravených
barevných materiálů, pět LOD ploch a 180 823 trojúhelníků. Všech
886 modelů prošlo původním datovým testem; 22 dříve opravených
explicitně průhledných ploch jiných modelů zůstává funkční.
Skutečný odraz oblohy a zobrazení ve Windows zatím vizuálně neověřeny.

### Etapa 14 / povrch jižního bloku
`tools/patch_surface.py` vytvořil pro stejný výškový obdélník (1024×768 m)
barevný atlas 512×384, analytické masky silnic/chodníků/vody 1024×768
a přehled. Přepočet osmimetrového kontrolního přesahu stávající atlas
shodně reprodukoval v 8 190 z 8 192 pixelů; maximální rozdíl 1 pouze
v jednom kanálu chodníku, kanály silnic a vody přesné. Dva silniční
a jeden vodní průřez navazují. Barevný atlas má přesnou starou
hranici 512 pixelů s 8m prolínáním. Dva analytické testy a skutečný
headless import textur `tools/test_patch_surface_runtime.gd` prošly:
39 966 silničních, 3 618 pěších a 16 297 vodních pixelů, rozdíl
barvy na severní hranici 0. Manifest v tools/south_surface14_manifest.json.
Není to ještě běžící ani sjízdná část hry.
První blok terénu i povrchů je nyní součástí vývojových podkladů
`world/patches/south14/{height,surface}`: 64 komprimovaných výškových
dlaždic a mapové rastry, každý soubor kontrolován podle manifestu.
Rozšířený experimentální loader vytvoří pro okolní dlaždice skutečné
ArrayMesh s patch-wide UV a okolními výškovými vzorky pro normály,
používá stejné analytické barvení cest/vody jako základní terén.
`tools/test_patch_mesh.gd` ověřil 64 sítí, 203 840 vrcholů, 393 216
trojúhelníků a 8 001 unikátních vzorků okrajů se shodnými výškami,
normálami a UV; v okolí jsou současně nejvýše 9 sítí/kolizí.
Vykreslení shaderu na fyzickém GPU a propojení do živého města dosud
neověřeno. Není aktivní nový herní prostor.

### Pěší skok (dodatečný požadavek)
Při běžné chůzi a zachycené myši mezerník zařadí jednorázový
pěší skok. Pěší těleso nově zachovává svislou rychlost ve vzduchu
a gravitaci; při odrazu vypíná přichycení k podlaze, při dopadu se
vrací k dosavadnímu režimu přichycení. Stisk ve vzduchu nepřidá
dvojskok. Pohyb vodorovně zůstává, zvuk kroků se nepouští ve
vzduchu. V autě mezerník stále brzdí, ve vlaku zachovává původní
funkci. Mapa a samostatný arkádový režim mají přednost.
`tools/test_jump.gd` v reálné scéně headless při 60 fyzikálních
krocích/s ověřil vrchol skoku 0,856 m, 37 kroků ve vzduchu,
bez druhého skoku a bezpečné dosednutí na původní výšku. V dummy
okně je případně vstupní událost ověřena přes stejnou interní frontu;
fyzický stisk ve Windows a vizuální animace ještě neověřeny.

### Etapa 14 / propojení jižního bloku do scény
Rozšíření 1 024 × 768 m (0,786432 km²) je aktivní ve vývojové
scéně. Plocha souvislého terénu 24,576 + 0,786432 = 25,362432 km²
není obdélník. Mapa M zobrazuje skutečný nový výřez v odpovídajícím
měřítku. Výška pod nohama/koly, voda, hard-surface zvuk kroků a
bezpečné okraje používají nový rastr. Mimo sjednocený obrys není
hráč vpuštěn do prázdna. Při chybě kontrolního součtu se rozšíření
neaktivuje, při chybě nového streamu je vypnuto do restartu.
Vzdálená 8m síť má všech 64 dlaždic a 41 984 trojúhelníků;
při aktivaci blízké 2m sítě se vzdálená skryje. Obě LOD mají
shodné úplné okraje (14 336 porovnaných vzorků). Maximálně 9
okolních kolizí/detailních sítí. `tools/test_city_south_patch.gd`
ověřuje skutečné město, pěší i automobilovou cestu tam a zpět přes
obě napojení na jihu (x 4662 a 5027), mapu, masku vody a okraj.
Stále chybí kompletní zástavba, navazující provoz a ověření
skutečného grafického zobrazení, takže zatím pouze godot-development.

### Etapa 14 / zástavba a průjezd jižním výřezem
`tools/patch_buildings.py` z přesné kopie existujícího veřejného
`fm-data/outer.js` vybral 364 mapových centroidů; 360 celých
půdorysů (2,7–12,4 m zdrojová výška) bez konfliktu s původními ID,
čtyři přesahující hranici ponechány mimo. Nebyla stažena nová
data ani přeneseny soukromé modely Daisy. Zdrojová polygonová
geometrie a výška jsou zachovány, kolineární mezivrcholy jsou
odstraněny beze změny půdorysu. Nový loader ověří hash, vlastníky,
triangulaci, geometrické překryvy a výšku vůči terénu. Ploché
střechy, barevné fasádní vzory a okna jsou obecná dočasná grafika,
ne ověřená skutečná architektura. Kolize a zobrazení mají 46
skupin, dohromady 5 856 trojúhelníků, nejvýš 9 místních skupin kolizí.
V testu `tools/test_south_buildings.gd` prošlo 360 střešních a
360 bočních paprsků (max. odchylka výšky střechy 0,000052 m) a
skutečný pohyb pěší postavy se zastavil na budově. M → P přidává
nový start na obytné komunikaci; skutečný mapový vstup, rozjezd
a bezpečný návrat ověřeny v headless.
`tools/test_patch_buildings.py` ověřuje identickou reprodukci
36kB datového souboru z existující zdrojové mapy.
`tools/south_routes.py` a `tools/test_south_routes.gd` zkontrolovaly
čtyři skutečné zdrojové komunikace v obou směrech, jedna přes
severní hranici a tři obytné v novém výřezu. Při 30Hz a 60Hz
všech 8 jízd dokončilo 2 032 m vzorkovaného postupu; při 30Hz
bez bočního kontaktu, při 60Hz dva jednotlivé krátké kontakty
s výškovým terénem (ne se zástavbou), takže přísný 60Hz test
ještě není splněn. Maximální odchylka přibližně 0,64 m.
Další práce: nerovnosti kontaktu auta, živý provoz a vegetace.
Druhá krátká obslužná větev pouze končí u hranice; nebyla
uměle prodloužena. Pěší cesta 69434628 skutečně překračuje
hranici a je fyzikálně ověřena tam i zpět. Předešlé přímé
testy v místě obslužné větve neznamenaly skutečné průjezdné
silniční spojení. Regrese původních ovládacích prvků, mapy,
vlaku, skoku, arkády a `--check` prošly. Vizuální a cílové
výkonové QA nadále čeká, hratelná větev nezměněna.

### Etapa 14 / odstranění zachytávání podvozku
Opakovaný test potvrdil kontakt právě původního BoxShape3D
spodního rohu karoserie s vnitřní hranou výškové sítě; podpěrná
koule nebyla zdrojem tohoto bočního kontaktu. Nový konvexní
kolizní obal zachovává plnou horní šířku 1,82 m a délku 4,52 m,
dolní rohy jsou šikmé (spodní prstenec y=0,355 m, horní
y=1,405 m). Podpěrná koule, vizuální model, pohyb a řízení
se nemění. Nejde o odstranění kolizí: skutečný pěší i automobilový
náraz proti mapové budově postavu/auto zastavil mimo půdorys.
V novém bloku 8 jízd při 30 Hz a 8 při 60 Hz prošlo bez
bočního kontaktu, 2 032 m v obou režimech. Původních 5 dlouhých
tras při 30 Hz: 16 759 m, 0 neúspěšných; živé nájezdy 487 m,
0 kontaktů s NPC; tři krátké trasy 738 m při 30 i 60 Hz se
14 aktivními auty, 0 kontaktů s NPC. Regrese ovládání, skoku,
arkády, 57 mostních paprsků, mapy, vlaku a `--check` prošly.
Toto jsou fyzikální testy; fyzické Windows FPS a vizuální QA
zůstávají otevřené. Vydání godot-hrat beze změny.

### Etapa 14 / jižní vegetace a živý provoz
`tools/south_life.py` reprodukovatelně vybírá původní veřejné
mapové záznamy, nikoli nová geodetická data. Z 371 kandidátů
326 prošlo odstupem od vody, půdorysů i cest, zůstalo 259
po prostorově rovnoměrném omezení hustoty přibližně o 30 %.
Sdílený strom používá standardní blízkou listovou vrstvu,
vzdálenější siluetu a streamované kmenové kolize. 259 skutečných
kmenových paprsků ve scéně prošlo, nejvýš 12 přítomných skupin.
Skutečné dřeviny ani přesná místa jednotlivých stromů nejsou
ověřena; jde o stávající mapové vzorky vegetace.

Z 314 směrových silničních segmentů vyšly 3 spojité okruhy,
1 138 jednometrových vzorků. Šest kandidátů zadrženo pro
blízkost staveb, jeden pro ostrý/úzký průběh. Chodci mají 15
samostatných tras, 2 326 vzorků z veřejných pěších cest; pěší
cesty nejsou používány automobily. Vše ověřeno vůči vodní masce,
terénní výšce, půdorysům a stromům. Nové soubory v
`world/patches/south14/life` mají hash zdrojové mapy, povrchů,
půdorysů a vlastních souborů; loader kontroluje součty, hranice,
délku tras a výšku. Chybná data populaci nezapojí. Pokud se
rozšíření zakáže během hry, nové trasy a NPC se uvolní, původní
indexy zůstanou.

`tools/test_south_population.gd` projel všechny 3 NPC okruhy
(1 138 m), 651 fyzikálních kontrol objemu bez zásahu stromu či
budovy, pohyb po snímku do 0,194 m; chodci se na konci všech
15 tras skutečně otočí bez přeskoku. Běžný jižní rozpočet 6 aut
a 9 chodců, úsporný 3/5, max. 2 auta na okruh. Hustší původní
test 14 aut měl vzájemné blokování na sdíleném uzlu, proto
oddělený menší rozpočet odpovídá velikosti výřezu. Původní
limit 14/13 mimo nový výřez zůstává. `tools/test_south_live_drives.gd`
ověřil 3 průjezdy 738 m s aktivní dopravou při 30 a 60 Hz,
nejvýš 4 současná auta při těchto jízdách, 0 dotyků s NPC,
maximální odchylka 0,91 m. V běžné simulaci ověřen limit 6/9
a zmenšení v úsporném režimu. Při fyzikálním testu povrchu
a budov zůstaly předchozí kolize funkční. Zatím žádné nové
linkové autobusy, semafory ani certifikace reálné dopravní logiky.
Grafická kvalita, slyšitelný mix a výkon na Windows stále
neověřeny; hratelná větev nezměněna.

### Etapa 14 / druhý připojitelný výřez, západní Místek
Nový připojitelný obdélník zdrojových souřadnic
[-984,2334,40,3102] (1 024 × 768 m) navazuje na západní hranu
původní mapy. Celkem 26,148864 km² terénu v nepravidelném
obrysu. `tools/extension_patch.py` zobecňuje přípravu na čtyři
orientace hran. Původní 10m vzorky se interpolují na 2m síť,
385 vzorků společné východní hrany nového výřezu je bitově
shodných s původním výřezem, 112 společných hran dlaždic též.
Max. korekce na hraně 0,000052 m. Při rekonstrukci pouze z
outer.js se starý přesah shodoval jen 97,40 %; správný původní
sjednocený zdroj world.js + outer.js dal 6 141 z 6 144 pixelů
shodných (99,9512 %), max. rozdíl jednoho kroku zeleného kanálu.
14 silničních a osm pěších průřezů analytické masky se páruje
na hraně. Toto není tvrzení, že byly všechny průřezy projeté.
Barevná 2m hrana má 384 shodných pixelů. Podklady přinášejí
24,675 km čar silnic/cest zdroje, nikoli délku všech sjízdných
komunikací. `tools/test_extension_patch.py` ověřil všechny čtyři
orientace a 69 byte-identických souborů; `test_extension_runtime.gd`
ověřil 88 skutečných fyzikálních paprsků (max. chyba 0 m),
385 starých hraničních výšek, mapové masky a barvu. Oba výřezy
mají samostatné plné 2m a lehké 8m sítě; registry validují
společnou hranici, neumožňují překryv plochy, společný obrys
má bezpečné okraje. Mapa přizpůsobí měřítko a přepočítá vlakovou
trasu ze světových souřadnic; přibyl M → Z na Vojtěcha Martínka.
`tools/test_city_west_patch.gd` ověřil živou scénu, dvě rozšíření,
mapový přesun, rozjezd auta a pěší přechod hranice tam i zpět.

Nových 312 zástupných mapových objemů (329 centroidů, 17 přesahů
pozastaveno) ze stejných veřejných podkladů; žádné duplikáty
původních ani jižních ID. Nejsou to ručně ověřené modely Daisy.
50 skupin, 5 271 trojúhelníků, maximálně devět kolizních
skupin. Nový test `tools/test_west_buildings.gd` ověřil 312
střešních a 312 exponovaných bočních průsečíků; u sdílených
stěn se nekontroluje zakrytá hrana jako veřejná fasáda.
Skutečný hráč/auto zastaven na stěně. Zdroj přesný půdorys a
výška 2,7–22,0 m, dočasná barevnost a ploché střechy. Celkem
672 zástupných objemů v obou nových blocích, 886 původních
detailních modelů zůstalo beze změny.

`tools/west_routes.py` zachovává skutečné zdrojové směry
jednosměrných větví. `tools/test_west_routes.gd` v živé scéně
ověřil Vojtěcha Martínka, Kvapilovu, dvě větve Beskydské a
Příborskou; 7 jízd 1 899 m při 30 i 60 fyzikálních krocích/s,
nulový boční kontakt, odchylka nejvýše 0,52 m. Západní
nová vegetace, živý provoz, navazující mosty a další vnější
úseky zatím čekají. Vizuální a cílové výkonové QA není hotové,
hratelná větev zůstává stabilní.

### Etapa 14 / první západní vegetace a provoz
Generátor populací nyní čte obdélník z manifestu a pro západ
stejné sloučené zdroje world.js/outer.js jako raster cest.
Při výběru se drží odstup i od zatím neověřené železnice.
Z 128 vstupních vzorků vegetace vybráno 89 (30% redukce,
max. 2 na 48m buňku), 59 skutečných pěších tras o 5 244 m,
jeden oddělený automobilový okruh 366 m. Dva další kandidáty
vyřadila voda, jeden další sdílený okruh (213 m) je zadržen
mimo provoz po živém testu, který odhalil vzájemné blokování
a kontakty. Povolený okruh není umělou spojkou ani pěší trasou.
Západní rozpočet 2 auta/9 chodců, úsporný 1/5; jižní 6/9
a původní 14/13 nezměněny. Registry tras nyní podporují
samostatná rozšíření; při odebrání jednoho zůstávají indexy
a NPC druhého i starého města stabilní.
`tools/test_west_population.gd` v živé scéně ověřil 89 kmenů,
366 m NPC okruh, 179 fyzikálních průsečíků bez stromu či
budovy, všech 59 pěších tras s otočením na konci, normální
a úsporné limity a bezpečné odebrání obou rozšíření.
`tools/test_west_live_drives.gd` ověřil 246 m s dvěma aktivními
NPC při 30 i 60Hz, nulový kontakt; největší odchylka na ohybu
2,35 m, tedy ještě místo k vyladění. Jižní živé průjezdy 738 m
v obou režimech zůstaly bez kontaktů; sedm západních
propojení 1 899 m rovněž zůstalo průjezdných. Vývoj pokračuje,
nejde o hotovou simulaci skutečného provozu nebo detaily
všech mostů a železnice.

### Etapa 14 / třetí výřez se dvěma sousedními hranami
Zdrojový obdélník [-984,1566,40,2334], dalších 0,786432 km²,
celkový souvislý nepravidelný terén 26,935296 km². Vedle hrany
původního města připojen celý jižní okraj k west14. Nový
`tools/adjacent_patch.py` nemění starší data a respektuje oba
manifesty. Východní hrana 385 shodných výšek, jižní hrana 513,
112 vnitřních společných hran. Původní 10m vzorky interpolované
na 2m. Maximální korekce na staré hraně 0,141 m, jižní soused
korekce 0. Silniční/pěší analytický rastr v překryvu se starým
městem 6 139/6 144 pixelů shodných, max. 1 krok kanálu;
překryv se západním sousedem 8 191/8 192, nový výřez při obou
výpočtech identický. Masky: 10 silničních průřezů proti starému
městu; 13 silničních, 5 pěších a 4 vodních proti západnímu bloku.
Nejde o tvrzení, že byly všechny průřezy projeté.
Barevná 2m hrana proti starému městu přesná, proti západnímu
sousedovi 511/512 pixelů; u jediného společného rohu jsou
původní barevné středy různé (max. 29/255 v modrém kanálu),
ponechána priorita původní hranice, žádná skrytá změna starších
textur. Výšky jsou na obou hranách shodné. 
Registry města ověřují sousední manifesty i skutečné vzorky
a otevírají pouze platné spoje. Sdílené okraje sousedních
rozšíření mají nyní stejné středové normály i plné 2m okraje
v levné 8m síti; kolizní síť se při obnově normál nemění.
`tools/test_city_westnorth_patch.gd` ověřil 513 společných
vzdálených a 520 detailních výšek/normál, 24 fyzikálních
paprsků na obou stranách jižní hrany s nulovou odchylkou,
mapu M→X, skutečný rozjezd a pěší přechod 17. listopadu tam
i zpět. Při odebrání jednoho souseda zůstane druhý připojený
ke starému městu a neplatný okraj se uzavře. 

`tools/mixed_patch_buildings.py` kombinuje 157 vnějších a 18
vnitřních mapových identifikátorů; souřadnice vnitřní mapy
zachovány na 1 cm (zdrojová přesnost, nikoli nová geodetická
certifikace). Aktivních 163 zástupných objektů včetně 14 BU,
2 vnější zdrojové reprezentace zadrženy kvůli kolizi s vnitřním
mapovým vlastníkem, 10 dalších zdrojových holds na hranici či
stávajícím vlastnictví. Celkem 25 skupin, 3 223 trojúhelníků;
163 střech a 163 exponovaných stěn fyzikálně ověřeno,
max. odchylka výšky 0,000052 m. Pěší/automobilový pohyb
zastavila skutečná kolize. 835 zástupných objemů v nových
blocích celkem, původních 886 detailních modelů zachováno.
`tools/test_westnorth_routes.gd` ověřil 12 jízd po 7 zdrojových
komunikacích (17. listopadu, Raisova, Kollárova, jednosměrné
větve Beskydské), 3 495 m při skutečné fyzice 30/60 Hz bez
bočního kontaktu, max. odchylka 0,614 m. Směry jednosměrek
zachovány. Poslední blok zatím bez nové vegetace a NPC;
vizuál a cílové FPS ve Windows neověřeny.

### Etapa 14 / první spojitý automobilový okruh přes dva výřezy
V novém bloku bylo 73 zdrojových vzorků stromů z outer.js a
world.js; 59 prošlo odstupem od cest, budov a dosud neověřené
železnice, 51 vybráno po 30% redukci. 68 skutečných pěších
cest, 5 549 m vzorků. Samostatný obdélník měl 404 směrových
silničních segmentů, ale žádný uzavřený bezpečný okruh.
Místo umělé otočky `tools/corridor_life.py` propojil dvě
ověřené sousední plochy: 914 směrových segmentů, vybrán
908m okruh z existujících zdrojových řad ulice 17. listopadu
(164328380 a 27562763). Okruh přechází společnou hranici
dvakrát, respektuje existující povrchy, budovy, stromy,
železnici a odstup od aktivního západního okruhu. 
Manifest váže přesné SHA výšek, povrchů, zástavby i populací
obou bloků; loader kontroluje souvislý obdélník i skutečnou
výšku každého vzorku v příslušném výřezu. Při výpadku
západního souseda se odstraní i závislá populace, východní
napojení a starší hra zůstávají. `tools/test_corridor_life.py`
ověřil byte-identickou reprodukci a skutečné zdrojové třídy.
`tools/test_westnorth_population.gd` ověřil 51 kmenových
kolizí, všech 68 otočení chodců, celý 908m pohyb NPC přes
oba výřezy, 400 skutečných kontrol objemu bez zásahu
budovy či stromu, normální a úsporný rozpočet. Skutečný
hráčův průjezd 496 m přes společnou hranu při 30 i 60 Hz
bez kontaktů s NPC, max. odchylka 0,531 m. 
Původní a ostatní rozšiřující populace, ovládání, mapa,
skok, arkáda, 57 mostních průsečíků a kontrola hlavní scény
prošly. Některé ukončovací testy dál hlásí únik objektů,
nejde o změřený únik při hraní. Hratelná větev zůstává
stabilní, grafické a Windows výkonové QA ještě nebylo provedeno.

### Etapa 14 / Stará Riviera
Čtvrtý výřez [1576, 3102, 2600, 3870] zdrojových metrů,
nově pokryto 27,721728 km². Přesná 513bodová výšková
severní hrana, 112 vnitřních sdílených hran 64 dlaždic.
Překryv rastrového povrchu 8 184/8 192 texelů přesných,
maximální kanálová odchylka 1/255; 512 hraničních texelů
barvy přesných. Sedm silničních a tři vodní průřezy párově
shodné, deset z dvanácti pěších párových průřezů; dva
nespárované se neprohlašují za průchozí trasy.
276 prostorových náhrad z 292 kandidátů, 16 přesahů mimo
výřez. 276 střech a 276 bočních kolizních paprsků, fyzické
zastavení hráče i auta u stěny. Osm průjezdů / 1 512 m
po Stará Riviera, 28. října, Říční a Jamnická odehráno
při 30 i 60 Hz bez bočních kontaktů. M → C je nový start.
Byte-identická regenerace 69 souborů terénu i obou souborů
objemů. Původní detailní modely zůstaly zachované.
Audit železnice `tools/riviera_rail_audit.py` identifikoval
680,74 m zdrojové osy (263 m starý, 418 m nový výřez);
samostatně označil spojovací řady, vodní a silniční masky.
Výšky jsou výšky terénu, nikoli zaměřená niveleta kolejí.
Mosty, přejezdy, bezpečné vedení skutečné trati a ověření
provozu jsou samostatná další práce; žádný nový vlakový
provoz v této revizi. Grafické QA a FPS ve Windows neověřeny.

### Etapa 14 / Riviéra, vegetace a pěší pohyb
303 skutečných zdrojových stromových vzorků, 262 po kontrole
odstupů, 212 po redukci hustoty. Nejvýše 3 ve 48m buňce.
41 pěších tras a 4 774 vzorků respektuje skutečné zdrojové
třídy, přístup, odstup zástavby, stromů a neověřené železnice.
192 směrových silničních segmentů bez bezpečného uzavřeného
okruhu; nulový lokální rozpočet NPC aut je záměrný, nikoli
chybějící soubor. Loader bezpečně přijímá SHA-256 prázdného
souboru, současně odmítá chybějící soubor.
212 kmenových průsečíků, 812 objemových kontrol pěších tras,
41 otočení a skutečný průběžný pohyb, max. 9 chodců / 5 v
úsporném režimu. Při odstranění Riviéry zůstávají všechny
ostatní populace nedotčené. Projekční vizuál neověřen.

### Etapa 14 / Riviéra, první železniční vizuál
Zdrojové řady 83 a 1: čtyři samostatné suché části,
979,743 m, 984 vzorků. Osa přesně odpovídá zdrojovým
úsečkám, bez rekonstrukce chybějících spojů. Vizuální
pás je položen 0,13 m nad terénem, není zaměřenou
niveletou a nemá nový kolizní objekt. Dvanáct síťových
skupin, 3 920 trojúhelníků, stávající shader kolejí.
1 960 skutečných fyzikálních průsečíků s podkladovým
terénem potvrdilo rozdíl 0,1290–0,1303 m. Vyloučeny
silnice, cesty, voda, blízké stromy a zastavěné plochy.
Křížení a mosty zůstávají zadržené, průjezd nového vlaku
není povolen. Stávající `service.fm` a vlak Frýdek-Místek–
Dobrá beze změny. Šedá linka na mapě je odlišena od
žluté provozní trasy. Odstranění Riviéry vypne i pásy;
vizuál rendereru a Windows výkon stále neověřeny.

### Etapa 14 / Nová Skotňa a Pod Hůrkama
Zdrojový obdélník [2600, 3102, 3624, 3870] připojený
severní hranou k původnímu městu a západní k Riviéře.
Celkem 28,508160 km², 64 dalších dlaždic, 112 vnitřních
hran, 513 + 385 přesných hraničních výšek. V obou
překryvech silničního atlasu 8 192/8 192 a 6 144/6 144
pixelů shodných. Západní hranou 7 silničních, 3 pěší a
1 vodní průřez spárované. Severní 3 silniční průřezy.
Jeden společný rohový barevný texel se liší max. o 4/255;
geometrie a normály přesně shodné. 385 vzdálených a 392
detailních sdílených normál, 48 skutečných kolizních
průsečíků s nulovou chybou a nezávislé odpojení obou
výřezů, max. 6 rezidentních dlaždic při testu.
144 zástupných objektů z 153 kandidátů, 9 přesahů
zadrženo; 144 střešních a 144 stěnových průsečíků, pěší
i auto fyzicky zastaveny u skutečné generované stěny.
M → V je Nová Skotňa; čtyři skutečné ulice a pět
zdrojových řad, 9 jízd 2 208 m při 30 i 60 Hz bez boční
kolize, max. odchylka 0,653 m, jednosměrka zachována.
Reprodukováno 69 souborů terénu a obě zástavby byte po
bytu. Původní koleje a služba vlaku neovlivněny. Nový
výřez zatím bez lokální populace; grafické QA a cílové FPS
neověřeno.

### Etapa 14 / Riviéra – Nová Skotňa: společný okruh
105 zdrojových stromů, 91 po odstupu, 73 po redukci,
4 pěší trasy (485 vzorků), lokální 132 směrových segmentů
bez uzavřeného okruhu. Dvě sousední oblasti poskytují
335 segmentů, z nichž jeden skutečný okruh délky 1 066 m
využívá 5 zdrojových řad: 38072237, 258027264, 38072236,
38072234 a 9623289. Výšky, skutečné povrchy, vodní masky,
budovy, stromy, neověřená železnice a odstup od dalších
okruhů zkontrolovány. Hashy obou balíčků výšek/povrchů/
budov/populace ověřuje loader; bez souseda se okruh vypne.
Rozpočet aut (2/1) platí pro oba výřezy, pěší rozpočet
zůstává lokální (9/5). 73 fyzikálních průsečíků kmenů;
1 066,107 m pohyb NPC ověřený 480 kontrolami objemu,
bez zásahu budovy či stromu; skutečná změna zóny, čtyři
otočení chodců, fungující spawn na obou stranách.
496 m hráčovy cesty s aktivním provozem při 30/60 Hz
bez kontaktů (max. odchylka 0,625 m). Žádný nový jízdní
řád ani úplná simulace předností. Grafické QA neověřeno.

### Etapa 14 / měření CPU a čistý import
Na 496m průjezdu přes Riviéru a Novou Skotňu, běh
Godot 4.8 headless s 60 fyzikálními kroky/s, 4 620 vzorků
v každém režimu. Čas zahrnuje volání streamingu, vlaku,
lokálního obyvatelstva a pohybu, nikoli čekání na
fyzikální snímek, grafické vykreslování nebo jiné smyčky.
Běžný režim p50 0,750 ms, p95 1,098 ms, p99 1,474 ms,
maximum 18,595 ms; úsporný p50 0,737 ms, p95 1,068 ms,
p99 1,686 ms, maximum 15,430 ms. Oba bez kontaktu NPC;
2/1 auto, max. 9 aktivních terénních skupin, 7 zástaveb,
2 stromové skupiny. Jde o jeden běh na režim v cloudovém
prostředí, rozdíl nelze považovat za stabilní zrychlení.
Test: `godot --headless --fixed-fps 60 --script tools/test_reast_live_drives.gd -- --physics-hz=60 --profile-headless`
(přidej `--economy` pro úsporný režim).
Čistý ZIP zdrojového projektu před přidáním profilovacího
testu (commit db1b72a) sestaven z 3 314 souborů přesně
shodných s Gitovými objekty; CRC a extrakce prošly, žádný
zakázaný název Windows, žádné EXE/DLL, case konflikty
ani chybějící soubory. Čistý import v Godot 4.8 bez chyby,
`--check` v čerstvém projektu úspěšný. Neověřuje to
skutečný import na Windows ani věrnost grafického renderu.

### Etapa 14 / jižní střední mezera
Zdrojový obdélník [3624, 3102, 4648, 3870] připojen
severní hranou k původnímu městu, západní k Nové Skotni.
Celkem 29,294592 km². 64 dlaždic, 112 vnitřních hran,
513 + 385 přesných hraničních výšek. Původní překryv
8 191/8 192 texelů přesných, max. 1/255; u souseda
6 144/6 144 shodných. Západní 3 párové silniční průřezy
(4 nové, jeden zatím nespárovaný), 1 vodní; severní
4 staré/5 nové silniční průřezy, párová shoda po rozdělení.
3 vodní a 4 pěší průřezy na severní hraně. Jeden rohový
barevný texel max. 12/255, geometrie i normály přesně
shodné. 385 vzdálených, 392 detailních normál, 48
skutečných průsečíků bez výškové chyby při obou směrech
odpojení. 13 jednoduchých zdrojových objemů, všechny
uvnitř plochy, 13 střešních a 13 stěnových fyzikálních
průsečíků + fyzický náraz postavy i auta do skutečné
generované stěny. M → B na silnici zdrojové řady
282499049; další souběžné řady 728022430 a 728022431.
Čtyři kontrolní průjezdy, 1 661 m při 30/60 Hz bez
bočního kontaktu, hlavní souběžné komunikace ověřeny
pouze ve zdrojovém směru (nejde o určení právního režimu
nejasně označené řady). Byte-identický terén a objemy.
Větší část oblasti je nezastavěná. Zatím bez nové
populace, vegetace a ověřených dalších mostních nájezdů.

### Etapa 14 / jižní střed: vegetace a místní okruh
369 zdrojových stromových vzorků, 324 po kontrole
odstupů, 258 po redukci hustoty. Osm pěších cest
(1 920 vzorků), 121 směrových silničních segmentů.
Jeden 677m okruh z řad 282499049, 432646092, 1284575456;
druhá překrývající se varianta zůstává zadržena.
258 fyzikálních průsečíků kmenů, 304 objemových kontrol
NPC (677,156 m pohybu, žádný zásah stavby/stromu), osm
otočení chodců, max. 2/1 auta a 9/5 chodců. Živý 496m
průjezd hráče v obou režimech 30/60 Hz bez kontaktu,
max. odchylka 1,233 m, po přidání vegetace opakováno
také 1 661 m silničních jízd bez bočního kontaktu.
Zdrojový populační balíček byte-identicky reprodukován;
neověřené mosty a jízdní řády nejsou doplněny.

### Etapa 14 / půlšířkový jižní spoj
Nový výřez [4648, 3102, 5160, 3870] vede napříč dosud
chybějící 512m mezerou mezi jižním středem a prvním
jihovýchodním výřezem. Jižní pás od x=466 do 5074
herních metrů je souvislý (4 608 × 768 m), celkem
29,687808 km² výškového terénu. Rozšíření generátoru
ověřuje několik společných hran bez přepsání dříve
ověřených. U legacy jižního balíčku je zapojení povrchu
povoleno jen pokud sloučení vnitřních mapových dat
nezmění jeho rastrový okraj. 32 dlaždic, 52 vnitřních
hran, 257 + 385 + 385 přesných hraničních výšek.
Severní maska 4 095/4 096 a západní 6 143/6 144
přesných texelů (max.1/255), východní 6 144/6 144.
Obě sousední barevné hrany 384/384 přesně. Západní
4 silniční, 3 pěší z 4 a 2 vodní průřezy, východní
4 silniční, severní 1 silniční maska, 1 pěší a 2 vodní.
Neověřená nezpevněná cesta se nevydává za vozovku.
43 zástupných objektů z 44 kandidátů, jeden přesah
zadržen, 43 střešních a 43 stěnových průsečíků plus
fyzický náraz postavy i vozu do exteriéru. 770 sdílených
vzdálených a 784 detailních normál, 60 přesných
kolizních paprsků, tři nezávislé scénáře odpojení.
Zdrojová cesta 233241870 na severní hraně prošla
pěším průchodem tam i zpět. Západní zdrojová silnice
233244916 a východní 233241925: 4 jízdy / 1 080 m
při 30 i 60 Hz bez bočního kontaktu, max. odchylka
0,919 m. M → N je start na druhé uvedené komunikaci.
37 souborů terénu/povrchu a obě JSON zástavby
byte-identicky reprodukovány, předchozí dvouhranný
výřez stále reprodukovatelný. Nové místní NPC čekají.

### Etapa 14 / jižní spoj: život v úzkém výřezu
209 zdrojových stromů, 181 po kontrole odstupů a
146 vybraných, nejvýš 3 v 48m buňce. 5 pěších cest
873 vzorků. Z 50 směrových silničních segmentů vybrán
jeden lokální 419m okruh z řad 282499004, 292654079,
292654077, 292654071 a 1250758920. Jeden kandidát
je zadržen kvůli konfliktu s půdorysem. Zdrojový
balíček byte-identicky reprodukován. 146 kmenových
průsečíků, 199 kontrol objemu NPC, skutečný pohyb
419,131 m bez kontaktu budovy/stromu, pět otočení
chodců. Živý 396m průjezd hráče při 30 i 60 Hz s 2 NPC
auty bez jejich kontaktu; max. odchylka 1,479 m.
Rozpočet 2/1 aut a 9/5 chodců, nezávislé odpojení
zachovává sousední populační zóny. Vizuální a Windows
výkonová kontrola nadále zbývá.

### Etapa 14 / cestující ve vlaku a zvuk Regionovy
Ověřena celá existující služba Frýdek-Místek–Dobrá
a zpět v hlavní scéně, skutečné volání train.tick,
lokálního obyvatelstva, streamingu, cesty kamery a
zvuku při pravidelném fyzikálním kroku 1/60 s.
Obě délky 5 282,3445 m, dohromady 10 564,689 m.
Simulovaný čas 311,13 s tam (počáteční čekání 4 s),
332,28 s zpět (čekání 25 s), nejvyšší rychlost 79,992
km/h. Nejde o ověřený skutečný jízdní řád. 643 kontrol
kamery a poloh vozů podél celé trasy; nástup z mapy,
zamítnutí výstupu za jízdy, bezpečné vystoupení a
stání na podlaze obou nástupišť, zpáteční nástup.
Služba ani její osa `service.fm` nezměněny.
Tři další původní procedurální efekty: vnitřní ruch
vlaku (2s smyčka), dveře (0,62s) a zastavovací
brzdění (0,85s), celkem 15 efektů. Ve vlaku tlumený
vnější vítr a železnice; mimo vůz se interiér ztiší.
4 dveřní a 2 brzdové události při celém testu,
bez opakování brzdového efektu v zastavení. Test
PCM, smyček, dynamiky hlasitosti, poloh, pause/mute,
poslech skutečného mixu a GPU/Windows stále neověřeny.

### Etapa 14 / Selská a Ondrášova, další západní výřez
Obdélník [-984, 798, 40, 1566], východní hranou k
původnímu městu, jižní k západnímu severnímu výřezu.
Celkem 30,474240 km² terénu. 64 dlaždic a 112 vnitřních
hran, 385 + 513 přesných hraničních výšek. Východní
baked korekce max0,6703 m s přechodem 40 m; společná
jižní hrana bez korekce. Východní maska 6 141/6 144
přesných pixelů, max1/255, 6 silničních, 2 pěší a
2 vodní spárované průřezy. U souseda 8 192/8 192
přesně, 4 silniční, 2 ze 3 pěších a 1 vodní průřez,
511/512 barevných pixelů, jeden rohový rozdíl 1/255.
513 vzdálených a 520 detailních normál, 24 skutečných
kolizních paprsků přes sousední hranu bez výškové chyby;
ověřeno odstranění obou sousedů a pěší cesta po Ondrášově.
374 vnějších a 8 vnitřních kandidátů, 369 uložených
rekordů včetně 7 vnitřních BU v cm, 13 zdrojových holdů
+ 2 vnější překryvné náhrady zadržené runtime, 367
aktivních dočasných objektů. 367 střešních a 367 stěnových
průsečíků i skutečné zastavení pěší postavy a auta.
M → J na Selskou. Dvě komunikace ze skutečných vnitřních
zdrojových řad 27610506, 30000347, 30000344: 8 jízd
po čtyřech úsecích / 1 772 m při 30 i 60 Hz bez
bočního kontaktu. 69 terénních/povrchových a oba
geometrické soubory byte-identicky reprodukovány.
Neověřená vizuální QA, nová místní populace čeká.

### Etapa 14 / západ, vegetace a pěší trasy
29 zdrojových kandidátů stromů, 17 po kontrole odstupů
a všech 17 vybraných; max. 2 na 48m buňku. 28 skutečných
pěších cest, 3 441 vzorků. Lokální 232 směrových
silničních segmentů a zkouška společného grafu 639
segmentů s jižním sousedem neposkytly bezpečný uzavřený
okruh. Nevkládá se umělá otočka. 17 skutečných kmenových
průsečíků, 583 objemových kontrol pěších tras, skutečný
pohyb a 28 otočení, nejvýš 9/5 chodců, žádný nový místní
okruh aut. Ostatní zdrojová doprava se nemění. Byte
reprodukovatelný zdrojový balíček.

### Etapa 14 / omezená paměť detailního terénu
Zaveden LRU nejvýše 12 neměnných detailních 2m sítí
na aktivní výřez. Data fyzikální výšky se nadále
ověřují při každém načtení; žádný nový přístup mimo
datový zdroj. Kolizní tělesa nadále maximálně 9 na
výřez. Při změně společné hrany se její odvozené
normály a cache invalidují; při deaktivaci výřezu
cache odstraněna. Test porovnává přesně shodné vrcholy,
normály a indexy s čerstvě vytvořenou sítí.
Studené sestavení detailní sítě nyní používá přímo
indexovaný mřížkový algoritmus místo slovníku a alokací
malých polí. 480 terénních sítí všech 8 výřezů,
1 528 800 vrcholů, 2 949 120 trojúhelníků: všechny
vrcholy, normály, UV a indexy přesně shodné s původním.
Opakovaný pohyb mezi třemi sousedními dlaždicemi na
Selské, 48 změn polohy, dvě měření každého režimu bez
souběžných testů. Původní algoritmus bez cache 150
sestavení, průměr 17,227 a 16,417 ms, p95 21,502
a 23,943 ms. Hustá mřížka bez cache: 7,536 a
6,694 ms, p95 10,855 a 8,951 ms; s cache 132 zásahů
a 18 sestavení: 1,721 a 1,779 ms, p95 6,816
a 5,916 ms. Maxima původní 50,510/46,655 ms,
studené husté 28,264/25,239 ms, s cache
20,788/21,324 ms. Jde o čas volání načítání terénu
při opakovaném pohybu bez grafického vykreslování,
nikoli záruku FPS ani univerzální zrychlení. Studené
přeskoky a kompletní render stále vyžadují QA.
Testy: `godot --headless --fixed-fps 60 --script tools/test_patch_detail_cache.gd`
a `godot --headless --script tools/test_dense_patch_equivalence.gd`.
Čistý ZIP před touto změnou (9a415ed): 3 529 souborů
všech přesně shodných s Gitovými objekty, CRC ověřeno,
žádná EXE/DLL ani neplatný název pro Windows. Čerstvá
extrakce, import a test hlavní scény úspěšné.

### Etapa 14 / rozložení studeného načítání
Při běžném pohybu je možné vyrobit jednu detailní síť
dopředu, jen pokud v daném kroku neprobíhá prioritní
přesun. Předstih 48 m, jedna síť globálně za krok,
stále nejvýš 12 v cache každého výřezu. Fyzika,
kolizní tělesa a skutečná poloha hráče se dopředu
nevytvářejí. Při skoku polohy se přednačítání
vynechá. Stejná diagnostická cesta 479 kroků po 2 m
a sedm aktivací dlaždic. Bez přednačtení nejvyšší
čas aktivace 7,782 / 6,478 ms; s přednačtením
1,367 / 1,496 ms a 18 předem připravených sítí.
Maximum libovolného měřeného kroku 2,327 / 2,221 ms,
celkem průměr 0,089 / 0,090 ms oproti 0,082 /
0,079 bez přednačtení. Přesná stejná data, žádné
kolize dopředu, limit cache i rezidentů dodržen.
Samostatný skutečný 496m průjezd s NPC, 4 620 vzorků
callback CPU: bez přednačtení p95 1,176 ms, p99
2,101 ms, max12,862 ms; s přednačtením p95 1,238 ms,
p99 2,941 ms, max10,608 ms, 12 sítí připraveno.
Oba bez kontaktu NPC. Je to kompromis: vyšší běžná
režie za menší pozorovanou špičku, jeden běh.
Nejde o vykreslovací FPS ani o záruku na Windows.
Test: `godot --headless --fixed-fps 60 --script tools/test_patch_prefetch.gd`.

### Etapa 14 / J. Šlosara, Ostravská a Křižíkova
Zdrojový obdélník [-984, 30, 40, 798] připojený
východní hranou k původnímu městu, jižní k Selské.
Celková plocha 31,260672 km², 64 dlaždic, 112
vnitřních hran, 385 + 513 přesných hraničních výšek.
Východní korekce max0,4448 m s přechodem 40 m,
sousední hrana bez korekce. Východní maska 6 143/6 144,
jižní 8 191/8 192 texelů přesných, max.1/255.
Východní 7 silničních a 1 vodní průřez, jižní
8 silničních, 6 pěších a 1 vodní průřez. Jižní
barevná hrana 511/512, jediný sdílený rohový texel
max5/255 rozdíl. Normály 513 vzdálených a 520
detailních, 24 fyzikálních průsečíků přes sousední
hranu přesně a oba scénáře odpojení; pěší průchod
po J. Šlosara tam i zpět. 641 vnějších a 7 vnitřních
kandidátů; 636 uložených, 12 source holdů a 8 dalších
runtime překryvů zadrženo. 628 aktivních mapových
objemů, 7 přesnějších BU půdorysů, 11 398 trojúhelníků;
628 střešních, 627 vystavených bočních paprsků a
u OB.266901482 ověřeno celé společné obvodové sousedství
s navazujícími objemy (nemá volnou vnější stěnu).
Skutečný náraz postavy i automobilu do generované
stěny. M → L na J. Šlosara. 14 jízd po 7 zdrojových
řadách vnějších/vnitřních map (Ostravská, Do polí,
J. Šlosara, Krátká, Na drahách, bezejmenná spojka,
Křižíkova), 3 112 m při 30 i 60 Hz bez bočního
kontaktu. Byte-identické terénní a oba geometrické
soubory. Zatím bez nové místní populace a vizuálního QA.

### Etapa 14 / J. Šlosara, doprava a oprava ostrého kandidáta
78 zdrojových stromů, 53 po odstupu, 52 vybraných;
16 pěších tras (3 094 vzorků). V prvním návrhu 4
okruhy / 2 405 m, ale praktická jízda na čtvrtém
okruhu odhalila odchylku 2,8 m v ostrém oblouku,
ačkoli kinematické NPC nekolidovalo. Nepovažuje se
za ověřený okruh. Parametr generátoru `--min-turn-radius
1.5` pro tento hustý výřez zadrží čtyři extrémně
ostré kandidáty (min. lokální poloměry 0,404–0,894 m);
nejde o zaručený poloměr otáčení skutečného auta.
Znovu vybrána vzájemně oddělená trojice 635+507+473 m
(1 615 m), jeden překrývající se kandidát stále hold.
52 skutečných kmenových průsečíků a 876 objemových
kontrol NPC, celý pohyb 1 615,343 m bez zásahu
budovy/stromu, 16 otočení chodců, max. 6/3 auta a
9/5 chodců. Po opravě kompletní hráčovy jízdy
1 603 m v každém režimu 30/60 Hz se skutečným provozem,
bez kontaktu, max. odchylka 1,192 m. Opakované
silniční kontroly 3 112 m při 30/60 Hz bez boční
kolize. Byte-identická reprodukce posledního balíčku.
Grafické QA/Windows FPS nadále neověřeny.

### Etapa 14 / Pod Šimlem a Křižíkova, severozápad
Obdélník [-984, -738, 40, 30], východní hranou k
původnímu městu, jižní k J. Šlosara. Západní pás nyní
souvislý 1 024 × 3 840 m. Celkem 32,047104 km² terénu.
64 dlaždic, 112 vnitřních hran, 385 + 513 přesných
hraničních výšek. Východní korekce max0,1183 m,
společná jižní bez korekce. Východní maska
6 143/6 144 přesných texelů a jižní 8 192/8 192.
Východní 3 silniční, 1 vodní průřez, jižní 8 silničních,
3 pěší a 2 vodní průřezy, všechny párově shodné.
Jižní barevná hrana 512/512 přesně; 513 vzdálených
a 520 detailních normál, 24 přesných kolizních paprsků,
max. 9 aktivních dlaždic v testu. Obě deaktivace
nezávislé a pěší průchod po Křižíkově tam i zpět.
192 vnějších a 1 vnitřní kandidát, 179 uložených,
14 source holdů, 4 další překryvné runtime holdy;
175 aktivních objemů (3 112 trojúhelníků), 175
střešních a 175 bočních fyzikálních průsečíků
a skutečná kolize postavy/auta na vhodném přístupu.
M → K na zdrojové Křižíkově 182523881, také Pod
Šimlem 91760984, 4 jízdy / 898 m při 30/60 Hz
bez bočního kontaktu. Byte-identické zdrojové
terénní a geometrické soubory. Nové místní NPC čekají.

### Etapa 14 / severozápadní populace
188 zdrojových stromů, 173 po kontrole odstupů a
131 vybraných, nejvýš 3 v 48m buňce. 3 pěší cesty,
339 vzorků. Lokální 123 a společný graf 606 směrových
segmentů neposkytl bezpečný uzavřený okruh; zachováno
bez nového místního automobilového provozu. Kritérium
extrémně ostrých oblouků použito i při zkoušce společného
okruhu. 131 fyzikálních průsečíků kmenů, 58 ověřených
objemových vzorků chodců, 3 skutečná otočení a pohyb.
Max. 9/5 chodců, starší populace beze změny. Zdrojový
balíček byte-identický, opakované 898m silniční testy
po vegetaci a severozápadní pěší napojení ověřeny.

### Etapa 14 / Dobrá-Vrchy, východní výřez
Obdélník [6440, 798, 7464, 1566], západní hranou
k původnímu městu; celkem 32,833536 km². Rozšířené
celkové mapové měřítko pro obě strany města. 64
dlaždic, 112 vnitřních hran, 385 přesných hraničních
výšek, korekce max0,00005 m. 6 142/6 144 přesných
texelů překryvu, max1/255; jeden ověřený silniční
průřez, žádný nový párový pěší/vodní průřez.
24 skutečných kolizních paprsků přes západní hranu
bez výškové chyby, max. 6 rezidentů; ověřené bezpečné
odpojení i přepočet mapy. Pěší průchod po zdrojové
obslužné komunikaci 303497953 tam a zpět; povrch
v mapových datech není uveden, netvrdí se asfalt.
42 aktivních zástupných objemů z 44 půdorysů,
2 přesahy hold; 42 střešních a 42 bočních průsečíků
a skutečná kolize postavy/automobilu s budovou.
M → O na Dobrá - Vrchy (39370218). Ověřeno
osm průjezdů / 3 484 m při 30 i 60 Hz na čtyřech
zdrojových komunikacích (303497953, 39370218,
41571959, 434825120), bez bočních kontaktů.
69 + 2 souborů byte-identicky reprodukováno.
Nová místní populace zatím čeká, neověřené detaily
budov a grafické QA zůstávají.

### Etapa 14 / Dobrá-Vrchy, vegetace bez vymyšlených tras
612 stromových vzorků, 571 po kontrole odstupů,
428 vybraných, nejvýš 3 v 48m buňce. 428 skutečných
kmenových fyzikálních průsečíků, max. 12 rezidentních
stromových skupin. Zdroj 96 směrových silničních
segmentů neposkytl bezpečný okruh, žádné vhodné
zdrojové pěší trasy uvnitř výřezu. Proto nulový
lokální rozpočet NPC aut i chodců; ostatní zóny
jsou nezávislé. Test čistě vegetační zóny a
prázdných datových souborů skutečně prošel.
Byte-identická regenerace; opakované 3 484m jízdní
testy po přidání vegetace při 30/60 Hz.

### Etapa 14 / Dobrá-Vrchy sever
Obdélník [6440, 30, 7464, 798] připojen západní
hranou k původnímu městu a jižní k východní Dobré.
Celkem 33,619968 km². 64 dlaždic, 112 vnitřních
hran, 385 + 513 přesných hraničních výšek. Východní
baked korekce max0,000035 m, společná jižní bez
korekce. Překryvy mapových masek 6 144/6 144
a 8 191/8 192 texelů přesných, max1/255; u
západní hrany 2 párové silniční průřezy, jižní
6 silničních a 2 vodní, pěší maska žádná.
Jižní barevná hrana 511/512 (jeden rohový
rozdíl 2/255), 513 vzdálených, 520 detailních
normál přesně a 24 kolizních paprsků bez chyby.
Pěší průchod po Dobrá-Vrchy mezi výřezy a
odpojení obou stran ověřeno. 59 zástupných
objemů z 64 kandidátů, 5 přesahů hold; 59
střešních a 59 stěnových paprsků plus fyzický
náraz postavy a automobilu. M → I na Dobré-Vrchách.
Dvanáct jízd po šesti úsecích: 39370218 dvě
hranice, 39524632, 39668078, 41571959 a 434825123
(3 656 m při 30 i 60 Hz). Nebyl přidán umělý
zpevněný povrch s neověřenou klasifikací. Všechny
terénní a oba soubory objemů byte-identické.
Populace: 180 z 258 zdrojových kandidátů, 221 po kontrole odstupů; 180 fyzikálních průsečíků kmenů, max. 12 skupin. Jedna zdrojová pěší trasa (152 vzorků), ověřený pohyb i otočení, nejvýše 3/2 chodců. Bez bezpečného uzavřeného automobilového okruhu (146 místních a 248 společných směrových segmentů). Po aktivaci zopakováno všech 12 jízd při 30 i 60 Hz bez bočních kontaktů, všechny související regresní testy a CHECK true.


### Etapa 14 / prostorový index půdorysů
Místo procházení všech párů obdélníků se používají 32m buňky
s původním přesným testem průsečíku a pořadím kandidátů.
Základní seznam vlastníků se čte jen jednou při vytvoření scény.
Test `tools/test_building_overlap_index.gd` porovnal 901 přesných
párů a 17 dotazů hraničních vlastníků s úplným průchodem, včetně
254 syntetických kandidátů na hranách a v záporných souřadnicích.
Shodují se všechny záznamy 2 582 objemů, zadržené kandidáty,
triangulace a SHA všech polí sítí s předchozím commitem 64f6aa5.
Tři opakování kontroly párů celkem 159/160 ms úplný průchod,
26/23 ms index v izolovaných bězích. Střídavé měření načtení
celé scény starý/nový/nový/starý: 5,675 / 5,203 / 4,806 / 5,664 s.
Nejde o vykreslovací FPS; výsledky platí pro tento headless běh.


### Etapa 14 / čitelnější interaktivní mapa
Mapový prostor má přesnou maximální výšku 246 px, oddělený
od názvů, kontrolovaných u všech 12 rozšíření. Klávesy M,
TAB, 1–9, 0 a písmena zachovány. Kliknutí na seznam nebo
značku využívá stejnou funkci jako klávesa, zablokovaný
výřez se nenabízí a nelze ho aktivovat ani klávesou.
Mapa dočasně uvolní kurzor a vrátí předchozí režim myši.
`tools/test_map_navigation.gd`: 24 nepřekrývajících se
obdélníků na každé straně, šířky skutečného fallback fontu,
28 kliknutí přes Godot root viewport na všech 12 rozšíření
a 16 starších startů, samostatné kliknutí na značku I,
vlak, drift, zavření, tab, pauza, zadržený neaktivní výřez.
Všechny testy 12 výřezů, skok, ovládání, zvuk, arkáda a
`CHECK true` prošly. Hardware myši a vykreslení není ověřeno.


### Etapa 14 / Místek – nádraží Dobrá, uzavření plošného rozšiřování
Nové zadání 30.12.2026: dokončit hlavní Místek a nádraží Dobrá,
propojit je průjezdnou silnicí a vlakem, poté nerozšiřovat mapu
a věnovat se zástavbě, provozu, vizuálu a herním systémům.
`tools/mistek_dobra_route.py` odvodil skutečné směrové cesty
z existujících mapových dat: Riegrova–Dobrá 6 953,673 m
a zpět 6 615,386 m; 66 a 61 zdrojových silničních řad.
`test_mistek_dobra_drives.gd`: 13 566 postupových metrů v každém
30/60Hz režimu, bez bočních kontaktů a koncová odchylka < 2,31 m.
Tyto dva běhy bez NPC. První diagnostika jízdy po střednici
s provozem skončila na 184 m před protijedoucím NPC; oddělená
pravostranná zkušební trasa odpovídá stávajícímu generátoru
provozu a při 60 Hz dojela 2 585 m, poté zablokování a čtyři
kontaktní kroky s NPC u (805, 834). Úplná jízda s provozem
ení ověřená; konkrétní křižovatka je cíl dopravní regrese.
Train service: 5 282,3445 m v každém směru, celkem
10 564,689 m; ověřené nastoupení, výstup na obou koncích,
zamítnutí výstupu během pohybu, stejná zdrojová trasa.
U Dobré fyzikální test původně zjistil blokaci pěší cesty
436173770 o bok nástupiště; doplněn krátký neutrální herní
přístup s rovným zakončením. Následně odhalen plný objem
přístřešku OB.321008766, doložené OSM `building=roof` (v1,
2015-01-08, https://api.openstreetmap.org/api/0.6/way/321008766.json).
Osm svislých trojúhelníků odstraněno, dvě střešní plochy
a všechny ostatní prvky stejné, včetně sousedního stavědla.
`tools/fix_dobra_canopy.py`, SHA a přesné indexy v `tools/dobra_canopy.json`.
Test skutečné fyziky 30/60 Hz potvrzuje opuštění auta,
průchod zdrojovou pěší cestou a přístupem až na kryté nástupiště,
paprsek do zachované střechy, nástup, výstup, návrat k autu
a opětovné nastoupení. Nejde o zaměřenou architekturu či
ověřený aktuální vizuál skutečného nádraží; přístup je herní.


### Etapa 14 / Místek centrum a zmrazení plochy
Náměstí Svobody doloženo OSM way 26582889 v25, 2026-02-12,
`place=square`, `surface=sett`; skutečný 65vrcholový polygon
4 537,71085 m² se promítá z WGS84 do stávajícího rozsahu.
Čistě zobrazovací kamenná plocha z přesně oříznutých 2m buněk,
2 515 trojúhelníků, plocha 4 537,70331 m², chyba výšky proti
terénu +65mm offset <0,000001m. Kolizní terén zůstává stejný.
M → U nebo klik spustí postavu na náměstí, auto na zdrojové
veřejné silnici U Staré pošty 26582894. Skutečná pěší cesta
333 m přes náměstí, Farní náměstí a původní chodníky,
nastoupení do auta a rozjezd 3,27 / 3,37 m při 60 / 30 Hz. Dvě přímé západní
pěší vazby 1476786115 a 48246464 mají lokální blokaci
u zástupné zástavby; nejsou deklarovány jako ověřeně průchozí.
Mapa M má 25 položek na každé straně, přístup k novému
pěšímu startu a jasné pojmenování Dobrá nádraží.
Celkový terén zůstává 33,619968 km². Podle zadání
z 15:06 se další plošné rozšiřování zastavuje.
Zbývá rozvoj kvality stávající zástavby (neověřené fasády),
bezpečný živý provoz u blokované křižovatky a pěší průchody,
zvuk, vlak/MHD, vizuál, herní systémy a výkonnostní QA.
Grafický render a FPS na Windows nejsou ověřeny.


### Etapa 16 / předvídání průjezdu hráče křižovatkou
Při živém průjezdu Místek–Dobrá zablokování u Slezské
(x805, z834, směrové řady 260209205, 487630490, 41602274).
Zaznamenané trajektorie odhalily protínající se příjezdy
NPC na původní trasu 193; NPC příliš pozdě reagovalo na
aktuální polohu hráče. `street_life.gd` nyní bere v úvahu
rychlost a orientaci jedoucího hráče, budoucí orientované
obrysy po skutečné trase NPC a časový překryv příjezdů.
Nejde o implementaci právních dopravních předpisů; stávající
fyzický obrys a konečný test překryvu se nemění.
`test_slezska_player_crossing.gd`: přesně zaznamenaná
zdrojová trasa NPC 193 a hráčova jízdní dráha. Starší
pravidlo 15/31 překryvových kroků při 30/60 Hz, nové
0/0, min. vzdálenost středů 7,15/7,14 m. Obecná
kolmá křižovatka: 16 rezervací, žádný překryv; stacionární,
souběžný a výškově oddělený případ nepřidává rezervace.
Úplná živá cesta při 60 Hz nyní projela původní blokaci
a dosáhla 5 320 m, další konflikt u (3473, 1218) s NPC
(zatím 5 kontaktních kroků). Není to doklad úplné
průjezdnosti. Další krok je rozklad druhého konfliktu
a bezpečné předvídání přednosti na obou stranách.
Testy základních křižovatek, vedlejšího pruhu, životního
cyklu, ovládání, audia a CHECK true prošly.


### Etapa 16 / výškový profil křižovatky a bezpečný pomalý průjezd
Druhý konflikt v (3473, 1218) na styku zdrojových řad
44394699, 1280622853, 161864961: přijíždějící vozidla
mají různou aktuální výšku, ale v křižovatce se profily
setkají. Predikce příjezdu hráče používá `road_height`
podél odhadované dráhy, skutečná výšková ochrana zůstává.
Diagnostický řidič předvídá protínající se orientované
obrysy po obou drahách, včas zpomalí, běžné vstupy hráče
ani ovládání auta se tím nemění (`tools/cautious_drive.gd`).
Přesně zachycený fyzikální scénář klesající křižovatky
prošel při 30 i 60 Hz bez kontaktu NPC, min. mezera středů
6,14 / 5,99 m. Úplný test Místek → Dobrá při 60 Hz s provozem
dokázal 6 952 postupových m, 6 935,29 skutečných m, 14 NPC,
0 bočních kontaktů, 0 NPC kontaktů, odchylka na konci 2,11 m.
Zůstává 30Hz blokace bez kontaktu po 5 758 m a 60Hz
blokace v obráceném směru po 804 m; průjezd celého města
s provozem není potvrzen. Další záznamy jsou v regresích.
Při průjezdu kolem stojícího hráče konzervativní obrys
odhalil některé falešné blokace. Nová pomalá výjimka
max. 1,2 m/s jen na téměř rovném povrchu a pouze pokud
celých dalších 8 m má střetově volný skutečný obrys
vozidel s 6cm přirážkou. Každý krok znovu kontroluje
obrys; neumožňuje průjezd skrz vozidlo. Dva konkrétní
zaznamenané případy (trasy 72 a 20) projedou bezpečně
4,0 m, třetí fyzicky obsazený případ zůstává stát.
Adaptivní vyhlazení jízdního pruhu s omezením offsetu
na ostrých obloucích je oddělený neaktivní pracovní
projekt, původní 60Hz ověřená trasa je byte-identická.

### Etapa 16 / MHD – první zdrojové podklady bez aktivace
Historická uživatelská GTFS data `fm-data/bus_data.js`
obsahují 6 linek, žádný GTFS shape. 302, 309 a 310 mají
všechny zastávky ve zmrazeném rozsahu; 306 má 25/31,
307 23/25, 320 18/20. Nenahrazujeme chybějící území.
`tools/bus_route_study.py` odvodil dva souvislé uzavřené
itineráře 309 (8 463,03 m) a 310 (8 677,01 m), dohromady
17 140,04 m; 17 193 ověřených vzorků v aktivním rozsahu
a 24 událostí zastávek v pořadí, maximální odchylka 10,32 m.
Zadrženy kvůli 60 + 45 vzorkům s odhadovaným poloměrem
pod 5 m; 302 zadržena bez uzavřené bezpečné směrové cesty.
Nejde o aktuální jízdní řád, GNSS trasu ani provozní linky.
`bus_model.gd` je port původní 12m herní předlohy,
transparentní skla/detail interiéru, dveře, kola a displeje.
Blízký LOD 2 340 trojúhelníků ve 12 materiálových plochách,
vzdálený LOD 1 116 v 9, fyzické rozměry ověřeny v polích
sítí. Zatím žádná nová autobusová služba ve scéně;
další krok: skutečná šířková a kolizní prověrka trasy
a plynulý provoz mezi zastávkami.


### Etapa 16 / první fyzická prověrka autobusových úseků
`bus_clearance_audit.py` porovnal odvozenou stopu a 12m
obrys proti původnímu silničnímu rastru. Vyhlazení 4,5 m
zlepšuje poloměry, ale zvyšuje počet vzorků obrysu mimo
masku z 928/966 na 1 385/1 371; trasy zůstávají zadrženy.
Maska není kolizní síť ani doklad aktuálního provozu.
`test_bus_leg_clearance.gd`: skutečný model a orientovaný
horní obrys 2,70 × 2,50 × 12,13 m proti skutečným kolizním
tělům světa, 1m vzorky. 309 Anenská → Krytý bazén 522,66 m;
309 Frýdlantská → Ostravská 498,83 m; 310 Ostravská →
Frýdlantská 500,21 m. Celkem 1 521,69 m, 1 525 dotazů,
0 kontaktů. Jde o geometrickou prověrku bez provozu,
ne o funkční celý autobusový spoj či nové plošné rozšíření.


### Etapa 16 / zkušební cestující MHD ve scéně
První aktivní pilot 309 Frýdlantská → Ostravská v rozsahu
stávající mapy: 499 m, M → Y. Samostatný binární výřez
`world/bus309_pilot.fm` (506 vzorků včetně přesahu pro
orientaci) je byte-identická část ověřené zdrojové smyčky,
SHA 0296cf24ef3163ad0aa107f6eeea21fe9b3e96d2bbe1b6fbd135ac0b5698b3.
Celé zatím zadržené linky se neaktivují. Pilotní bus má
12m obrys, NPC testuje jeho rozměry a budoucí příjezd
odlišně od osobního auta; autobus zároveň čeká před
obsazenou dráhou. Nástupní místo nesmí být obsazené.
Rychlost a zastavení probíhají spojitě po 1m vzorcích,
žádná teleportace během jízdy. M pauza, E výstup pouze
ve stání; u odjezdu lze znovu nastoupit od pravých dveří,
R ukončuje pilot a odstraňuje kolizi. Zkušební úsek
Anenská → Krytý bazén zůstává pozastavený kvůli živé
frontě u J. Opletala i přes čistou statickou geometrii.
Integrovaná zkouška skutečné `_physics_process` 30/60 Hz:
498,828 m oběma kroky, až 14 živých NPC, žádný překryv
ani blokace, bezpečné vystoupení, pauza, opětovný nástup
ve stání, odmítnutí výstupu během jízdy. 18 původních
procedurálních zvuků, přibyly bus engine, door a air brake;
7 smyček, 6 pozičních jednorázových zdrojů a UI.
PCM, kontinuální smyčka, routing, hlasitost a mute testovány,
skutečná slyšitelná kvalita a Windows render stále neověřeny.


### Etapa 16 / pilot: animované dveře a sedadlová kamera
Blízký model má pravý bok s reálně otevřenými průřezy v
třech pozicích dveří; šest křídel používá jedinou sdílenou
síť, podle původního herního modelu posuv každého .42 m
a vysunutí .12 m. Otevření .84 m, přesný návrat všech křídel.
Celkem 2 592 trojúhelníků v blízkém detailu (2 160 statických
+ 432 instancovaných dveřních), 24 materiálových ploch
včetně šesti křídel; vzdálený LOD 1 116/9 zůstává stejný.
Dveře se zavřou během posledních .65 s pobytu, otevřou
až po zastavení v cíli; E povoleno až při otevření.
V přepíná skutečně vnitřní kameru a vnější pohled.
30 i 60 Hz: plných 498,828 m v živém provozu s 14 NPC,
0 překryvů, 0 blokovaných kroků; klik/klávesa, nastoupení,
vnitřní kamera, zastávkové zvuky, animace, výstup a reset.
Model interiéru a animace jsou původní herní interpretace,
nikoli aktuální průzkum skutečného vozidla nebo ověřený renderer.


### Etapa 16 / pilot MHD oběma směry
Druhá zmrazená zdrojová část 310 Ostravská → Frýdlantská
(sample 501–1001 plus 3 vzorky na orientaci na každé straně),
507 vzorků, SHA 9b02b5c1d363c29dd418858fab4dfdafc743d979e732f04f9b115be86ce05d38.
M → Y na první straně mapy vybírá 309 Frýdlantská–Ostravská;
TAB na druhou stranu, Y vybírá zpáteční pilot 310.
Zdrojové trasy jsou samostatně ověřené úseky, nikoli
teleportující autobus, automatický oběh ani úplné linky.
Stejná fyzická karoserie se při záměrném přepnutí/resetu
využívá znovu, mění se označení a zdrojová dráha.
Skutečná jízda 309: 498,828 m při 30 i 60 Hz, 14 NPC,
0 překryvů, 0 blokovaných kroků. 310: 500,205 m při
30 i 60 Hz, 14 NPC, 0 překryvů, 0 blokovaných kroků.
V obou směrech ověřeny nástup, dveře, V interiér,
M pauza, zvuky, odmítnutí výstupu během jízdy, výstup na
konci a bezpečný reset. Žádné rozšíření plochy mapy.


### Etapa 17 / první místní úkoly a uložený postup
Dva ověřené pilotní úseky MHD se změnily na volitelné úkoly:
309 a 310 po 80 bodech, dokončení obou +40, celkem 200.
V hlavní scéně se sleduje skutečný spojitý postup od nástupu
po bezpečný výstup; neudělují se body při otevření mapy,
zrušení nebo opakování. F5 přepíná panel, mapa i arkáda ho
skrývají, potvrzovací zvuk pouze při nové odměně.
Lokální profil obsahuje známá ID splněných úkolů a verzi,
body se počítají z ID; dočasný soubor a záloha chrání před
přerušeným zápisem. Poškozený primární profil lze obnovit
z poslední platné zálohy. Headless testy bez explicitně
zadané testovací cesty nezapisují reálný profil.
Jednotkový test: předčasný výstup, skok vzdálenosti,
změna linky, opakování, uložení/načtení i poškozený soubor.
Integrovaná jízda oběma směry při 30 a 60 Hz: 80 → 200 bodů,
panel F5, M pauza, E výstup, reset a opětovné načtení.
Žádná změna rozlohy, žádný Windows/GPU render ani FPS.


### Etapa 17 / vlakové úkoly
Frýdek-Místek → Dobrá a Dobrá → Frýdek-Místek: 150 bodů
za každý dokončený směr, 100 za oba. Celkem 400 za vlak,
600 za všechny čtyři dopravní úkoly. Uložení prvních MHD
úkolů je nadále kompatibilní. Sledován celý skutečný
úsek 5 282,3445 m v každém směru, nikoli odjezd z mapy
nebo teleport mezerníkem; kredit až při výstupu v cíli.
Pro pokračování bez výstupu do opačného směru zůstává
starý úkol neodměněn; otevření mapy pozastaví simulaci.
Aktualizovaný jednotkový test pro smíšené profily a
integrované kontroly fyziky, výstupu a opětovného nástupu.


### Etapa 17 / nabídka pauzy a uložené nastavení
F10: nativní panel Godotu, zavření F10/Esc/tlačítkem.
Hlasitost 0–100 %, mute, úsporná kvalita, stíny, FPS a HUD
úkolů. Původní klávesy F2–F8 fungují a ukládají změny.
Nastavení má vlastní verzovaný profil se zálohou, oddělený
od úkolů; vadné typy a hlasitost mimo rozsah se odmítnou.
Při otevření se zastaví fyzika města včetně vlaku i MHD,
ztlumí/pauzne zvuk; zavření nad mapou nezruší pauzu mapy.
Rozložení [350,80,580,560] ve viewportu 1280×720, skutečné
klikání na ovládací prvky, reset výchozích hodnot, obnovení
jízdy, uložený profil i klávesové přepínače prošly.
Ukončení audio výslovně uvolňuje zdroje, test po 12 ukončovacích
snímcích bez dřívějšího varování 10 uniklých audio objektů.
Headless kontrola není grafický snímek ani měření FPS.


### Etapa 18 / měření výkonu na cílovém PC
F3: cca 10 sekund skutečných wall-clock časů process snímků,
průměr, minimum, 1% low, P95 ms a počet snímků delších než
33,333 ms; nejpomalejší snímky se nezahazují. F9: 30 aktivních
sekund nebo ruční ukončení do unikátního CSV s časem, režimem,
kvalitou, rozměrem skutečného klientského okna a počty NPC. Mapa, nastavení a arkáda
se nezapočítávají. Headless a automatické testy monitor vypínají.
Jednotková kontrola známých intervalů, dlouhého záseku, pauzy,
1% low a CSV; hlavní scéna při testovací injekci ověřila F9,
pauzu mapy/nastavení, obnovení, uložení CSV. Injektované
headless intervaly nejsou FPS skutečné grafiky.


### Etapa 18 / volitelný klidný testovací režim
F10 obsahuje přepínač „Živý provoz a chodci“; výchozí stav je
aktivní. Pro samostatný test silnic bez zácp lze NPC auta i
chodce vypnout. Existující fyzické auto hráče, vlak, pilotní
autobus, terén i budovy zůstávají. NPC se bezpečně odeberou
z aktivního okolí; opětovné zapnutí je obnoví běžnými pravidly
vzniku bez přesunu hráče, profil zahrnuje volbu spolu s ostatním
nastavením. Skutečné kliknutí, vypnutí, jízda a návrat výchozího
živého provozu ověřeny; v testovacím režimu proběhlo plných
13 566 postupových metrů v každé ze 30 a 60 Hz frekvencí,
včetně běžícího vlaku, nulové NPC a nulové boční kontakty.
Neznamená to vyřešení všech dopravních zácp v normálním režimu.
Předběžný čistý root ZIP z 159f932 prošel importem a hlavním
CHECK true také v oficiálním cílovém Godot 4.7.2-stable
(ed1daf0bf; SHA256 staženého oficiálního linux ZIPu ověřen vůči
metadata GitHub vydání). Windows/GPU render ještě nezměřen.

### Etapa 18 / předvydávací regrese
Čistý kořenový projekt `159f932` (Godot 4.8 headless) 121
scénářů: 115 prošlo přímo, 4 opakována se správnými
parametry izolovaných fixture a prošla, 2 známé dlouhé
jízdy s provozem zadrženy, tedy 119/121. Novější `ec5d9b9`
v oficiálním cílovém Godot 4.7.2: 24/24 základních a 95/97
doplňkových scénářů, celkem 119/121. Pouze dvě známé zácpy,
ne chyba importu. Obě jízdy bez NPC po 13 566 postupových
metrech při 30 a 60 Hz, normal forward60 6 952 m s 14 NPC,
0 bočních/NPC kontaktů. F9 ukládá skutečnou velikost okna.
Návod, pokrytí, limity a výsledek kontrol v
`RELEASE-2026-12-30-1800.md`; reprodukční ZIP auditor
`tools/release_audit.py` byl ověřen proti přesnému root a
prefixovanému GitHub-style ZIPu i záměrně vadnému balíčku.


### Etapa 19 / mapový přesun a automobilové výlety
Diagnostika Godot 4.7.2 na prvním pohybu po přenosu do nové
kolizní oblasti ukázala 43,6 ms v move_and_slide, nikoli
v HUD nebo výpočtu řízení. Nehýbající test_move přenese
tuto jednorázovou práci do explicitní krátké obrazovky
načítání: v izolovaném testu ~44–55 ms, následující
move_and_slide ~0,1 ms. Nejde o odstranění nákladů ani
FPS GPU. Při načítání se nepohybuje hráč nebo vlak a
nezapočítává se měření aktivních snímků. Nástup do vlaku,
pilot MHD, drift a běžné ovládání zůstávají bez změny.
Fyzické testy mapového klikání, zrušení, 30/60 Hz,
uloženého měření a normálních transportních misí prošly.
Dva automobilové výlety používají shodný ověřený zdrojový
trasový soubor silniční cesty Místek–Dobrá (SHA a počet
vzorků z manifestu, `world/car_tour.fm`). Devět/osm
postupných širokých kontrolních bodů, spojitý fyzický
pohyb, minimální délka, zastavení v cíli; teleport/reset/
opuštění auta nezíská odměnu. V mapě tyrkysová trasa a bod.
250 bodů za směr +100 bonus. Oddělený soubor postupu auta
zachová zpětnou kompatibilitu staršího vydání 18:00.
Jednotkově ověřen neplatný přesun, duplicity, lokální uložení
i byte-identická starší transportní data. V hlavní fyzice
Godot 4.7.2 oba celé směry bez NPC při 30 i 60 Hz prošly,
bez kontaktů (13,52 km skutečné jízdy do zóny cíle,
250→600 bodů). Živý provoz stále má známé neúplné směry.

Doplňující regrese: při zatížení mohl F9 po přednačtení
začít měřit ještě před prvním obnoveným fyzikálním krokem.
Měření nyní zůstane pozastavené až do něj; test se zavěšuje
na skutečné fyzikální kroky a počká i na více render/physics
iterací. Ověřeno jednotlivě při 30 Hz a současnými běhy
30/60 Hz bez pohybu, bez vzorků FPS v pauze a bez změny
vlaku či MHD.
Ukazatel automobilové trasy v HUD vybírá nejbližší bod pouze
v aktuálním úseku kontrolních bodů, hledá pokračování
45 vzorků dopředu (orientační šipku, nikoli dopravní pokyn).
Při vzdálení přes 65 m vyzve k otevření mapy a v cíli k
zastavení. Přerušení se zobrazí pět aktivních sekund.

### Etapa 20 / audit všech 22 MHD úseků a třetí pilot
Dva archivní směry 309/310 mají 22 úseků délky 17 165,39 m.
Statické 2,70 × 2,50 × 12,13 m dotazy po vzorcích: 17 úseků bez
průniku, tři prošly i maskou silnice a vodních ploch, poloměrem
nejméně 5 m a tříděním sklonů. Dva byly aktivní dříve.
309 Anenská–Krytý bazén byl fyzikálně přístupný, ale v obou
živých bězích se zablokoval (327/343 m bez kontaktu), zadržen.
310 Krytý bazén–Anenská měl dvě hraniční vzorkovací místa
v masce. Bounded cosine posun 15 bodů až 0,45 m, minimum G=141,
min. poloměr 5,24 m, přesný hash reprodukován. V hlavní scéně
M → H projel 537 m při 30 i 60 Hz s 14 NPC, žádný překryv,
bezpečný nástup/výstup, dveře a interiér. Zkušební jízda bez
bodů, starší 309/310 mise a lokální profil nemění.
F9 CSV report: čtyři jednotkové testy a fixture vytvořený
Godotem s injektovanými intervaly; stejné min/avg/P95/1% low,
segmentace podle režimu/kvality/rozlišení, validace vstupů.
Dosud nejde o měření výkonu na Windows. Terén zůstává 33,62 km².

### Etapa 21 / pěší výlet v Místku
M → U naváže na již ověřený veřejný pěší přístup náměstím
Svobody, Farním náměstím a U Staré pošty. Zdroj 17 bodů,
9 postupných cílů, 336,07 m plánovaná polyline; SHA-256
6c9d9dc629be235168f0cfb083d4957885c7d261ed4935b9402e72473781af1f.
Ověřeno chůzí v hlavní scéně při 30 a 60 Hz: 333,15/332,93 m,
14/13 NPC aut/chodců na špičce, nulové NPC kontakty, vstup
do auta na závěr. Zelený 3D ukazatel a mapa, HUD šipka k bodu.
Odměna 100 bodů pouze poprvé; teleport, nástup před cílem a
body ve vzduchu nesplní cíl. Nový `.walk` sidecar, původní
dopravní i automobilové soubory v testu zůstaly byte-identické.
Mapa a F10 pauza, panel bez překryvu. Žádné zvětšení mapy ani
tvrzení o grafice Windows a cílových FPS.

### Etapa 22 / synchronizace textur a sdílení PBR materiálů
Při paralelním dekódování existovala společná pozice FileAccess
pro maps.fm: zátěžová QA čtyř vláken na starém kódu prokázala
3/768 nesouhlasících digestů, JPEG varování, assertion [0,1,1,1].
Nová krátká mutex sekce chrání seek+read, další chrání slabé
cache a diagnostické počítadlo. Nezamyká dekódování obrázku
ani nevytváří render zdroje ve vlákně; main může uploadovat.
Nový test: 768/768 přesných obrazových digestů z 64 map
a 128 souběžných uploadů na hlavním vlákně, bez chyb.
Slabá cache variant podle identity základního materiálu a
plných alfa/PBR hodnot, bez mutace sdílené báze. Všech 145
explicitních PBR ploch má totožné parametry; 145 unikátních
specializovaných materiálů → 3, 142 opětovných použití.
Dva izolované headless běhy tvorby variant: 26,678→2,225 ms
a 37,215→3,332 ms (součet operací, ne FPS ani GPU měření).
Celý katalog 886 modelů/5 609 ploch/4 723 texturovaných/
401 LOD ploch/3 405 057 trojúhelníků, audit 154 Daisy modelů
s 1 716 texturovanými a 145 scalar PBR plochami, 16 modelů
22 BLEND ploch, všechny doložené kontroly prošly.

### Etapa 23 / dostupné nástupiště Dobrá jako pěší mise
Po běžném výstupu z auta nabídka pěšího úkolu pouze u ověřeného
přístupu 436173770. 5 bodů od mapové pozice, 4 od přímého
příjezdu k přístupu; poslední dva konce rampy mají těsnější
poloměry .8/.65 m, v cíli musí postava dosáhnout horní úrovně
(±.25 m). Neprojde prostým přesunem pod nástupiště.
30/60 Hz s 14 NPC od M→6 a E: 57,18/57,09 m po zdrojových
bodech, 50,71/50,67 m podle skutečného ukazatele, bez kontaktů.
Spojitá jízda z Místku ~6 930 m bez NPC, zabrzdění a normální
výstup, další 31,99/32,00 m živou chůzí na nástupiště s až 14 NPC;
250+50 bodů a žádné boční/NPC kontakty při 30 i 60 Hz.
Nový oddělený `.station` soubor; unit test ověřil byte-identické
staré transport, .drive, .walk, unikátní 50 bodů a výškový limit.
Krátká UI odezva na postupný bod, nikoli nová externí hudba.
Herní vizuál Windows, skutečné FPS a plné živé silniční průjezdy
v obou směrech ještě čekají.

### Etapa 24 / uživatelské snímky hry F12
Pouze ruční F12 v ovládaném Godot viewportu, po frame_post_draw,
uloží unikátní PNG a vlastní herní kontext JSON do user://fm-screenshots.
Bez automatického zachycení/publikace, desktopu nebo přepisování.
F9 přeruší měření jen na výslovný snímek a zápis; další aktivní snímek
začne nový časový interval. Headless F12 explicitně odmítne fake render.
Jednotkový test syntetické 8×6 fixture ověřil PNG pixely, JSON, cestu
a ochranu před přepsáním; skutečný headless F12 potvrdil guard a
nezměněnou fyziku. Natívní PNG skutečné grafické plochy zatím netestován.

### Etapa 25 / NEON 45
Q otevře izolovanou abstraktní 2D minihru, T časované 45s kolo,
R původní volný režim. Po konci zobrazen výsledek, případný
nový rekord a nabídka opakování, bez dalších vstupů do kola.
Uložení verzovaného místního maxima se zálohou pouze za
dokončenou časovku; volný trénink/předčasný odchod nemění maximum.
Dva původní fiktivní herní efekty a ne-lidské kruhy zůstávají, žádné
interakce s NPC ani světem. Čas, hráč a vlak v městské hlavní scéně
45 s nepokročily, návrat obnovil simulaci. F6/F7/F8 a bezpečný
headless F12 guard i v minihře. Test záznamu, zálohy, původní
arkády, městského audio a pause/resume prošel.

### Etapa 26 / jízdní rychloměr
Lehký nativní Control, 268 ×112, vlevo dole nad textem ovládání.
Čte skutečnou rychlost (km/h), znaménko D/R/N, brzdu; barva a
pruh, žádná změna pohybu/kolize/geometrie auta. Aktualizuje
vizuální hodnoty jen při změně rychlosti o 0,5 km/h nebo stavu.
Skrytí pěšky, mapa/pauza, MHD/vlak, náhled načítání a arkáda.
Test skutečného startu jízdy, D/R/brzda, bounds a nepřekryv,
mapa/F10 a mezní režimy prošel; skutečný GPU render neověřen.

### Etapa 27 / nenápadná rada při trvalém propadu FPS
Dvě navazující pětisekundová okna aktivního wall-clock měření,
každé alespoň 10 snímků a 20 % pod 30 FPS; jednorázový zásek
či pauza nesplní. Reset dílčího okna při změně režimu/rozlišení,
jedna osmivteřinová rada v každém režimu kvality za běh: F4 nebo
F9. Žádné automatické zásahy do kvality či NPC, žádný zvuk.
Test injekce dlouhých a krátkých intervalů, mapové pauzy a obou
režimů, skutečný HUD a nezměněné F9 CSV, pohyb, map prewarm
a nastavení prošly. Headless FPS údaje nejsou grafický výkon.

### Etapa 28 / volitelně řidší živý provoz
F10 samostatná volba přibližně poloviny existujících limitů
NPC, ceil po lokálních omezeních: 14/13→7/7, economy 7/6→4/3.
Výchozí plný provoz beze změny. Vypnutí celého provozu a
opětovné zapnutí zachová volbu. Skutečné kliknutí, screen
bounds 580×614, persistence a návrat defaults prošly.
Řidší režim: oba dopředné Místek→Dobrá testy 6 952/6 955
vzorků, 30/60 Hz, NPC peak 7, nulový boční/NPC kontakt.
Zpáteční stále zácpy; podle navazujícího běhu 804–817 nebo 4 201 vzorků. Nezaměňovat za úplné
vyřešení křižovatek ani fyzické FPS na Windows.

### Etapa 29 / diagnostika tras a kontextová rada při blokaci
Audit všech 242 základních NPC tras, 192 528 bodů. 0 středů mimo
silniční masku, 4 189 vzorků konzervativní obálky mimo masku;
rastr není fyzická kolizní ani právní kontrola. V okruhu 30 m
kolem dvojice známých konfliktů u Dobré (trasy 4,5,19,20,72)
jsou všechny dotčené obálky uvnitř masky; dynamické vzájemné
čekání zůstává pravděpodobným problémem. Nový malý rezervační
experiment v obou frekvencích vyvolal 3 NPC kontakty, zadržen.
Volitelná kontextová rada při 2,5 s trvalém stání s plynem,
bez brzdy a s vozidlem v příštích 2/4/6 metrech. Žádné úpravy
řízení/kolizí, pouze text, okamžitě mizí při odjezdu/odbrzdění
či v pauze. Test skutečných orientovaných obálek a časování.

## Blok 30 — stabilní prostorový dopravní zvuk
- Dva omezené zdroje svázané s konkrétními NPC; 8m hystereze výběru, řízené zesílení/ztichnutí a plynulá změna výšky tónu. Bez změny původních otisků PCM a dopravní fyziky.
- Ověřený test směsi, reálné scény při 30/60 Hz, původní zvukové routování a mute. Skutečný mix ve sluchátkách/reproduktorech ještě neověřen.
- Experiment s omezením počtu NPC na dvě auta i na každé základní smyčce zhoršil průjezdnost, proto zůstává mimo hru. Změna nesmí ovlivnit původní provoz.
- `test_drift` před opravou prokazatelně hlásil 1 osiřelý Node3D při ukončení. Prázdný uzel parked je od vytvoření dítětem drift scény, stejný test ve verbose režimu bez úniku.

## Blok 30 – město a fyzika před misemi (19:07–19:15 CET)
1. Zahušťovat vzhled a kvalitu existujícího Frýdku, Místku a nádraží Dobrá. Rozsah 33,619968 km² neměnit. Integrovat ověřené Daisy modely s přesnými zdrojovými hashi, páry, kolizemi a materiály.
2. Fyzika volného hraní: postava, auto, motorka, fiktivní arkádový vrtulník/letadlo, padák a herní efekty. Nejprve ověřit existující Godot a přenést bezpečné chybějící režimy.
3. Vychytávky a další mise až po fyzice a městě; dřívější úkoly se nerozbíjejí.

První nová dávka: 14 nových modelů z veřejného indexu Daisy, 243 texturovaných povrchů, 107 771 trojúhelníků, celkem 900 detailních objektů. Pět atomických skupin, jednoznačná mapa, 28 fyzikálních průsečíků a 14 fyzických chodeckých kontaktů při 30 i 60 Hz; odnačtení a obnovení. Zdrojové GLB zůstávají nedotčeny. Nepřesnost maskových kolizních hmot je přiznaná, skutečný Windows/GPU render a 30 FPS neověřeny.

## Blok 31 – opravy a parity s HTML
- Přeneseny přesné původní AO a glass tagy všech 31 modelů náměstí, odstraněna domnělá plošná mřížka emisí a periodický šum. Přesná mapa vrcholů 1 038 988, sklo 6 728.
- Původní Rubikova skutečně extrahovaná z funkčních rutin HTML: 50 802 portovaných trojúhelníků, horní plocha s původními stěnami a zábradlími, zachované spodní komunikace a odříznuté překryvy. Tři reálné trasy obou výšek při 30/60 Hz bez kontaktu.
- Tři nové Novodvorská modely 3061/3062/3064, ve hře celkem 903 detailních objektů.
- Q NEON na výslovný pokyn zcela zrušen; zlepšena reakce vysokorychlostního řízení, ruční brzda s maximálním mírným smykem .184 rad, měkčí originální provizorní zvuky.
- Další priorita: vizuální shoda náměstí, Radniční1148 včetně veřejných exteriérových prvků, skutečné HTML assety/terén/detaily. Po funkčním městě fyzika dalších vozidel, žádná nová mise.
- Dlouhá zpáteční jízda odhalila kontakt s horním okrajem původní spodní stěny. Upraven výhradně kolizní okraj 166 vrcholů pod skutečnou horní plochu dle původního HTML pravidla oddělení úrovní; viditelná geometrie nezměněna. Retest obou zpátečních jízd 6,597 km při 30/60 Hz, nulový boční kontakt, krátký podjezd i horní trasa znovu prošly.


## Blok 32 – původní exteriér magistrátu
- Přímý převod 166 původních síťových dílů (4 346 trojúhelníků, 16 povrchů, 4 původní textury) z mkMagistrat() v HTML, včetně původních stylizovaných soch, dveří, nápisu, vlajek a mozaiky. Správný převod osy V canvas textur ověřen Blender renderem.
- Výška mozaiky upravena nejvýše o 2,7 cm, podpora veřejného venkovního schodiště kontrolována třemi paprsky a skutečnou chůzí při 30/60 Hz. Godot 4.7.2 import, hlavní CHECK true.
- Další detail střechy a soch zůstává otevřený, Windows/GPU render ještě není ověřen. Žádné generování interiéru a žádné rozšiřování mapy či misí.


## Blok 33 – původní náměstí Svobody
- 9 přímo převzatých detailů ze zdrojového HTML: kašna, Mariánský sloup, 3 lavičky, 4 historické lampy. 17 546 trojúhelníků v 17 površích, zachované původní barvy a materiálové vlastnosti, voda a statické pramínky. Dynamické kapky zatím nepřeneseny.
- Pozice a výšky srovnány se stávajícím terénem, max 0,075 m posun oproti původnímu zdroji. 9 fyzických kolizních dotazů i skutečný kontakt obou památek při 30/60 Hz. Ověření průchodu 337,3–337,4 m s živou NPC dopravou bez NPC kontaktu.
- Jediná korekce existující pěší trasy: tři body mimo skutečné kolize; zachován počet kontrolních bodů, odměna i profil. Žádná nová mise.

- Korekce z vizuální diagnostiky magistrátu: jediná úplně vnořená deska schodu s koplanární horní plochou (12 trojúhelníků) odstraněna; ostatní geometrie a všechna fyzikální data beze změny.


## Blok 34 – původní městské exteriéry
- Přímý převod dvou původních exteriérových fasád ČSOB (984 trojúhelníků) s původními značkami; všech šest vnějších zkušebních paprsků k nápisům bez kolizního zakrytí.
- Původní okresní soud 3206 včetně instancovaných vikýřů: 3 462 zdrojových trojúhelníků, po odstranění překryvu terasy (101 m²) a srovnání 16 původních žeber kupole na původní geometrii celkem 3 683 trojúhelníků. Zachován přesný původní právní mapový kolizní objem, jediný vizuální fallback nahrazen, žádný zásah do okolní zástavby. 6 paprsků na stěnách v Godot 30/60 Hz, veřejná terasa dosud bez samostatné podpory, Windows/GPU neověřeno.
- Nadále se přenáší skutečná zdrojová geometrie a barvy před žádnou novou misi či rozšíření.

## Blok 34.1 – povrchy zjednodušených budov a rozbalení textur

- Dvě neutrální masky z původních rutin tileTexture a polPlaster (tools/capture_block_finishes.py). Jednokanálové textury s mipmapami. Vzor tašek běží podél hřebene ploch s UV značkou −2. Ploché střechy a detailní modely zůstávají beze změny. F4 v režimu Výkon obě vrstvy vypíná. Bez změny půdorysů, fyziky, dosahu mapy nebo misí.
- Jedna příprava obrázku pro opakované odkazy téže budovy, samostatné materiály podle parametrů povrchu. Průchod slabými referencemi po 96 nových položkách. Test všech 903 detailních modelů zkontroloval 5 910 povrchů včetně 5 007 texturovaných a 3 103 unikátních map. Při samostatném dekódování každého z 751 okolních modelů bylo sdíleno 147 opakovaných odkazů.
- Měření pomocí tools/benchmark_city_materials.gd v Godotu 4.7.2 bez vykreslování na jednom CPU s oknem 110 posledních modelů. Při shodných datech, 5 693 površích a pořadí ABBA BAAB činily časy A (01f71f2) 3,813 / 3,339 / 3,886 / 4,112 s, B 2,968 / 2,739 / 3,469 / 3,896 s. Průměr klesl o 13,7 %. Současně běžela další zátěž. Změnu FPS na Windows toto měření neurčuje.
- Vykreslení v Godotu přes softwarový OpenGL Compatibility. Kontrola 15 původních pohledů a šesti stejných detailů před a po úpravě. Výběr je v screenshots/34.1. Test tools/test_finishes.gd potřebuje grafický režim a nastavený adresář TMPDIR.
- Při kontrolní jízdě na 30 Hz s plnou dopravou zůstalo vzájemné čekání u Dobré na vzorcích 6666 a 809. Žádné boční kontakty, oba směry se nedokončily.

## Blok 35 – 14 původních domů náměstí Svobody
- Přímý převod skutečných zdrojových meshů 14 vlastníků (68 skupin, 20 190 trojúhelníků, 54 texturovaných povrchů) ze severní, východní a jižní řady. 8 přesných původních PNG načtených jedinou sdílenou instancí každé textury. Půdorysná shoda 96,5–99,3 %, základy pod skutečným terénem.
- 4 bytově identické fallback bloky, nové 14 přesné masky konkrétních vlastníků, žádný zásah do kolizí ostatních domů. 917 detailních objektů v registru. 28 fyzikálních průsečíků + 14 fyzických zastavení postavy při 30/60 Hz, streamování i textury skutečně ověřeny.
- Zatím záměrně bez převodu domů s původní průchozí arkádou, které vyžadují fyzicky vyříznout průchozí kapsu z existující kolizní hmoty. Žádné nové mise, Windows/GPU a 30 FPS neověřeno.


## Blok 36 – dvojice Jiřího z Poděbrad 714/715
- Dvě již existující veřejné studie z přesné společné geometrické kontroly přidány jako atomická dvojice (2 293 vizuálních trojúhelníků). Kvůli nízkému IoU starých mapových hmot samostatně nahrazeny pouze kolize dvou vlastníků, podle původní WFS právní hranice a externí geometrie. 220 zdrojových kontrolních vzorků bez konfliktu s jízdním či vodním rastrem.
- Ostatní kolizní trojúhelníky bloku zůstávají přesně shodné, oba zdrojové-only body mají skutečnou fyzickou střechu. 30/60 Hz: čtyři kolizní paprsky, dvě skutečná zastavení chůze, atomická viditelnost a opětovné načtení. 919 detailních modelů. Source-only veřejné studie, ne tvrzení o přesném zaměření reality.


## Blok 37 – Dobrovského 1950
- Poslední samostatná veřejná studie bez explicitního release gate z kontrolovaného indexu. 430 vizuálních trojúhelníků, 11 zdrojových obrazových textur a původní roughness skla .23. 464 selektivních zdrojových kolizních trojúhelníků, nulový cizí mapový překryv/132 vzorků bez kolize s rastry. Dva další členové manifestu zůstávají zadržení.
- Fyzická střecha ve zdrojové-only oblasti a stěna, skutečné zastavení postavy 30/60 Hz a přesná zachovaná kolize ostatních budov v bloku. 920 detailních modelů. Žádné tvrzení o přesném as-built modelu nebo Windows FPS.


## Blok 38 – tři původní východní a jižní arkády
- Přímý převod původních tří veřejných arkádových domů s aktuální originální geometrií (2 145 trojúhelníků), přesná selektivní výměna kolize pouze jejich vlastních uzavřených fallbacků za skutečný zdrojový povrch. Šest vstupů a šest souvislých průchodů za sloupy a ven na náměstí, včetně opačného směru po odnačtení a načtení při 30/60 Hz. 923 detailních objektů.
- Bezpečný malý fyzický práh pro chůzi na zemi; přesná zkouška kapsle nahoru, vpřed, dolů, skutečná podporovaná podlaha. 0,24m práh průchod, .70m stěna a nízký strop neprůchozí, obě frekvence. Skok zachován, bez asistence ve vzduchu či vozidle.
- Západní původní podloubí (12 domů) připraveno ze zdrojového HTML, průchod zatím nepřenesen bez testu.


## Blok 39 – 12 původních domů západního podloubí
- Přímý převod 51 meshů / 23 366 zdrojových trojúhelníků. Tržní 25: přesné oříznutí jediné přesahující střešní plochy ke katastrálnímu vlastníkovi, 35,18 m² nežádoucího překrytí pryč, původní rovina a UV zachovány. 23 370 runtime trojúhelníků; 12 nových přesných masek a fyzických zdrojových kolizí.
- 24 původních vstupů/výstupů jednotlivě fyzicky ověřeno 30/60 Hz, navíc cca 118 m souvislého veřejného průchodu v severnější západní řadě skrze 11 domů včetně zpátečního směru po stream reloadu. Samostatný jižní dům č.23 funkční; odlišná mezera přes Tržní24 zůstává samostatný úkol, nevydává se za hotovou.
- 935 detailních objektů, 174 přesných Daisy modelů, 29 původních domů náměstí Svobody přeneseno přímo z HTML a všech 10 zdrojových plátěných textur drženo ve sdílené paměti. Žádné nové mise ani rozšiřování území.


## Blok 40 – fyzické propojení Tržní 24
- Původní základní model 42 trojúhelníků, přesná zdrojová veřejná cesta 48246464 (šířka 3 m, 29/29 zdrojových volných vzorků). Odstraněno 18,69 m² stěnových překážek pouze v tomto veřejném otvoru, doplněna odpovídající neutrální vymezená stěna a strop 3,1m; 58 runtime tri. Původní překrývající dekor držen mimo hru (16,44 m² zásah do jiného vlastníka).
- Celý západní souvislý veřejný průchod zhruba 133 m skutečnou chůzí oběma směry i po odnačtení a znovunačtení. Vedlejší stěna zůstává fyzicky uzavřená. 936 detailních objektů v registru. Bez rozšiřování mapy a bez misí.

## Blok 41 – motorka z fungujícího HTML
- 6 původních částí a skutečný původní sedící r97_13, 13 300 trojúhelníků celkem; zachované zdrojové pivoty, normály a textura; upraven pouze obrácený směr indexů šesti dílů. Zatím jeden sdílený parkovací slot auto/motorka, B při stání, E nástup/výstup.
- Vlastní kolizní podpěry obou kol a úzký obal, oddělené plynulé řízení, brzda, vizuální náklon, vidlice a kola. Skutečné B/E, jízda na Pekařské, couvání, zastavení, náraz na testovací stěnu, odmítnutí výměny v překážce a návrat do auta ověřeny při 30/60 Hz bez živého provozu. Živý provoz zůstává standardní; není tím doložena průjezdnost v zácpě.
- Další: detailnější chování motorky na delší trase a v provozu, samostatné vozidlo/animace; potom arkádový let a padák. Žádné nové mise ani rozšiřování území. Windows FPS zůstávají neověřeny.

## Blok 42 – nová závazná územní priorita
- Nejdříve Frýdecké Zámecké náměstí, zámek a 250 m okolí, pak náměstí Svobody s 250 m okolím, potom všechna sídliště. Následující fyzika vozidel/letu a mise odloženy. Zachovat stávající funkční režimy a mapový rozsah.
- Inventura skutečného polygonu náměstí a zámku + 250m buffer: 163 mapových vlastníků, před blokem 133 detailů, po bloku 135; dalších 28 zástupných objektů. Zámecké nám. již má 31 původních modelů včetně zámku, není tím doloženo dokončení vzhledu.
- Přímý převod původního Kauflandu na Revoluční 3470 a Hrušky na Růžovém pahorku 547: 2019 trojúhelníků, 30 původních texturovaných skupin, dvě výměnné masky, transparentní původní prvek. Obě původní kolizní střešní roviny fyzicky opraveny na zdrojové výšky, 448 sousedních trojúhelníků byteově zachováno; 4 fyzické průsečíky a 2 skutečné chůze proti zdi a reload v obou frekvencích. Další krok je pokračovat ve stejné zóně, dokud není dokončená.
- Skutečný stream/načtení všech 135 detailů ve čtyřech focus bodech (1 698 788 triangle / 139 texturovaných povrchů v souhrnu). Zámek 125 137 původních vizuálních trojúhelníků beze změny. Opraven nízký kolizní základový práh pouze v původní veřejné vstupní trase ZM_MODEL_ENTRY (3,04m otvor, 24 dotčených trojúhelníků, 6 zachovaných fragmentů; žádné nové interiéry).

## Blok 43 – zámecká kamenná zeď a původní materiály
- Původní 19segmentová zeď, 59,4 m staničení, 771 kamenů, 279 prutů, 5 941 zdrojových trojúhelníků. Kolizně 19 skutečných paprsků a tři pěší kontakty, oba směry po komunikaci 64,4 m bez bočních kontaktů při 30/60 Hz.
- U 113 odpovídajících původních vlastních modelů z pracovního balíku 19.–22.12. shodné model ID a počty trojúhelníků, všech 61 texturovaných povrchů s přesnou shodou obrazových bajtů a 69 974 texturovanými trojúhelníky. Obnovena přesná PBR drsnost a metallic pro těchto 61 povrchů na 28 modelech, bez přenosu privátního archivu. Další kontrola ostatních materiálů a chybějících 28 objektů pokračuje v téže zóně.

## Blok 44 – Na Půstkách
- Přímý převod původního parku a terasové stavby, 7 510 zdrojových trojúhelníků, 2 650 přesných podlahových trojúhelníků a 5 330 fyzikálních kolizních trojúhelníků a 198 doplněných neutrálních obvodových kamenných trojúhelníků proti viditelným spárám pod původními terasami. Původní projektové podlahy jsou místy až 2,64 m nad starým rastrem, výška a kolize jsou nyní skutečné. Rampa i vozidlo používají správnou výšku.
- 72 fyzických kontrol podlahy s max 1,843 cm odchylkou od zdrojové analytické plochy, dvě 129m pěší smyčky v obou směrných konfiguracích, retaining wall fyzicky blokuje chůzi, obě rampy autem v obou směrech. Původní zdrojový přesun stromu. Zámecká zóna stále 28 objektů k detailnímu dopracování; mapa a mise beze změny.

## Blok 45 – ověřené střechy, nikoli hotové fasády
- Aktuální WFS ČÚZK: všech 28 zbývajících mapových vlastníků přesně přiřazeno právnímu objektu. Nový DMP OK nativní 0,5 m (série 2024–2025), nikoli nepřesná interpolace původní DMP1G 2009–2013.
- RÚIAN 99622751 a Na Štěpnici 2138: trvale opravený právní obrys a dominantní střecha, 54/60 a 671/719 nativních vzorků do 20 cm od roviny. 44 nových trojúhelníků, 68 chybných odstraněno, 71 sousedních v původním pořadí beze změny. Geometricky a fyzicky ověřené pracovní hmoty se dvěma neutrálními materiály; fasády zůstávají neověřené.
- Ověření Godot: 4 paprsky, 2 zastavení postavy při 30 a 60 Hz; nepočítat mezi 135 registrovaných detailních objektů. Zóna 163 vlastníků, 135 detailů, 2 pracovní měřené hmoty a 26 ostatních zástupných objektů; všech 28 k fasádnímu dopracování. Zámecká zóna stále aktivní; další konkrétní kontrola Hasičská 3036 a Na Štěpnici 1265.

## Blok 46 – odstranění plošných fleků, hlášených uživatelem
- Stejná skutečná scéna Godot 4.7.2 Compatibility: fleky zůstaly při vypnutých stínech i bez AO vertex barev, ze stejné geometrie zmizely po opravě druhého ručního obrácení normály v shaderech. Engine automaticky řeší `cull_disabled` + `DO_SIDE_CHECK`. Opraveny detailní a blokové fasády, jejich původní materiálové vlastnosti beze změny.
- Grafické fixované kamery v Zámecké zóně na Mesa llvmpipe s původními texturami a stíny. Přidána grafická regrese protilehlého windingu, která umí znovu reprodukovat historickou chybu. Žádné tvrzení o výkonu cílového GPU/Windows.
- Práce na městě nepřeskakuje: 135 detailních registrovaných objektů, 28 fasád stále čeká na dopracování. Rozpracovaná přesná víceúrovňová střecha Hasičská 3036 zůstává samostatný pracovní krok.

## Pracovní blok 47 – Hasičská 3036
- WFS 367,24 m², IoU 99,56 %. Native DMP OK hlavní střecha 325,17 Bpv, dominantní terasa 319,20 Bpv, severní plocha 319,47 Bpv (málo dat, výslovně nejistá). Stupně nahradily chybnou plnou kvádrovou hmotu. 70 trojúhelníků, 105 dvojitých hran, původní sole-owner fallback 40 trojúhelníků se vůbec nevykresluje ani nekolizuje; jeho soubor uchován. 774 základových vzorků, min 0,45m. Tři výšky a kolize ověřeny v Godot 30/60, oba sousední modely zachovány.
- Grafické záběry ukazují odlišné terasy a zachovanou okolní zástavbu, ale **fasáda není hotová**: stávající veřejné panorama zakryté, přesné sloped fasádní detaily ani okna nejsou doložené. Jde o geometrický pracovní krok, ne hratelné vizuální dokončení. 135 detailů, 28 k fasádě, z nich 3 měřené hmoty.

- 134: Čtrnáct dalších ověřovaných DOT adaptací z existujících studií, zachovány úpravy 131–133; kontrola a výsledky v tools/district134–137-import-qa.json.

- 135: Pět samostatných DOT adaptací, č. 1862 zůstává HOLD kvůli skutečné fyzické chůzi.

- 136: Dvorská 3539 a Kpt. Nálepky 3627; 1940 a 1878 HOLD kvůli sousednímu překryvu.

- 137: Jiřího Mahena 298 a Nové Dvory-Hlíny 3666; kolineární redukce stínové proxy, zachovaná přesná fyzika.

- 138: Josefa Hory 529; ostatní čtyři kandidáti ponecháni mimo hru kvůli nevyhovující stínové či fyzikální kontrole.

- 139: Anenská 220–226, sedm částí jednoho bloku se společným Bpv, atomickou viditelností a 48 skutečnými párovými paprsky přes šest spojů.

- 139b: Vizuální QA odhalila nepřijatelně holou dlouhou zadní stranu; na nedoložených vnějších plochách zachován původní herní placeholder s původním shaderem a UV, ne vydáván za aktuální fasádu.

- 140: sedm částí Anenské 220–226 schváleno po 24 shodných skutečných pohledech; Třanovského 2397/2398 a Janáčkova 183 odloženy kvůli vizuální regresi nedoložených stěn.

- 141: Šest domů s nezávisle rekonstruovanými mapovými paprsky, přesnými kolizemi a zdrojovými omezeními.

- 142: Dvě částečné studie Bedřicha Václavka, třetí kandidát odložen na geometrickém gate.
