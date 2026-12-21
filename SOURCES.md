# Zdroje, omezení a původ dat
- Uživatelem výslovně určený základ RENDER-PILOT-01, Library libfile_bfeea23dac5081918565d39d3b62c24a; původní zdroje a licence zachovány v HTML a dokumentaci.
- Uživatelem dodaný archiv MACKEJ-FM-FRYDECKE-NAMESTI-A-OKOLI-2026-12-20-PRACOVNI(1).zip, Library libfile_8d0fac7626708191afc01e0febfa272d, SHA-256 89b0776928f25c09a51f53ee834cfd0d3dfdde5edae88ef73973b7d4d2c49beb. V manifestu 57 modelů, autoImport vypnuto. V této etapě ruční výběr pouze 1248 a 1249 pro kontrolní kopii.
- BP-20194391 v5: č.p. 1248, 218,6677 m², SHA-256 b9e17f63b0effb3d881cc54e66739ceaf4680bf12f99909fc23923e7d8e2d9f8. Manifest: neověřené detaily části boční fasády a stav po prodeji.
- BP-20194404 v3: č.p. 1249, 230,9879 m², SHA-256 0002e118e946b746b5ecb7ed76ac214ed29853183b07abecc2a1e80b8e29f10e. Manifest: nedoložené přesné detaily zadní strany a typ střešní nástavby.
- Geometrické spárování: mřížkové IoU krok 0,2 m, proti skutečným půdorysům původního herního world.js; 1248 BU.29274911 (0,9430), 1249 BU.31947050 (0,9484). Bpv je pouze metadata; model kotven na groundMesh(x,z), nikoli přičtení absolutní výšky.
- Podklady GLB nebyly nezávisle nově fotogrammetricky ověřeny, neprohlašovat shodu 1:1. Nové externí textury ani cizí herní assety nebyly použity. Textury a nápisy v novém bloku pocházejí z dodaných GLB.
- Render před: offline spuštění původní funkce roofModel, generických fasád a vybraných výloh s Three.js a Canvas, export geometry/UV/materials, Blender. Render po: skutečný nový runtime prepare a identický export. Renderované jsou jen dva domy, terénní podklad je vzorek výškových dat s orientační existující procedurální dlažbou; světlo, materiálová aproximace Lambert→Blender Principled, kamera jsou stejné, ale nejsou shodné s WebGL enginem. Chybí sousedé, doprava, okolní herní prvky a úplný běh hry.

## Blok 02
- Stejný uživatelem dodaný archiv, ruční výběr BP-20194412 v3, SHA-256 99423241bb16518e7e91080739eeded974f897b3a6928ced6b21be11bd428f9b, 253,45675 m²; manifest: nedoložené skryté části zadního vstupu a typ střešní nástavby.
- BP-20194421 v4, SHA-256 d17fba8a7adcec754eaa5e276892de4e4a35e0eca19d288e0a303972bae0ce5a, 221,90875 m². Manifest: KODSHOP ověřen 7/2026, výměna horních oken a skryté detaily nepotvrzeny.
- IoU modelových půdorysů vs. původní world.js: BU.29274913 0,9498, BU.29274914 0,9468. Krok rastru 0,2 m. Nejde o nové nezávislé geodetické ověření.
- offline render: game mesh + approximation Blender, zjednodušený terénní podklad, dva původní sousedé 1247/1253. Před = blok 01 plus původní 1250/1251; po = blok 02. Far = stejný pohled s nuceným vzdáleným LOD pro kontrolu vzhledu, nikoli snímek skutečné kamery ve vzdálenosti 160 m.

## Blok 03
- BP-20194447 v4, Zámecké nám. 1253, Frýdek-Místek, SHA-256 4fe27948a9f96694ef9ac85cfcf6b9e78abb0301acff000377cbf0c445a52f78, IoU 0.9504, manifest: Střešní prvky regularizovány, přesné detaily a barva/cedule 12/2026 neověřeny.
- BP-20194455 v3, Zámecké nám. 1254, Frýdek-Místek, SHA-256 5cba50d7fbc80694fb1055b8beb8ef6b91f6f801544a57f92c815305e1cf0acd, IoU 0.9483, manifest: Světlík má doložený tvar šikmým leteckým pohledem, část DMP níže až přibližně 2 m; přesná geometrie neověřená.
- Podklady stejný uživatelský archiv; nezávislá fotogrammetrie nebyla provedena. Před = blok 02, po = blok 03, kontext generických domů 1247/1255, zjednodušený terén. Offline Blender se stejnou kamerou a světlem pro oba stavy. Není gameplay screenshot.

## Blok 05
- BP-20194480 v3, Zámecké nám. 1257, Frýdek-Místek, SHA-256 f0bdcf252e1302d1f970e59f41628e5a255f27b88aacd1d4730d78741a5c6f4b, manifest: V3: upravené vstupní dubové dveře a výkladec TIC podle výkresů a panoramatu, zadní střední nika bez určování typu. Pravé zadní horní průčelí zakryté; pracovní verze, neimportovat automaticky.
- BP-20194498 v4, Zámecké nám. 1258, Frýdek-Místek, SHA-256 cd688b6ab2f25685ff3837e9306244c7405af734e7ca8f782316441ab3270ada, manifest: V4: vlastní bílý nápis na zelené markýze podle galerie hotelu. Rozměry dekorací a zadního zábradlí odhadnuty z datovaných panoramat, přesný typ střešního prvku neověřen.
- Blender render ze skutečně exportovaných THREE.BufferGeometry, UV, textur a barev; Lambert materiály aproximovány Principled, samostatné prezentační osvětlení, vybraní sousedé a zjednodušený vzorek dlažby a výškového rastru. Není gameplay screenshot. Bez nové nezávislé geodetické/fotografické kontroly.
- Blok 04: před/po čelní pohled a tři další úhly. Blok 05: oba srovnávací rendery používají novou herní texturu dlažby na orientační celé ploše terénu, takže před/po izoluje změnu modelů (nikoliv změnu dlažby). Nejde o přesné pokrytí všech ulic; chybí okolní svět, herní objekty a živé osvětlení.

## GFX pilot
- Zdrojové GLB beze změny. Vlastní procedurální textura a AO z výpočtu pouze nad původními modelovými trojúhelníky. Náhradní render Blender, shodná kamera/slunce/terén pro oba stavy; převod Lambert → Principled, ne gameplay.

## GFX2 pilot
- Sklo: pouze existující uživatelské GLB v square-block-source, materiály Zasklení/Tlumené zasklení; jejich RGB a geometrie. Odrazový gradient je výtvarná aproximace, nikoli fotograficky ověřený odraz.
- Osvětlení a stíny: existující herní světla, žádná externí textura ani cizí asset.

- QA1: původních 12 již dodaných GLB, SHA a stabilní ID v tools/square-import-registry.json. Žádné nové zdroje.

## 21.12.2026 — BLOK-07-TEST
- Uživatelský archiv 70 modelů libfile_68539069c99c8191bedc6f17a777faa7, umisteni.json a SHA; kontrola překryvu se stávajícím world.js.

## 21.12.2026 — ALL70-GFX3-TEST
- Uživatelský archiv 70 modelů v Library libfile_68539069c99c8191bedc6f17a777faa7, manifest umisteni.json, půdorysy a SHA. Žádné cizí herní assety. Plaster/sky gradient/atlas grain procedurální; referenční skutečná barevnost samostatně neověřena.

## ALL70-GFX4
- Původní uživatelský BP-20194552-Frydecky-zamek-1264-studie-v6.glb (manifest verze 6), výslovně neověřené střešní detaily, původní 3 textury. Orientační foto zámku https://m.thynote.com/de/i/1072-zamek-frydek-mistek a městský zpravodaj https://www.frydekmistek.cz/wp-content/uploads/2022/05/1430815991-fm-zpravodaj-8-net.pdf (pouze vizuální orientace, bez převzetí pixelů, nelze přesně změřit tvar). Vegetace z existujícího world.js, nikoliv nový inventář stromů.
