# MAČKEJ F-M – testovací dávka modelů 30.12.2026

Tato verze navazuje na reprodukovatelný checkpoint 18:00. Jde o čistý projekt pro import v Godotu 4.7.2 Compatibility, nikoli EXE.

**Co zkusit:** M → F volná jízda mezi novými domy, E vystoupit, WASD, mezerník skok, M mapa. Nové domy: J. Božana 3129–3133, Pekařská 3120–3128 a 3116–3117, Josefa Kavky 3115, Novodvorská 3053–3055 a 3057–3058. M → U Místek, M → 6 Dobrá, M → 9 vlak, F10 hustota NPC, F3/F9 výkon a F12 snímek viewportu.

**Skutečné změny:** 14 samostatných právních modelů, 243 texturovaných ploch, dvě prostorové dopravní zvukové vrstvy, oprava úniku při ukončení drift testu. Předchozí stabilní mapa 33,62 km² se nemění. Město má 900 detailních objektů, 168 z nich přesně spárováno na veřejné Daisy zdroje.

**QA:** reálné Godot headless scény při 30 a 60 fyzikálních krocích, hash modelů, materiály, pět atomických skupin, 14 střešních a 14 stěnových paprsků, 14 fyzických chodeckých kontaktů a obnovený streaming. U 14 modelů si zachováváme předchozí kolizní proxy; přesná kolize všech balkónů není ověřená. Zdrojové fasády mohou mít neutrální neověřené strany. Na cílovém Windows PC nebylo možné ověřit renderer, skutečně slyšitelnou audio kvalitu a stabilní minimum 30 FPS. Známé dynamické zácpy u Dobré/Slezské stále existují. Mapa je uzavřená, mise nejsou nyní prioritou. Motorka, vrtulník, fiktivní stíhačka a padák zatím čekají na port.
