extends RefCounted
const ID="walk_mistek_square"
const SOURCE="res://world/walk_mistek.json"
const SOURCE_SHA="6c9d9dc629be235168f0cfb083d4957885c7d261ed4935b9402e72473781af1f"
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
var notice=""
var notice_left=0.
func initialize()->bool:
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
	if index<checkpoints.size()-1 and gap<radius:index+=1
	elif index==checkpoints.size()-1 and gap<arrival_radius and walked>=min_walk:
		cancel("Pěší výlet dokončen");return ID
	return ""
func message(forward=Vector3.ZERO)->String:
	if not active:return notice if notice_left>0. else ""
	var p=next_point();var delta=Vector2(p.x-last.x,p.z-last.z);var arrow=""
	if forward.is_finite() and forward.length_squared()>.1 and delta.length_squared()>.1:
		var a=Vector2(forward.x,forward.z).normalized();var r=Vector2(-a.y,a.x)
		arrow=["↑","↗","→","↘","↓","↙","←","↖"][posmod(roundi(atan2(delta.dot(r),delta.dot(a))/(PI/4.)),8)]
	if index==checkpoints.size()-1 and delta.length()<arrival_radius and walked<min_walk:return "Pěšky Místek • ještě %.0f m pěšky"%(min_walk-walked)
	return "Pěšky Místek • %d/%d • %.0f m • %s"%[index,checkpoints.size(),delta.length(),arrow]
