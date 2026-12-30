extends RefCounted
# Optional patch-local population. All data are verified and decoded before
# anything is appended to the shared city indexes.
var tree_rows=[]
var vehicle_routes=[]
var pedestrian_routes=[]
var manifest={}
var ready=false

func decode_routes(bytes:PackedByteArray,expected:Array,patch,loop:bool):
	var routes=[]
	var at=0
	for count in expected:
		if at+4>bytes.size():return []
		var length=bytes.decode_u32(at)
		at+=4
		if length!=int(count.samples) or length<16 or length>6000 or at+length*12>bytes.size():return []
		var route=bytes.slice(at,at+length*12).to_vector3_array()
		at+=length*12
		if route.size()!=length:return []
		for i in length:
			var p=route[i]
			if not p.is_finite() or not patch.contains(Vector2(p.x,p.z),3.):return []
			var pixel=patch.surface_at(Vector2(p.x,p.z))
			if pixel==null or pixel.r>.78:return []
			var h=patch.sample_height(Vector2(p.x,p.z))
			if h==null or absf(h-p.y)>.07:return []
			if i>0 or loop:
				var prior=route[(i+length-1)%length]
				var step=Vector2(p.x-prior.x,p.z-prior.z).length()
				if step<.15 or step>1.3 or absf(p.y-prior.y)>.29:return []
		routes.append(route)
	if at!=bytes.size():return []
	return routes

func initialize(path:String,patch):
	if ready:return false
	var m=JSON.parse_string(FileAccess.get_file_as_string(path+"/manifest.json"))
	if not m is Dictionary or m.get("schema",0)!=1 or m.get("sourceSHA256","")!=patch.source_sha:return false
	var b=m.get("rect",[])
	if b.size()!=4 or Rect2(Vector2(b[0],b[1]),Vector2(b[2]-b[0],b[3]-b[1]))!=patch.rect:return false
	var building=FileAccess.get_file_as_bytes(path.get_base_dir()+"/buildings/footprints.json")
	var surface=FileAccess.get_file_as_bytes(path.get_base_dir()+"/surface/roads.png")
	var sm=JSON.parse_string(FileAccess.get_file_as_string(path.get_base_dir()+"/surface/manifest.json"))
	if not sm is Dictionary or sm.get("worldSourceSHA256","")!=m.get("worldSourceSHA256",""):return false
	if patch.digest(building)!=m.get("buildingSHA256","") or patch.digest(surface)!=m.get("surfaceSHA256",""):return false
	var files={}
	for name in ["trees.json","traffic.fm","footpaths.fm"]:
		if not m.files.has(name):return false
		var bytes=FileAccess.get_file_as_bytes(path+"/"+name)
		if bytes.size()!=int(m.files[name].bytes) or patch.digest(bytes)!=m.files[name].sha256:return false
		files[name]=bytes
	var trees=JSON.parse_string(files["trees.json"].get_string_from_utf8())
	if not trees is Array or trees.size()!=int(m.trees.accepted):return false
	var unique={}
	for row in trees:
		if not row is Array or row.size()!=4:return false
		var p=Vector2(float(row[0]),float(row[1]))-patch.SOURCE_ORIGIN
		if not patch.contains(p,4.) or not is_finite(row[2]) or row[2]<3. or row[2]>20. or unique.has(p):return false
		var pixel=patch.surface_at(p)
		if pixel==null or maxf(pixel.r,maxf(pixel.g,pixel.b))>=.26:return false
		unique[p]=true
	# Keep checked terrain samples only for this preflight. Existing patch
	# resident cache entries are never removed or replaced.
	var prior=patch.data_cache.duplicate()
	for key in patch.records:
		var data=patch.raw_tile(key)
		if data.is_empty():
			patch.data_cache=prior
			return false
		patch.data_cache[key]=data
	var cars=decode_routes(files["traffic.fm"],m.traffic.routes,patch,true)
	var walkers=decode_routes(files["footpaths.fm"],m.footpaths.routes,patch,false)
	patch.data_cache=prior
	if cars.size()!=int(m.traffic.count) or walkers.size()!=int(m.footpaths.count):return false
	var car_samples=0
	var walk_samples=0
	for r in cars:car_samples+=r.size()
	for r in walkers:walk_samples+=r.size()
	if car_samples!=int(m.traffic.samples) or walk_samples!=int(m.footpaths.samples):return false
	tree_rows=trees
	vehicle_routes=cars
	pedestrian_routes=walkers
	manifest=m
	ready=true
	return true
