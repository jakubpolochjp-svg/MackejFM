extends RefCounted
# Optional driving tour between existing verified endpoints. The route
# guides the user; broad sequential checkpoints allow real road detours.
const IDS=["car_mistek_dobra","car_dobra_mistek"]
const SOURCE="res://world/car_tour.fm"
const MANIFEST="res://world/car_tour.json"
const CHECKPOINT_STEP=850
const CHECKPOINT_RADIUS=52.
const ARRIVAL_RADIUS=42.
var routes=[]
var valid=false
var active=false
var direction=-1
var checkpoint=0
var checkpoints:PackedVector3Array=[]
var preview:PackedVector3Array=[]
var last=Vector3.ZERO
var driven=0.
var length=0.
var notice=""
var notice_left=0.
func initialize()->bool:
	routes.clear();valid=false
	var raw=FileAccess.get_file_as_bytes(SOURCE)
	var manifest=JSON.parse_string(FileAccess.get_file_as_string(MANIFEST))
	if raw.is_empty() or not manifest is Dictionary:return false
	var hash=HashingContext.new();hash.start(HashingContext.HASH_SHA256);hash.update(raw)
	if hash.finish().hex_encode()!=manifest.get("routeSHA256",""):return false
	var f=FileAccess.open(SOURCE,FileAccess.READ)
	if f==null:return false
	for i in 2:
		var n=f.get_32()
		if n<1000 or n>10000 or n!=int(manifest.routes[i].samples):return false
		var coords=f.get_buffer(n*8).to_float32_array()
		if coords.size()!=n*2:return false
		var route=PackedVector3Array()
		for j in n:
			var p=Vector3(coords[j*2],0.,coords[j*2+1])
			if not p.is_finite():return false
			route.append(p)
		routes.append(route)
	if f.get_position()!=f.get_length():return false
	valid=true
	return true
func cancel(reason=""):
	active=false;direction=-1;checkpoint=0;checkpoints.clear();preview.clear();driven=0.;length=0.
	notice=reason;notice_left=5. if not reason.is_empty() else 0.
func begin(which:int,origin:Vector3)->bool:
	cancel()
	if not valid or which<0 or which>=routes.size() or not origin.is_finite():return false
	var route:PackedVector3Array=routes[which]
	if Vector2(origin.x-route[0].x,origin.z-route[0].z).length()>60.:return false
	direction=which
	for i in range(CHECKPOINT_STEP,route.size()-1,CHECKPOINT_STEP):checkpoints.append(route[i])
	checkpoints.append(route[-1])
	for i in range(0,route.size()-1,24):preview.append(route[i])
	preview.append(route[-1])
	for i in range(1,route.size()):length+=route[i].distance_to(route[i-1])
	last=origin;active=true;notice="Autem do cíle • sleduj trasu v mapě"
	return true
func next_point():
	return checkpoints[checkpoint] if active and checkpoint<checkpoints.size() else Vector3.INF
func advance(position:Vector3,driving:bool,speed:float,dt:float)->String:
	if not active:
		if is_finite(dt) and dt>0.:notice_left=maxf(0.,notice_left-dt)
		return ""
	if not driving:cancel("Jízda autem přerušena");return ""
	if not position.is_finite() or not is_finite(dt) or dt<=0.:cancel("Neplatný postup");return ""
	var delta=Vector2(position.x-last.x,position.z-last.z).length()
	# Normal maximum vehicle speed is 22 m/s. This only rejects
	# discontinuities; the real physics remains the authoritative motion.
	if delta>maxf(1.25,dt*26.+.20):
		cancel("Přeskočení cesty se nepočítá");return ""
	driven+=delta;last=position
	var p=next_point()
	var distance=Vector2(position.x-p.x,position.z-p.z).length()
	var goal=checkpoint==checkpoints.size()-1
	if not goal and distance<CHECKPOINT_RADIUS:
		checkpoint+=1
	elif goal and distance<ARRIVAL_RADIUS and absf(speed)<1.5 and driven>=length*.85:
		var id=IDS[direction];cancel("Autem v cíli");return id
	return ""
# A short visual cue toward the marked road, not a lane-level navigation
# instruction. Restrict lookup to the current sequential checkpoint leg;
# nearby crossings/parallel roads from a later leg cannot steal the cue.
func guidance(forward:Vector3)->String:
	if not active or not forward.is_finite() or forward.length_squared()<.1:return "M mapa"
	var route:PackedVector3Array=routes[direction]
	var start=maxi(0,checkpoint*CHECKPOINT_STEP-180)
	var end=mini(route.size()-1,(checkpoint+1)*CHECKPOINT_STEP+110)
	var nearest=start
	var distance=INF
	var at=Vector2(last.x,last.z)
	for i in range(start,end+1,8):
		var d=at.distance_squared_to(Vector2(route[i].x,route[i].z))
		if d<distance:distance=d;nearest=i
	for i in range(maxi(start,nearest-8),mini(end,nearest+8)+1):
		var d=at.distance_squared_to(Vector2(route[i].x,route[i].z))
		if d<distance:distance=d;nearest=i
	if distance>65.*65.:return "Mimo trasu • M"
	if checkpoint==checkpoints.size()-1 and at.distance_to(Vector2(checkpoints[-1].x,checkpoints[-1].z))<ARRIVAL_RADIUS:return "Zastav v cíli"
	var aim=route[mini(route.size()-1,nearest+45)]
	var delta=Vector2(aim.x-last.x,aim.z-last.z).normalized()
	var ahead=Vector2(forward.x,forward.z).normalized()
	if ahead.length_squared()<.1 or delta.length_squared()<.1:return "M mapa"
	var right=Vector2(-ahead.y,ahead.x)
	var angle=atan2(delta.dot(right),delta.dot(ahead))
	var sector=posmod(roundi(angle/(PI/4.)),8)
	return ["↑","↗","→","↘","↓","↙","←","↖"][sector]+" trasa • M"
func message(forward=Vector3.ZERO)->String:
	if not active:return notice if notice_left>0. else ""
	var name="Místek → Dobrá" if direction==0 else "Dobrá → Místek"
	var p=next_point()
	var gap=Vector2(last.x-p.x,last.z-p.z).length()
	return "Auto %s • %d/%d • %.0f m • %s"%[name,checkpoint,checkpoints.size(),gap,guidance(forward)]
