extends RefCounted
# Optional patch-local population. All data are verified and decoded before
# anything is appended to the shared city indexes.
var tree_rows=[]
var vehicle_routes=[]
var pedestrian_routes=[]
var manifest={}
var ready=false

func decode_routes(bytes:PackedByteArray,expected:Array,patch,loop:bool,neighbors=[]):
	var union=Rect2(patch.rect.position-patch.SOURCE_ORIGIN,patch.rect.size)
	for n in neighbors:union=union.merge(Rect2(n.rect.position-n.SOURCE_ORIGIN,n.rect.size))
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
			if not p.is_finite():return []
			var point=Vector2(p.x,p.z)
			if neighbors.is_empty():
				if not patch.contains(point,3.):return []
			elif not union.grow(-3.).has_point(point):return []
			var owner=null
			var pixel=null
			# Match a real active patch; its exact boundary can belong to
			# either neighbour, whose seam heights are already identical.
			for candidate in [patch]+neighbors:
				if not candidate.contains(point):continue
				var value=candidate.surface_at(point)
				if value!=null:
					owner=candidate
					pixel=value
					break
			if owner==null or pixel.r>.78:return []
			var h=owner.sample_height(point)
			if h==null or absf(h-p.y)>.07:return []
			if i>0 or loop:
				var prior=route[(i+length-1)%length]
				var step=Vector2(p.x-prior.x,p.z-prior.z).length()
				if step<.15 or step>1.3 or absf(p.y-prior.y)>.29:return []
		routes.append(route)
	if at!=bytes.size():return []
	return routes

func initialize(path:String,patch,neighbors=[]):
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
	var neighbor_rows=m.get("trafficNeighbors",[])
	if neighbor_rows.size()!=neighbors.size():return false
	if not neighbors.is_empty():
		var joined=patch.rect
		var area=patch.rect.get_area()
		for n in neighbors:
			if n.source_sha!=patch.source_sha or joined.intersects(n.rect):return false
			var declared={}
			for r in neighbor_rows:
				if r.patch==n.directory.get_base_dir().get_file():declared=r
			if declared.is_empty():return false
			var bounds=declared.rect
			if Rect2(Vector2(bounds[0],bounds[1]),Vector2(bounds[2]-bounds[0],bounds[3]-bounds[1]))!=n.rect:return false
			for pair in [["height", "heightManifestSHA256"],["surface","surfaceManifestSHA256"],["buildings","buildingManifestSHA256"],["life","lifeManifestSHA256"]]:
				var bytes=FileAccess.get_file_as_bytes(n.directory.get_base_dir()+"/"+pair[0]+"/manifest.json")
				if n.digest(bytes)!=declared.get(pair[1],""):return false
			joined=joined.merge(n.rect)
			area+=n.rect.get_area()
		var r=m.get("trafficRect",[])
		if r.size()!=4 or Rect2(Vector2(r[0],r[1]),Vector2(r[2]-r[0],r[3]-r[1]))!=joined or joined.get_area()!=area:return false
	var files={}
	for name in ["trees.json","traffic.fm","footpaths.fm"]:
		if not m.files.has(name) or not FileAccess.file_exists(path+"/"+name):return false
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
	var caches={}
	var good=true
	for candidate in [patch]+neighbors:
		caches[candidate]=candidate.data_cache.duplicate()
		for key in candidate.records:
			var data=candidate.raw_tile(key)
			if data.is_empty():
				good=false;break
			candidate.data_cache[key]=data
		if not good:break
	var cars=[]
	var walkers=[]
	if good:
		cars=decode_routes(files["traffic.fm"],m.traffic.routes,patch,true,neighbors)
		walkers=decode_routes(files["footpaths.fm"],m.footpaths.routes,patch,false)
	for candidate in caches:
		candidate.data_cache=caches[candidate]
	if not good:return false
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
