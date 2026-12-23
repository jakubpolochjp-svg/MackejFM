@echo off
if not exist "%~dp0Frydek-Mistek.html" goto incomplete
if not exist "%~dp0fm-data\world.js" goto incomplete
if not exist "%~dp0fm-data\revize.js" goto incomplete
for %%F in ("%~dp0fm-data\revize.js") do if %%~zF LSS 1024 goto incomplete
start "" "%~dp0Frydek-Mistek.html"
exit /b
:incomplete
echo Chybi herni data. Stahni aktualni ZIP a pouzij Extrahovat vse.
echo Slozka fm-data musi zustat vedle Frydek-Mistek.html.
pause
exit /b 1
