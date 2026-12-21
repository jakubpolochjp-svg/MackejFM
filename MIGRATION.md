# MAČKEJ F-M — BOOTSTRAP, hra ještě není nahrána

Ověřený kompletní balík: MACKEJ-FM-GITHUB-MIGRACE.zip (ChatGPT Library ID libfile_54333552760081918ff7663eecd63aea, 127326597 B). Git bundle obsahuje GFX4-TEST (main) a GFX5-WIP (development) a 139 LFS souborů. Offline obnova ověřena (277 shodných původních souborů, 12 Node testů, registr 70/70 a LOD PASS, WebGL/FPS neověřeny). Původní archivy zachovat.

## Převzetí Codex Cloud
1. Ověřit soukromí cíle a nulový Git LFS rozpočet / nepřidanou platební metodu. Žádné placené služby bez souhlasu.
2. Získat ověřený balík z Library nebo přílohy uživatele, rozbalit do dočasného adresáře a spustit restore.sh do nové složky. Ověřit git lfs fsck a git status.
3. Main už obsahuje původní README a tento bootstrap. Nepoužít force push ani původní push-private.sh bez přizpůsobení neprázdnému cíli. Zachovat historii: odeslat development a GFX4-TEST na novou větev import/gfx4-test, vytvořit main merge commit s oběma rodiči používající přesně GFX4-TEST tree, zachovat tagy GFX4-TEST/GFX5-WIP. Ověřit vzdálené větve, čerstvý clone s LFS a konzistenci. LFS pointery samy nestačí.
4. Připravit Linux, Git LFS, Node 24, Python 3.12 a Blender 4.3+, spustit dev/setup.sh a integrační testy. Publikovat jen konfiguraci soukromého vývojového prostředí, nikoli veřejný web.
5. Pracovat na development podle AGENTS.md z importu. Dokončit vizuální sekci Zámeckého náměstí; nevymýšlet nedodané domy, zachovat mapu, fyziku a dopravu, skutečný render. Žádné zprávy o pouhých drobnostech.

Tento soubor není hra. Aktuální plná kopie je bezpečně uchována v Library.
