extends RefCounted
# Small local preferences, independent of mission progress and game data.
const PATH="user://preferences_v1.cfg"
const DEFAULTS={"volume":.8,"muted":false,"economy":false,"shadows":true,"stats":false,"tasks":true,"traffic":true,"sparse_traffic":false}
var path=""
var values=DEFAULTS.duplicate()
var saved=DEFAULTS.duplicate()
var notice=""
func configure(file:String):
	path=file
	values=DEFAULTS.duplicate()
	saved=values.duplicate()
	notice=""
	if path.is_empty():return
	var loaded=_read(path)
	if loaded==null:
		loaded=_read(path+".bak")
		if loaded!=null:notice="Nastavení obnoveno ze zálohy"
		elif FileAccess.file_exists(path) or FileAccess.file_exists(path+".bak"):notice="Poškozené nastavení, použity výchozí hodnoty"
	if loaded!=null:values=loaded;saved=loaded.duplicate()
func _read(file:String):
	var cfg=ConfigFile.new()
	if cfg.load(file)!=OK or cfg.get_value("game","version",0)!=1:return null
	var found=DEFAULTS.duplicate()
	for k in DEFAULTS:
		var v=cfg.get_value("game",k,DEFAULTS[k])
		if k=="volume":
			if not v is float and not v is int:return null
			if not is_finite(float(v)) or v<0. or v>1.:return null
			found[k]=float(v)
		else:
			if not v is bool:return null
			found[k]=v
	return found
func capture(game):
	values={"volume":game.city_sound.volume,"muted":game.city_sound.muted,"economy":game.economy,"shadows":game.sun.shadow_enabled,"stats":game.stats,"tasks":game.show_tasks,"traffic":game.life.population_enabled,"sparse_traffic":game.life.sparse_traffic}
func apply(game):
	game.city_sound.muted=values.muted
	game.city_sound.set_volume(values.volume)
	if game.economy!=values.economy:game.quality(values.economy)
	game.sun.shadow_enabled=values.shadows
	game.stats=values.stats
	game.show_tasks=values.tasks
	game.life.set_population_enabled(values.traffic)
	game.life.set_sparse_traffic(values.sparse_traffic)
	game.task_hud.visible=values.tasks
func persist()->bool:
	if path.is_empty() or values==saved:return true
	var cfg=ConfigFile.new()
	cfg.set_value("game","version",1)
	for k in DEFAULTS:cfg.set_value("game",k,values[k])
	if cfg.save(path+".tmp")!=OK:return false
	var dst=ProjectSettings.globalize_path(path)
	var bak=dst+".bak"
	if FileAccess.file_exists(path):
		if _read(path)!=null:
			if FileAccess.file_exists(path+".bak") and DirAccess.remove_absolute(bak)!=OK:return false
			if DirAccess.rename_absolute(dst,bak)!=OK:return false
		elif DirAccess.remove_absolute(dst)!=OK:return false
	if DirAccess.rename_absolute(dst+".tmp",dst)!=OK:
		if FileAccess.file_exists(path+".bak") and not FileAccess.file_exists(path):DirAccess.copy_absolute(bak,dst)
		return false
	saved=values.duplicate()
	notice=""
	return true
