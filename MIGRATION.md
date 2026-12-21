# MAČKEJ F-M — kompletní migrační data NAHRÁNA

V soukromé větvi `migration-transfer` je kompletní původní 127326597 B migrační ZIP, rozdělený do 22 běžných Git blobů. Všechny SHA Git blobů ověřeny proti lokálním částím; originální SHA256 ZIP: c3767d37cfe4a8a55b9e2e45bdd319c16c7e7c760931b639131cb2d49ab05a85. Obsahuje obě Git větve, tagy GFX4-TEST a GFX5-WIP a všechny 139 LFS soubory. Původní Library archiv zachován.

## Codex Cloud (main)
1. Bez dalšího stahování uživatelem spusť `bash import-migration.sh --from-repo`. Skript sám načte migration-transfer, spojí 22 částí, ověří SHA a obnoví skutečný Git repozitář offline; vypíše jeho cestu.
2. Ověř **private** repo, dostupnost Git/LFS a nulový rozpočet Git LFS (bez placených služeb). Pokud potvrzeno, spusť `CONFIRM_ZERO_BUDGET=1 IMPORT_EXECUTE=1 bash import-migration.sh --from-repo`. Nezapínej placené služby. Skript zachová oba původní commity a existující main bez force push.
3. Po úspěchu fresh clone development, git lfs fsck a dev/setup.sh; validuj import a testy. Main GFX4-TEST a development GFX5-WIP nejsou stabilní release. Pokud LFS push nelze bezpečně provést, pracuj v lokální obnovené kopii a zachovej checkpoint.
4. Vývoj: AGENTS.md v plném checkoutu; dokončit celý grafický celek Zámeckého náměstí, ne hlásit každou drobnou úpravu. Zachovat kolize, dopravu, fyziku, ovládání; skutečné rendery a FPS měřit pouze reálně.

Není potřeba ručně nahrávat ZIP ani jeho části. Větev migration-transfer je přepravní úložiště, nikoli spustitelná hra; vlastní normalizovaný import na main/development zatím čeká na Codex Cloud.

## Přírůstek development

Po obnově ZIP skript --from-repo ověří SHA-256 development.bundle, původní tagy a aktualizuje development na 9410978e37f2b4208426e3e1b1b85a18ae95c534 pouze fast-forwardem. Samostatný ZIP obsahuje původní checkpoint a slouží jen pro lokální obnovu. Nulový rozpočet LFS musí být ověřen před jakýmkoli uploadem LFS.
