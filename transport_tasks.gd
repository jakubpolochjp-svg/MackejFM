extends RefCounted
# Optional gameplay goals. Progress comes only from actual continuous rides
# and a successful curb exit. Map jumps, abandonment and replay do not pay.
const BUS_LINES=["309","310"]
const RAIL_LINES=["rail_fm_dobra","rail_dobra_fm"]
const DRIVE_LINES=["car_mistek_dobra","car_dobra_mistek"]
const WALK_LINES=["walk_mistek_square"]
const STATION_LINES=["walk_dobra_platform"]
const LINES=BUS_LINES+RAIL_LINES
const REWARD=80
const RAIL_REWARD=150
const TOUR_BONUS=40
const RAIL_BONUS=100
const SAVE_PATH="user://transport_progress_v1.cfg"
var completed: Array[String]=[]
var drive_completed: Array[String]=[]
var walk_completed: Array[String]=[]
var station_completed: Array[String]=[]
var active_line=""
var start_distance=0.
var previous_distance=0.
var ridden=0.
var invalid=false
var notice=""
var save_ok=true
var drive_save_ok=true
var walk_save_ok=true
var station_save_ok=true
var path=""
var drive_path=""
var walk_path=""
var station_path=""
func configure(save_path:String):
	path=save_path
	drive_path="" if path.is_empty() else path+".drive"
	walk_path="" if path.is_empty() else path+".walk"
	station_path="" if path.is_empty() else path+".station"
	completed.clear();drive_completed.clear();walk_completed.clear();station_completed.clear()
	save_ok=true;drive_save_ok=true;walk_save_ok=true;station_save_ok=true
	cancel()
	notice=""
	if path.is_empty():return
	if FileAccess.file_exists(path) or FileAccess.file_exists(path+".bak"):
		var bus=_read_file(path,LINES)
		if bus==null:
			bus=_read_file(path+".bak",LINES)
			if bus!=null:notice="Postup obnoven ze zálohy"
		if bus!=null:completed=bus
		else:notice="Uložený postup nelze načíst";save_ok=false
	# Separate sidecar means the already released 18:00 profile remains
	# readable even if a player switches back to that exact earlier build.
	if FileAccess.file_exists(drive_path) or FileAccess.file_exists(drive_path+".bak"):
		var drives=_read_file(drive_path,DRIVE_LINES)
		if drives==null:
			drives=_read_file(drive_path+".bak",DRIVE_LINES)
			if drives!=null:notice="Postup autem obnoven ze zálohy"
		if drives!=null:drive_completed=drives
		else:notice="Postup autem nelze načíst";drive_save_ok=false
	if FileAccess.file_exists(walk_path) or FileAccess.file_exists(walk_path+".bak"):
		var walks=_read_file(walk_path,WALK_LINES)
		if walks==null:
			walks=_read_file(walk_path+".bak",WALK_LINES)
			if walks!=null:notice="Pěší postup obnoven ze zálohy"
		if walks!=null:walk_completed=walks
		else:notice="Pěší postup nelze načíst";walk_save_ok=false
	if FileAccess.file_exists(station_path) or FileAccess.file_exists(station_path+".bak"):
		var stations=_read_file(station_path,STATION_LINES)
		if stations==null:
			stations=_read_file(station_path+".bak",STATION_LINES)
			if stations!=null:notice="Postup nástupiště obnoven ze zálohy"
		if stations!=null:station_completed=stations
		else:notice="Postup nástupiště nelze načíst";station_save_ok=false

func points()->int:
	var bus_count=0
	var rail_count=0
	var drive_count=drive_completed.size()
	for line in completed:
		if line in BUS_LINES:bus_count+=1
		elif line in RAIL_LINES:rail_count+=1
	return bus_count*REWARD+rail_count*RAIL_REWARD+(TOUR_BONUS if bus_count==2 else 0)+(RAIL_BONUS if rail_count==2 else 0)+drive_count*250+(100 if drive_count==2 else 0)+walk_completed.size()*100+station_completed.size()*50

func _read_file(file:String,allowed:Array):
	var cfg=ConfigFile.new()
	if cfg.load(file)!=OK or cfg.get_value("transport","version",0)!=1:return null
	var lines=cfg.get_value("transport","completed",null)
	if not lines is Array:return null
	var unique: Array[String]=[]
	for line in lines:
		if not line is String or not line in allowed or line in unique:return null
		unique.append(line)
	return unique

func save_progress()->bool:
	return _save_ids(path,completed,LINES)

func _save_ids(file:String,ids:Array,allowed:Array)->bool:
	if file.is_empty():return true
	var cfg=ConfigFile.new()
	cfg.set_value("transport","version",1)
	cfg.set_value("transport","completed",ids.duplicate())
	if cfg.save(file+".tmp")!=OK:return false
	var dst=ProjectSettings.globalize_path(file)
	var tmp=dst+".tmp"
	var bak=dst+".bak"
	# Retain a known valid previous save. Never replace a recovery backup
	# with a malformed original; a temporary new save is complete first.
	if FileAccess.file_exists(file):
		if _read_file(file,allowed)!=null:
			if FileAccess.file_exists(file+".bak") and DirAccess.remove_absolute(bak)!=OK:return false
			if DirAccess.rename_absolute(dst,bak)!=OK:return false
		elif DirAccess.remove_absolute(dst)!=OK:return false
	if DirAccess.rename_absolute(tmp,dst)!=OK:
		if FileAccess.file_exists(file+".bak") and not FileAccess.file_exists(file):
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
	if not line in BUS_LINES+RAIL_LINES or not is_finite(distance) or distance<0. or distance>1.:return
	active_line=line
	start_distance=distance
	previous_distance=distance
	notice="Úkol: zůstaň ve vlaku až do cíle" if line in RAIL_LINES else "Úkol: zůstaň v autobusu až do cíle"

func advance(line:String,distance:float,dt:float):
	if active_line.is_empty() or invalid:return
	var speed_limit=24. if active_line in RAIL_LINES else 16.
	if line!=active_line or not is_finite(distance) or not is_finite(dt) or dt<=0. or distance<previous_distance-.01 or distance-previous_distance>maxf(.08,dt*speed_limit+.06):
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
	var pair=RAIL_LINES if line in RAIL_LINES else BUS_LINES
	var pair_done=pair[0] in completed and pair[1] in completed
	var goal="vlak oběma směry" if line in RAIL_LINES else "okruh MHD splněn"
	notice="+%d bodů • %s"%[points()-before,goal if pair_done else "jízda splněna"]
	if not save_ok:notice+=" • uložení se nezdařilo"
	return true

# Called only by the continuous, physically checked car tour.
func award_drive(id:String)->bool:
	if not id in DRIVE_LINES:return false
	if id in drive_completed:
		if not drive_save_ok:drive_save_ok=_save_ids(drive_path,drive_completed,DRIVE_LINES)
		return false
	var before=points()
	drive_completed.append(id);drive_save_ok=_save_ids(drive_path,drive_completed,DRIVE_LINES)
	notice="+%d bodů • jízda autem dokončena"%[points()-before]
	if not drive_save_ok:notice+=" • uložení se nezdařilo"
	return true

func award_walk(id:String)->bool:
	if id in STATION_LINES:
		if id in station_completed:
			if not station_save_ok:station_save_ok=_save_ids(station_path,station_completed,STATION_LINES)
			return false
		station_completed.append(id);station_save_ok=_save_ids(station_path,station_completed,STATION_LINES)
		notice="+50 bodů • Dobrá nástupiště"
		if not station_save_ok:notice+=" • uložení se nezdařilo"
		return true
	if not id in WALK_LINES:return false
	if id in walk_completed:
		if not walk_save_ok:walk_save_ok=_save_ids(walk_path,walk_completed,WALK_LINES)
		return false
	walk_completed.append(id);walk_save_ok=_save_ids(walk_path,walk_completed,WALK_LINES)
	notice="+100 bodů • pěší výlet dokončen"
	if not walk_save_ok:notice+=" • uložení se nezdařilo"
	return true

func message()->String:
	var outbound="✓" if "309" in completed else "○"
	var inbound="✓" if "310" in completed else "○"
	var railway_out="✓" if RAIL_LINES[0] in completed else "○"
	var railway_in="✓" if RAIL_LINES[1] in completed else "○"
	var car_out="✓" if DRIVE_LINES[0] in drive_completed else "○"
	var car_in="✓" if DRIVE_LINES[1] in drive_completed else "○"
	var lines="MÍSTNÍ ÚKOLY  •  %d bodů  •  F5 skrýt\n%s 309 Frýdlantská → Ostravská\n%s 310 Ostravská → Frýdlantská\n%s Vlak Frýdek-Místek → Dobrá\n%s Vlak Dobrá → Frýdek-Místek\n%s Auto Místek → Dobrá\n%s Auto Dobrá → Místek"%[points(),outbound,inbound,railway_out,railway_in,car_out,car_in]
	lines+="\n%s Pěšky náměstí Svobody → auto"%("✓" if WALK_LINES[0] in walk_completed else "○")
	lines+="\n%s Pěšky Dobrá nástupiště"%("✓" if STATION_LINES[0] in station_completed else "○")
	if not active_line.is_empty() and not invalid:
		lines+="\nProbíhá: %s • %.0f m"%["vlak" if active_line in RAIL_LINES else active_line,ridden]
	elif not notice.is_empty():lines+="\n"+notice
	else:lines+="\nM → Y MHD • M → 9 vlak • E výstup"
	return lines
