# Nemocnice ve Frýdku-Místku

V areálu otevře **Y** seznam oddělení s popisy. Výběrem pavilonu se zapne navigace ke vstupu. Po smrti se hráč objeví pěšky u chirurgicko-traumatologické části urgentního příjmu v budově H. Pokuta za ošetření činí nejvýše 300 Kč. Úkol s návštěvou nemocnice si ponechává původní cíl.

## Podklady a hranice přesnosti

- [Oficiální plán nemocnice](https://www.nemfm.cz/mapa-arealu-nemocnice/) určuje rozmístění a náplň pavilonů.
- [Centrální urgentní příjem](https://www.nemfm.cz/luzkova-oddeleni/centralni-urgentni-prijem/) uvádí přízemí H.
- [Fotografie a vizualizace přístavby](https://www.nemfm.cz/nemocnice-ve-frydku-mistku-zahajuje-pristavbu-centralniho-urgentniho-prijmu-520cz88/) a [přístup do areálu](https://www.nemfm.cz/pristavba-centralniho-urgentniho-prijmu-519cz88/) slouží jako výtvarná reference.

Jde o herní exteriér. Obvod a výška vycházejí z dat města. Okna, odstíny, rozměry heliportu a konkrétní umístění dveří jsou aproximace. Čísla hran v hospitalWing závisejí na pořadí bodů půdorysu. Při změně mapy znovu prověřit vchody. Průvodce slouží pouze pro hru.

## Kontrola

`.venv/bin/python dev/check-city.py nemocnice --hospital --qa-gc-before-shots` vytvoří čtyři pohledy a trauma.json. Ověří všech 18 značek vstupů a návrat po smrti pěšky i z vozu včetně dvojího volání smrti.
