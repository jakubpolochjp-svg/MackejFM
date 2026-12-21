# Roadmap
1. Zámecké náměstí — č.p. 1248/1249/1250/1251/1253/1254: integrovaná testovací větev s LOD; brána ověření WebGL, FPS, kolizí při chůzi a jízdě a návazností na okolí. Dále 1255 a nejbližší navazující dům; zkontrolovat rozdíl 12,9–13,4 cm na starém půdorysu 1255. Budovy individuálně.
2. Zámecká ulice — kontrola již existujících modelů, žádné duplikace.
3. Historické centrum Frýdku.
4. Navazující ulice a čtvrti Frýdku.
5. Centrum Místku.
6. Sídliště a zbývající části města.
7. Finální konzistence grafiky.
Každý nový blok: kontrola identity a půdorysu, ověření modelových podkladů, optimalizace, porovnání ze stejné kamery, regresní testy, měření FPS v identickém režimu. Při chybě návrat na předchozí funkční verzi. Neimportovat plošně pracovní kandidáty.

Blok 05: integrovaná řada 1248–1258 (10 modelů). Dále 1259/1260 a 1262/1263, následně zámek; ověřit modelovou věrnost, WebGL, praktické kolize a stejný FPS benchmark.

## Pokračování GFX2
- Zachovat původní režim, ověřit GFX2 ve WebGL se stejným rozlišením a nejméně 30 FPS; stínový režim benchmarkovat zvlášť. Poté aplikovat jen potvrzené levné efekty na další dodané modely.
- Sjednotit importér a dokončit návaznost 1258–1260; systematicky integrovat pouze dodané GLB podle ověřené identity, půdorysu a spár.

- QA1: univerzální packer a registr připraveny, rozšiřovat o zápis nové schválené identity a inkrementální LOD; nejprve zkontrolovat návaznost 1258–1260.

## 21.12.2026 — BLOK-07-TEST
- Překážky 1264 a 47 řešit samostatně (bezpečné dělení geometrie / podpora transparentního materiálu). Doplnit navazující dodané GLB Hluboká, Zámecká a Radniční po logických souvislých řadách; neomezovat na dva domy, pokud lze rychle ověřit více.

## 21.12.2026 — ALL70-GFX3-TEST
- Dodaný balík z 20.12. kompletně integrován, dále zpracovat pouze nové/aktualizované SHA. Grafika: dokončit ověření světlých fasád, krajiny, dlažby, stínů, švů a FPS v reálném WebGL; nejdřív aktivovat levné piloty až po testu.

## ALL70-GFX4-TEST
- Všech 70 modelů zachovat; rozšířen detail střech zámku a lokální vegetace. Zbývají podklady k neověřeným částem střechy, skutečné GPU FPS, spojení terénu a fasád. Pokračovat grafickými vrstvami na celé náměstí a novými GLB pouze při dodání.
