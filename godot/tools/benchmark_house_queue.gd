extends SceneTree
# Replay the same resident and in-flight IDs against both queue implementations.
# No rendering, disk reads, mesh decoding or node creation inside timed sections.
func _init():call_deferred("run")
func run():
	var g=Reference.new()
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://world/houses.fm"))
	rows.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")))
	g.index.build(rows)
	for row in rows:g.index_house(row)
	var f=FileAccess.open("res://tools/mistek_dobra.fm",FileAccess.READ)
	var n=f.get_32()
	var path=f.get_buffer(n*8).to_float32_array()
	var points=[]
	for i in range(0,n,7):
		points.append(Vector3(path[2*i],0,path[2*i+1]))
	for point in [Vector3.ZERO,Vector3(-451,0,1147),Vector3(570,0,359)]:
		for i in 64:points.append(point+Vector3(sin(i*.1),0,cos(i*.1))*73.)
	for x in [-192.,-96.,0.,96.,192.]:
		for z in [-96.,0.,96.]:
			for offset in [-.001,0.,.001]:points.append(Vector3(x+offset,0,z-offset))
	for row in rows.slice(0,12):
		for d in [187.999,188.,188.001]:points.append(g.location(row)+Vector3.RIGHT*d)
	var timings=[[],[]]
	var cold=[[],[]]
	var requests=0
	for k in points.size():
		var p=points[k]
		g.focus=p
		for key in g.resident.keys():
			var r=g.by_id[key]
			if g.location(r).distance_squared_to(p)>218*218 and not g.pinned(r):g.resident.erase(key)
		var loaded=g.resident
		for empty in [true,false]:
			if empty:g.resident={}
			else:g.resident=loaded
			var reference=[]
			for i in 6:
				var impl=(k+i)%2
				g.queue.clear()
				var t=Time.get_ticks_usec()
				if impl==0:g.queue98()
				else:g.queue_nearby_houses()
				var elapsed=Time.get_ticks_usec()-t
				(cold if empty else timings)[impl].append(elapsed)
				if i==0:reference=g.queue.duplicate()
				else:assert(reference==g.queue,str(p))
			requests+=reference.size()
		if not g.pending.is_empty():g.resident[g.pending[0]]=true
		g.pending=[]
		for i in mini(5,g.queue.size()):g.resident[g.queue[i][0]]=true
		if g.queue.size()>5:g.pending=g.queue[5]
	for sample in [timings,cold]:
		for impl in 2:
			var a=sample[impl]
			a.sort()
			print("empty=",is_same(sample,cold)," version=",98+impl," calls=",a.size()," total_us=",a.reduce(func(x,y):return x+y,0)," p95_us=",a[int(a.size()*.95)])
	print("PASS queue equivalence ",points.size()," points ",requests," requested buildings")
	quit()

class Reference:
	var index=preload("res://house_index.gd").new()
	var queue=[]
	var resident={}
	var pending=[]
	var by_id={}
	var focus=Vector3.ZERO
	func location(row):return Vector3(row[2],0,row[4])
	func pinned(row):return location(row).distance_to(Vector3(2,0,13))<36
	func sector(point):return Vector2i(floori(point.x/96.),floori(point.z/96.))
	func queue_nearby_houses():index.select_nearby(focus,resident,pending,queue)
	var old_sectors={}
	func index_house(row):
		by_id[row[0]]=row
		var key=sector(location(row))
		if not old_sectors.has(key):old_sectors[key]=[]
		old_sectors[key].append(row)
	func queue98():
		var lo=sector(focus-Vector3(188,0,188))
		var hi=sector(focus+Vector3(188,0,188))
		for x in range(lo.x,hi.x+1):
			for z in range(lo.y,hi.y+1):
				for row in old_sectors.get(Vector2i(x,z),[]):
					if resident.has(row[0]) or (not pending.is_empty() and row[0]==pending[0]):continue
					if location(row).distance_squared_to(focus)<188*188:queue.append(row)
		queue.sort_custom(func(a,b):return location(a).distance_squared_to(focus)<location(b).distance_squared_to(focus))
