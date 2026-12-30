extends RefCounted
const ID="walk_mistek_square"
const STATION_ID="walk_dobra_platform"
const STATION_SOURCE="res://world/walk_dobra.json"
const STATION_SHA="1682edb39f2c821f9214ecf5c4aa803a818834f33fd5aa66151f0584cee7722c"
const SOURCE="res://world/walk_mistek.json"
const SOURCE_SHA="9c166e8319d55ecbc7b83a19dda04a65e3a4a85af946b4b9f12d261c67e7534c"
var points=PackedVector3Array()
var checkpoints=PackedVector3Array()
var valid=false
var active=false
var index=0
var last=Vector3.ZERO
var walked=0.
var radius=7.
var arrival_radius=3.5
var min_walk=200.
var task_id=ID
var task_name="Místek"
var arrival_y=INF
var notice=""
var notice_left=0.
func initialize()->bool:
	points.clear();checkpoints.clear();valid=false;task_id=ID;task_name="Místek";radius=7.;arrival_radius=3.5;min_walk=200.;arrival_y=INF
	var bytes=FileAccess.get_file_as_bytes(SOURCE)
	var hash=HashingContext.new();hash.start(HashingContext.HASH_SHA256);hash.update(bytes)
	if hash.finish().hex_encode()!=SOURCE_SHA:return false
	var d=JSON.parse_string(bytes.get_string_from_utf8())
	if not d is Dictionary or d.schema!=1 or d.id!=ID or d.points.size()!=17 or d.checkpoints.size()!=9:return false
	for q in d.points:
		if not q is Array or q.size()!=2:return false
		var p=Vector3(float(q[0]),0.,float(q[1]))
		if not p.is_finite():return false
		points.append(p)
	var previous=0
	for i in d.checkpoints:
		if int(i)<=previous or int(i)>=points.size():return false
		previous=int(i);checkpoints.append(points[previous])
	if previous!=points.size()-1:return false
	if float(d.radiusM)!=radius or float(d.arrivalRadiusM)!=arrival_radius or float(d.minWalkM)!=min_walk:return false
	valid=true;return true
func cancel(reason=""):
	active=false;index=0;walked=0.;notice=reason;notice_left=5. if not reason.is_empty() else 0.
func begin(origin:Vector3)->bool:
	cancel()
	if not valid or not origin.is_finite() or Vector2(origin.x-points[0].x,origin.z-points[0].z).length()>4.:return false
	last=origin;active=true;return true
func begin_station(origin:Vector3,access:Dictionary)->bool:
	if not origin.is_finite() or access.get("source","")!="436173770" or not access.get("lower") is Vector3 or not access.get("landing") is Vector3:return false
	var bytes=FileAccess.get_file_as_bytes(STATION_SOURCE)
	var hash=HashingContext.new();hash.start(HashingContext.HASH_SHA256);hash.update(bytes)
	if hash.finish().hex_encode()!=STATION_SHA:return false
	var d=JSON.parse_string(bytes.get_string_from_utf8())
	if not d is Dictionary or d.id!=STATION_ID:return false
	var near_map=Vector2(origin.x-d.mapCarExit[0],origin.z-d.mapCarExit[2]).length()<4.
	var near_road=Vector2(origin.x-d.roadCarExit[0],origin.z-d.roadCarExit[2]).length()<5.
	var near_access=Vector2(origin.x-d.approach[0],origin.z-d.approach[2]).length()<6.
	if not near_map and not near_road and not near_access:return false
	var expected_lower=Vector3(d.lower[0],d.lower[1],d.lower[2]);var expected_landing=Vector3(d.landing[0],d.landing[1],d.landing[2])
	if access.lower.distance_to(expected_lower)>.08 or access.landing.distance_to(expected_landing)>.08:return false
	cancel();points.clear();checkpoints.clear()
	points.append(origin)
	var source_keys=["approach","lower","landing","platform"] if near_access and not near_map and not near_road else ["roadCarExit","approach","lower","landing","platform"]
	for key in source_keys:
		var q=d[key];var p=Vector3(q[0],q[1],q[2]);points.append(p);checkpoints.append(p)
	task_id=STATION_ID;task_name="Dobrá";radius=2.8;arrival_radius=1.5;min_walk=20. if source_keys.size()==4 else 30.;arrival_y=float(d.platform[1])
	last=origin;active=true;valid=true
	return true
func next_point():
	return checkpoints[index] if active and index<checkpoints.size() else Vector3.INF
func advance(position:Vector3,on_foot:bool,grounded:bool,dt:float)->String:
	if not active:
		if is_finite(dt) and dt>0.:notice_left=maxf(0.,notice_left-dt)
		return ""
	if not on_foot:cancel("Pěší úkol přerušen");return ""
	if not position.is_finite() or not is_finite(dt) or dt<=0.:cancel("Neplatný postup");return ""
	var delta=Vector2(position.x-last.x,position.z-last.z).length()
	# The real walking or running speed is at most 5.6 m/s.
	# Permit small seam/collision corrections, reject a skipped section.
	if delta>maxf(.75,7.*dt+.15):cancel("Přeskočení cesty se nepočítá");return ""
	walked+=delta;last=position
	var p=next_point();var gap=Vector2(position.x-p.x,position.z-p.z).length()
	if not grounded:return ""
	var gate=radius
	# Station ramp is narrow: guide through both actual access ends
	# rather than letting an early broad checkpoint cut across the edge.
	if task_id==STATION_ID:
		if index==checkpoints.size()-3:gate=.8
		elif index==checkpoints.size()-2:gate=.65
	if index<checkpoints.size()-1 and gap<gate:index+=1
	elif index==checkpoints.size()-1 and gap<arrival_radius and walked>=min_walk and (not is_finite(arrival_y) or absf(position.y-arrival_y)<.25):
		var id=task_id;cancel("Pěší výlet dokončen");return id
	return ""
func message(forward=Vector3.ZERO)->String:
	if not active:return notice if notice_left>0. else ""
	var p=next_point();var delta=Vector2(p.x-last.x,p.z-last.z);var arrow=""
	if forward.is_finite() and forward.length_squared()>.1 and delta.length_squared()>.1:
		var a=Vector2(forward.x,forward.z).normalized();var r=Vector2(-a.y,a.x)
		arrow=["↑","↗","→","↘","↓","↙","←","↖"][posmod(roundi(atan2(delta.dot(r),delta.dot(a))/(PI/4.)),8)]
	if index==checkpoints.size()-1 and delta.length()<arrival_radius and walked<min_walk:return "Pěšky %s • ještě %.0f m"%[task_name,min_walk-walked]
	return "Pěšky %s • %d/%d • %.0f m • %s"%[task_name,index,checkpoints.size(),delta.length(),arrow]
