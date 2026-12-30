extends Node3D
# Generic map-derived volumes only; no verified façade, access or interior.
# Exact source polygon and source height retained, collision streamed on
# the same cell grid as terrain. No detailed owner may be replaced.
const COLORS=[Color(.74,.65,.51),Color(.64,.52,.39),Color(.57,.57,.53),Color(.83,.77,.64),Color(.58,.65,.64),Color(.71,.48,.36),Color(.81,.70,.46),Color(.68,.64,.59)]
var patch
var records={}
var held={}
var groups={}
var views={}
var resident={}
var last_cell=Vector2i(-999,-999)
var total_triangles=0

func area(poly:PackedVector2Array):
	if poly.size()<3:return 0.
	var signed=0.
	var origin=poly[0]
	for i in poly.size():signed+=(poly[i]-origin).cross(poly[(i+1)%poly.size()]-origin)
	return signed*.5

func local_ring(flat:Array,scale=.1):
	var out=PackedVector2Array()
	for i in range(0,flat.size(),2):
		out.append(Vector2(float(flat[i])*scale,float(flat[i+1])*scale)-patch.SOURCE_ORIGIN)
	return out

func ring_center(poly:PackedVector2Array):
	var center=Vector2.ZERO
	for p in poly:center+=p
	return center/poly.size()

func existing_owners():
	var owners={}
	for name in ["blocks","suburbs"]:
		for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/"+name+".fm")):
			for id in row[1]:owners[id]=true
	for name in ["houses","neighborhood"]:
		for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/"+name+".fm")):owners[row[0]]=true
	return owners

# Closed bucket ranges (including both boundary cells) avoid omissions
# from negative coordinates, cell edges, and multi-cell footprints. The
# original Rect2.intersects and polygon intersection remain the final gates.
const OVERLAP_CELL=32.
func overlap_range(bounds:Rect2):
	return [Vector2i((bounds.position/OVERLAP_CELL).floor()),Vector2i((bounds.end/OVERLAP_CELL).floor())]

func build_overlap_bins(candidates:Dictionary,keys:Array):
	var bins={}
	for i in keys.size():
		var cell_range=overlap_range(candidates[keys[i]].bounds)
		for x in range(cell_range[0].x,cell_range[1].x+1):
			for z in range(cell_range[0].y,cell_range[1].y+1):
				var cell=Vector2i(x,z)
				if not bins.has(cell):bins[cell]=[]
				bins[cell].append(i)
	return bins

func overlap_indices(bounds:Rect2,bins:Dictionary,minimum=0):
	var indices={}
	var cell_range=overlap_range(bounds)
	for x in range(cell_range[0].x,cell_range[1].x+1):
		for z in range(cell_range[0].y,cell_range[1].y+1):
			for i in bins.get(Vector2i(x,z),[]):
				if i>=minimum:indices[i]=true
	var ordered=indices.keys()
	ordered.sort()
	return ordered

func initialize(path:String,height_patch,material:Material,extra_owners={},base_owners=null):
	if not records.is_empty() or not views.is_empty():return false
	patch=height_patch
	var manifest=JSON.parse_string(FileAccess.get_file_as_string(path+"/manifest.json"))
	if not manifest is Dictionary or int(manifest.get("schema",0)) not in [1,2] or manifest.get("sourceSHA256","")!=patch.source_sha:return false
	var bytes=FileAccess.get_file_as_bytes(path+"/footprints.json")
	if patch.digest(bytes)!=manifest.get("sha256",""):return false
	var doc=JSON.parse_string(bytes.get_string_from_utf8())
	if not doc is Dictionary or doc.schema!=manifest.schema or doc.sourceSHA256!=patch.source_sha:return false
	var scale=.1
	if doc.schema==1:
		if doc.units!="decimetres":return false
	else:
		if doc.units!="centimetres" or doc.heightUnits!="decimetres" or doc.worldSourceSHA256!=manifest.worldSourceSHA256:return false
		var sm=JSON.parse_string(FileAccess.get_file_as_string(path.get_base_dir()+"/surface/manifest.json"))
		if not sm is Dictionary or sm.get("worldSourceSHA256","")!=doc.worldSourceSHA256:return false
		scale=.01
	var bounds=doc.rect
	if bounds.size()!=4 or Rect2(Vector2(bounds[0],bounds[1]),Vector2(bounds[2]-bounds[0],bounds[3]-bounds[1]))!=patch.rect or manifest.rect!=bounds:return false
	if doc.rows.size()!=manifest.count or doc.held!=manifest.held:return false
	var ids=existing_owners() if base_owners==null else base_owners
	var seen={}
	var candidates={}
	held=doc.held.duplicate()
	for row in doc.rows:
		if not row is Array or row.size()!=3:return false
		var id=row[0]
		if not id is String or not (id.begins_with("OB.") or (doc.schema==2 and id.begins_with("BU."))) or not id.substr(3).is_valid_int() or seen.has(id) or ids.has(id) or extra_owners.has(id) or held.has(id):return false
		seen[id]=true
		var height=float(row[1])*.1
		if height<2.6 or height>72.:return false
		var flat=row[2]
		if not flat is Array or flat.size()<6 or flat.size()%2!=0:return false
		for v in flat:
			if not is_finite(v) or float(v)!=floorf(v):return false
		var poly=local_ring(flat,scale)
		var bounds2=Rect2(poly[0],Vector2.ZERO)
		for p in poly:
			if not patch.contains(p):return false
			bounds2=bounds2.expand(p)
		var footprint_area=area(poly)
		var triangulation=Geometry2D.triangulate_polygon(poly)
		if footprint_area<=0. or triangulation.size()!=(poly.size()-2)*3:
			held[id]="invalid triangulation"
			continue
		var tri_area=0.
		for i in range(0,triangulation.size(),3):
			var a=poly[triangulation[i]]
			var b=poly[triangulation[i+1]]
			var c=poly[triangulation[i+2]]
			tri_area+=absf((b-a).cross(c-a))*.5
		if absf(tri_area-footprint_area)>maxf(.015,footprint_area*.001):
			held[id]="triangulation area mismatch"
			continue
		candidates[id]={"poly":poly,"tri":triangulation,"bounds":bounds2,"height":height,"area":footprint_area}
	# Spatially index source polygons before exact overlap checks. Processing
	# candidate pairs in original source order retains the same hold decisions.
	var keys=candidates.keys()
	var bins=build_overlap_bins(candidates,keys)
	for i in keys.size():
		var a=candidates[keys[i]]
		for j in overlap_indices(a.bounds,bins,i+1):
			var b=candidates[keys[j]]
			if not a.bounds.intersects(b.bounds):continue
			var overlap=0.
			for poly in Geometry2D.intersect_polygons(a.poly,b.poly):overlap+=absf(area(poly))
			if overlap>.08:
				if doc.schema==2 and keys[i].begins_with("BU.")!=keys[j].begins_with("BU."):
					var outer=keys[j] if keys[i].begins_with("BU.") else keys[i]
					held[outer]="overlapping inner map owner"
				else:
					held[keys[i]]="overlapping source footprints"
					held[keys[j]]="overlapping source footprints"
	if doc.schema==2:
		for row in doc.get("innerBoundaryOwners",[]):
			if not row is Array or row.size()!=2:return false
			var other=local_ring(row[1],scale)
			if other.size()<3:return false
			var bounds2=Rect2(other[0],Vector2.ZERO)
			for p in other:bounds2=bounds2.expand(p)
			for index in overlap_indices(bounds2,bins):
				var id=keys[index]
				if not id.begins_with("OB.") or held.has(id):continue
				var r=candidates[id]
				if not bounds2.intersects(r.bounds):continue
				var overlap=0.
				for poly in Geometry2D.intersect_polygons(r.poly,other):overlap+=absf(area(poly))
				if overlap>.08:held[id]="overlapping clipped or existing inner map owner"
	# Cache the checked sample tiles temporarily; no permanent second terrain.
	for key in patch.records:
		var data=patch.raw_tile(key)
		if data.is_empty():
			patch.data_cache.clear()
			return false
		patch.data_cache[key]=data
	for id in candidates:
		if held.has(id):continue
		var r=candidates[id]
		var y=[]
		for p in r.poly:
			var h=patch.sample_height(p)
			if h==null or not is_finite(h):
				patch.data_cache.clear()
				return false
			y.append(h)
		y.sort()
		var grade=float(y[y.size()/2])
		var roof=grade+r.height
		if roof<y.back()+.7:
			held[id]="source height insufficient on grade"
			continue
		r["low"]=float(y.front())-1.6
		r["roof"]=roof
		r["grade"]=grade
		r["center"]=ring_center(r.poly)
		r["id"]=id
		records[id]=r
		var key=patch.cell_for(r.center)
		if not groups.has(key):groups[key]=[]
		groups[key].append(r)
	patch.data_cache.clear()
	if records.is_empty():return false
	var meshes={}
	for key in groups:
		var mesh=mesh_for(groups[key])
		if mesh==null:
			records.clear()
			groups.clear()
			return false
		meshes[key]=mesh
	for key in meshes:
		var mesh=meshes[key]
		var view=MeshInstance3D.new()
		view.mesh=mesh
		view.material_override=material
		view.visibility_range_end=400.
		view.visibility_range_end_margin=20.
		add_child(view)
		views[key]=view
		total_triangles+=mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
	return true

func mesh_for(items):
	var verts=[]
	var norms=[]
	var colors=[]
	var uvs=[]
	var indices=[]
	var add_face=func(points:Array,normal:Vector3,color:Color,uv:Array,tri:Array):
		var base=verts.size()
		for i in points.size():
			verts.append(points[i]);norms.append(normal);colors.append(color);uvs.append(uv[i])
		for i in tri:indices.append(base+i)
	for r in items:
		var poly:PackedVector2Array=r.poly
		var id=int(r.id.substr(3))
		var wall=COLORS[id%COLORS.size()].linear_to_srgb()
		var roof=Color(.21,.22,.21).linear_to_srgb()
		# Neutral flat placeholder roof: no source roof type or façade evidence.
		var floors=maxi(1,roundi(r.height/3.15))
		var low=float(r.low)
		var hi=float(r.roof)
		for i in poly.size():
			var a=poly[i]
			var b=poly[(i+1)%poly.size()]
			var edge=b-a
			var length=edge.length()
			var normal=Vector3(edge.y,0,-edge.x).normalized()
			var tex=Vector2(-1,-1)
			var uv=[tex,tex,tex,tex]
			# Simple visual window pattern only for taller, sufficiently large
			# volumes. Not an observed arrangement or real glass model.
			if r.height>=4.5 and r.area>=25. and length>=2.2:
				var count=maxi(1,roundi(length/2.85))
				var base=(low-r.grade)/(hi-r.grade)*floors
				uv=[Vector2(0,base),Vector2(0,floors),Vector2(count,floors),Vector2(count,base)]
			add_face.call([Vector3(a.x,low,a.y),Vector3(a.x,hi,a.y),Vector3(b.x,hi,b.y),Vector3(b.x,low,b.y)],normal,wall,uv,[0,2,1,0,3,2])
		var tri:PackedInt32Array=r.tri
		for i in range(0,tri.size(),3):
			var a=poly[tri[i]]
			var b=poly[tri[i+1]]
			var c=poly[tri[i+2]]
			var winding=[0,1,2] if (b-a).cross(c-a)>0. else [0,2,1]
			add_face.call([Vector3(a.x,hi,a.y),Vector3(b.x,hi,b.y),Vector3(c.x,hi,c.y)],Vector3.UP,roof,[Vector2(-2,-2),Vector2(-2,-2),Vector2(-2,-2)],winding)
	if verts.is_empty():return null
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=PackedVector3Array(verts)
	arrays[Mesh.ARRAY_NORMAL]=PackedVector3Array(norms)
	arrays[Mesh.ARRAY_COLOR]=PackedColorArray(colors)
	arrays[Mesh.ARRAY_TEX_UV]=PackedVector2Array(uvs)
	var zero=PackedVector2Array()
	zero.resize(verts.size())
	arrays[Mesh.ARRAY_TEX_UV2]=zero
	arrays[Mesh.ARRAY_INDEX]=PackedInt32Array(indices)
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

func follow(world:Vector2):
	var center=patch.cell_for(world)
	if center==last_cell:return
	last_cell=center
	for key in resident.keys():
		if abs(key.x-center.x)>1 or abs(key.y-center.y)>1:
			var body=resident[key]
			remove_child(body)
			body.queue_free()
			resident.erase(key)
	for x in range(center.x-1,center.x+2):
		for z in range(center.y-1,center.y+2):
			var key=Vector2i(x,z)
			if not views.has(key) or resident.has(key):continue
			var body=StaticBody3D.new()
			var collider=CollisionShape3D.new()
			var shape=views[key].mesh.create_trimesh_shape()
			shape.backface_collision=true
			collider.shape=shape
			body.add_child(collider)
			add_child(body)
			resident[key]=body
