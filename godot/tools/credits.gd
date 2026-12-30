extends SceneTree
func _init():
	var file=FileAccess.open("res://credits.txt",FileAccess.WRITE)
	file.store_string("""MAČKEJ F-M 2.0  •  Frýdek
Podklady města a budovy z projektu MAČKEJ F-M, DOT, ČÚZK a Zeměměřický úřad.
© Přispěvatelé OpenStreetMap, ODbL 1.0, https://www.openstreetmap.org/copyright

Postava Characters_Extras_01 od Elbolillo, CC BY 4.0
https://sketchfab.com/3d-models/characters-extras-01-1811cbd6cdb744a2beecf9f3ce7a0ded
Upravená kostra, textury a převod animace do jednotlivých póz.
Kostra a animace Universal Base Characters a Universal Animation Library od Quaternius, CC0.

Model 2020 Skoda Octavia Estate od tonielpro520, CC BY 4.0
https://sketchfab.com/tonielpro520 • fm-data/octavia_estate.js
Odlehčená geometrie bez značek, upravené materiály a kola, převod do Godotu.
Licence CC BY 4.0 je dostupná na https://creativecommons.org/licenses/by/4.0/

Godot Engine
""")
	file.store_string(Engine.get_license_text())
	for part in Engine.get_copyright_info():
		file.store_line("\n"+part.name)
		for entry in part.parts:
			file.store_line("\n".join(entry.copyright))
			file.store_line(entry.license)
	var licenses=Engine.get_license_info()
	for key in licenses:file.store_line("\n"+key+"\n"+licenses[key])
	file.close()
	quit()
