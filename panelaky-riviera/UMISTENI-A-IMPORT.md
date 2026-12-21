# Riviéra, Místek: 43 modelů panelových bloků

- `modely/`: jeden samostatný GLB na skutečný blok. Materiály jsou uvnitř, modely nevyžadují externí textury.
- `umisteni.json`: souřadnice jednotlivých modelů, výšky, vchody, odkazy na podklady a poznámky k přesnosti.
- `pudorysy-a-pivoty.geojson`: body pro umístění a skutečné stavební obrysy. Souřadnice WGS84 v pořadí **délka, šířka**. Adresní bod není nutně přesná poloha dveří.

## Nasazení
1. Pro každý model převeďte `pivot_lng_lat` do souřadnic projektu. Modelové osy: **+X východ, +Y výška, +Z jih**, metry, orientace je už v geometrii. Pro stejné osy nastavte měřítko 1 a natočení 0. Staré X/Z v JSON jsou jen pomůcka pro konkrétní převod, ne náhrada WGS84.
2. Položte pivot v Y na místní herní terén. Výška Bpv slouží pro kontrolu reálné nivelety; nepoužívejte ji bez převodu jako herní Y. U jednotlivých vchodů může být sklon terénu.
3. Původní objekty nahrazujte podle skutečného půdorysu a kódů RÚIAN. Části se stejným GLB představují jeden blok. Neodstraňujte sousední školy, obchody, nízké přístavky ani jiné objekty bez shody půdorysu.

## Rozsah a kontrola
Rozsah odpovídá základní sídelní jednotce Riviéra na katastru Místek. 88 stavebních objektů podle registru odpovídá 43 souvislým blokům. Včetně 28. října 1843, který je společnou částí bloku 1841 až 1844. Modely mají ověřené soubory, půdorysy a rozměry. Vzhled je herní rekonstrukce podle dostupných podkladů; nepřístupné fasády a detaily jsou označené v poznámkách. Nejde o fotogrammetrii. Do hry nebylo nic zapojeno ani v ní testováno.
