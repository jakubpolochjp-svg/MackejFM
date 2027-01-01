extends RefCounted
# Inverse index: an observer in one 96 m cell can see buildings in
# that cell and at most two neighbouring cells in either direction.
const CELL=96.
const RADIUS=188.
const REACH=2

class Entry:
	var row:Array
	var center:Vector3
	var distance_sq:float

var windows:Dictionary={}
var candidates:Array[Entry]=[]

func sector(p:Vector3)->Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func build(rows:Array):
	assert(REACH*CELL>=RADIUS)
	windows.clear()
	var sectors={}
	for row in rows:
		var entry=Entry.new()
		entry.row=row
		entry.center=Vector3(row[2],0,row[4])
		var key=sector(entry.center)
		if not sectors.has(key):sectors[key]=[]
		sectors[key].append(entry)
	# Keep the old x/z scan order so equal-distance ties remain identical.
	var keys=sectors.keys()
	keys.sort_custom(func(a:Vector2i,b:Vector2i):return a.x<b.x or (a.x==b.x and a.y<b.y))
	for key:Vector2i in keys:
		for x in range(key.x-REACH,key.x+REACH+1):
			for z in range(key.y-REACH,key.y+REACH+1):
				var eye=Vector2i(x,z)
				if not windows.has(eye):windows[eye]=[]
				windows[eye].append_array(sectors[key])

func select_nearby(origin:Vector3,resident:Dictionary,pending:Array,queue:Array):
	queue.clear()
	candidates.clear()
	var window=windows.get(sector(origin))
	if window==null:return
	var busy_id:String="" if pending.is_empty() else pending[0]
	for entry:Entry in window:
		var d=entry.center.distance_squared_to(origin)
		if d>=RADIUS*RADIUS:continue
		var id:String=entry.row[0]
		if resident.has(id) or id==busy_id:continue
		entry.distance_sq=d
		candidates.append(entry)
	if candidates.size()>1:
		candidates.sort_custom(func(a:Entry,b:Entry):return a.distance_sq<b.distance_sq)
	for entry in candidates:queue.append(entry.row)
