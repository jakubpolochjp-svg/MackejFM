extends RefCounted
# Optional gameplay goals. Progress comes only from actual continuous rides
# and a successful curb exit. Map jumps, abandonment and replay do not pay.
const LINES=["309","310"]
const REWARD=80
const TOUR_BONUS=40
const SAVE_PATH="user://transport_progress_v1.cfg"
var completed: Array[String]=[]
var active_line=""
var start_distance=0.
var previous_distance=0.
var ridden=0.
var invalid=false
var notice=""
var save_ok=true
var path=""
func configure(save_path:String):
	path=save_path
	completed.clear()
	save_ok=true
	notice=""
	cancel()
	if path.is_empty():return
	if not FileAccess.file_exists(path) and not FileAccess.file_exists(path+".bak"):return
	if _load_file(path):return
	if _load_file(path+".bak"):
		notice="Postup obnoven ze zálohy"
		return
	notice="Uložený postup nelze načíst"
	save_ok=false

func points()->int:
	return completed.size()*REWARD+(TOUR_BONUS if completed.size()==LINES.size() else 0)

func _read_file(file:String):
	var cfg=ConfigFile.new()
	if cfg.load(file)!=OK or cfg.get_value("transport","version",0)!=1:return null
	var lines=cfg.get_value("transport","completed",null)
	if not lines is Array:return null
	var unique: Array[String]=[]
	for line in lines:
		if not line is String or not line in LINES or line in unique:return null
		unique.append(line)
	return unique

func _load_file(file:String)->bool:
	var result=_read_file(file)
	if result==null:return false
	completed=result
	return true

func save_progress()->bool:
	if path.is_empty():return true
	var cfg=ConfigFile.new()
	cfg.set_value("transport","version",1)
	cfg.set_value("transport","completed",completed.duplicate())
	if cfg.save(path+".tmp")!=OK:return false
	var dst=ProjectSettings.globalize_path(path)
	var tmp=dst+".tmp"
	var bak=dst+".bak"
	# Retain a known valid previous save. Never replace a recovery backup
	# with a malformed original; a temporary new save is complete first.
	if FileAccess.file_exists(path):
		if _read_file(path)!=null:
			if FileAccess.file_exists(path+".bak") and DirAccess.remove_absolute(bak)!=OK:return false
			if DirAccess.rename_absolute(dst,bak)!=OK:return false
		elif DirAccess.remove_absolute(dst)!=OK:return false
	if DirAccess.rename_absolute(tmp,dst)!=OK:
		if FileAccess.file_exists(path+".bak") and not FileAccess.file_exists(path):
			DirAccess.copy_absolute(bak,dst)
		return false
	return true

func cancel():
	if not active_line.is_empty():notice="Jízda přerušena"
	active_line=""
	start_distance=0.
	previous_distance=0.
	ridden=0.
	invalid=false

func board(line:String,distance:float):
	cancel()
	if not line in LINES or not is_finite(distance) or distance<0. or distance>1.:return
	active_line=line
	start_distance=distance
	previous_distance=distance
	notice="Úkol: zůstaň v autobusu až do cíle"

func advance(line:String,distance:float,dt:float):
	if active_line.is_empty() or invalid:return
	if line!=active_line or not is_finite(distance) or not is_finite(dt) or dt<=0. or distance<previous_distance-.01 or distance-previous_distance>maxf(.08,dt*16.+.06):
		invalid=true
		return
	ridden+=maxf(0.,distance-previous_distance)
	previous_distance=distance

func leave(line:String,arrived:bool,length:float,distance:float)->bool:
	var was=active_line
	var valid=not invalid and was==line and arrived and is_finite(length) and length>300. and is_finite(distance) and distance>=length-.1 and absf(previous_distance-distance)<.5 and ridden>=length-1.6
	cancel()
	if not valid:
		if not was.is_empty():notice="Jízda nedokončena"
		return false
	if line in completed:
		notice="Jízda hotová • odměna už připsána"
		if not save_ok:
			save_ok=save_progress()
			if not save_ok:notice+=" • uložení se nezdařilo"
		return false
	var before=points()
	completed.append(line)
	save_ok=save_progress()
	notice="+%d bodů • %s"%[points()-before,"okruh MHD splněn" if completed.size()==2 else "jízda splněna"]
	if not save_ok:notice+=" • uložení se nezdařilo"
	return true

func message()->String:
	var outbound="✓" if "309" in completed else "○"
	var inbound="✓" if "310" in completed else "○"
	var lines="MÍSTNÍ ÚKOLY  •  %d bodů  •  F5 skrýt\n%s 309 Frýdlantská → Ostravská\n%s 310 Ostravská → Frýdlantská"%[points(),outbound,inbound]
	if not active_line.is_empty() and not invalid:
		lines+="\nProbíhá: %s • %.0f m"%[active_line,ridden]
	elif not notice.is_empty():lines+="\n"+notice
	else:lines+="\nM → Y: zkušební jízda • E výstup v cíli"
	return lines
