extends Node3D
# Ground-following scenery only. No collision, route, signal or train service.
var spans=[]
var groups={}
var valid=false
const BASE_PATH="res://world/patches/riviera14/"
func initialize(game):
	if valid:return false
	var d=JSON.parse_string(FileAccess.get_file_as_string(BASE_PATH+"rail_visual.json"))
	if not d is Dictionary or d.get("schema",0)!=1 or d.get("sourceSHA256","")!=game.riviera.source_sha:return false
	var files={"heightManifestSHA256":BASE_PATH+"height/manifest.json","surfaceManifestSHA256":BASE_PATH+"surface/manifest.json","buildingManifestSHA256":BASE_PATH+"buildings/manifest.json","lifeManifestSHA256":BASE_PATH+"life/manifest.json","oldRoadMaskSHA256":"res://world/roads.fm"}
	for k in files:
		if game.riviera.digest(FileAccess.get_file_as_bytes(files[k]))!=d.get(k,""):
			print("rail manifest mismatch ",k);return false
	var sm=JSON.parse_string(FileAccess.get_file_as_string(BASE_PATH+"surface/manifest.json"))
	if d.get("worldSourceSHA256","")!=sm.worldSourceSHA256:return false
	var raw_spans=d.get("spans",[])
	if not raw_spans is Array or raw_spans.size()>30:return false
	# Load the height cache just for this build; never alter resident collider state.
	var old_cache=game.riviera.data_cache.duplicate()
	for cell in game.riviera.records:game.riviera.data_cache[cell]=game.riviera.raw_tile(cell)
	var good=true
	var source=[]
	for row in raw_spans:
		if int(row.get("sourceLineIndex",-1)) not in [83,1] or row.points.size()<12 or row.points.size()>2000:
			good=false;break
		var points=PackedVector2Array()
		for q in row.points:
			if not q is Array or q.size()!=2:
				good=false;break
			var p=Vector2(q[0]-1110,q[1]-1070)
			if not p.is_finite() or not (game.BASE_WORLD.has_point(p) or game.riviera.contains(p)) or p.y<980:
				good=false;break
			if not points.is_empty() and (p.distance_to(points[-1])<.15 or p.distance_to(points[-1])>1.1):
				print("rail center step fail ",p," delta ",p.distance_to(points[-1]));good=false;break
			points.append(p)
		if not good:break
		var profiles=[]
		var route=PackedVector3Array()
		var distance=float(row.sourceDistanceStartM)
		for i in points.size():
			var p=points[i]
			var along=(points[mini(i+1,points.size()-1)]-points[maxi(i-1,0)]).normalized()
			if along.length_squared()<.9:
				good=false;break
			var normal=Vector2(along.y,-along.x)
			var profile=[]
			for width in [-1.59,0.,1.59]:
				var q=p+normal*width
				if not (game.BASE_WORLD.has_point(q) or game.riviera.contains(q)) or game.wet_at(Vector3(q.x,0,q.y)):
					print("rail lateral rejected ",q," wet ",game.wet_at(Vector3(q.x,0,q.y)));good=false;break
				var h=game.surface_height(Vector3(q.x,0,q.y))
				if not is_finite(h):
					good=false;break
				profile.append(Vector3(q.x,h+.13,q.y))
			if not good:break
			profiles.append(profile)
			route.append(profile[1])
		if not good:break
		source.append({"route":route,"profiles":profiles,"start":distance})
	game.riviera.data_cache=old_cache
	if not good or source.size()!=raw_spans.size():
		print("rail rejected source spans ",source.size());return false
	var bins={}
	for s in source:
		var route=s.route
		var profiles=s.profiles
		spans.append(route)
		var dist=s.start
		for i in range(route.size()-1):
			var a=profiles[i];var b=profiles[i+1]
			var next=dist+Vector2(route[i+1].x-route[i].x,route[i+1].z-route[i].z).length()
			var key=Vector2i(floori(route[i].x/128),floori(route[i].z/128))
			if not bins.has(key):bins[key]={"vertices":[],"uv":[],"indices":[]}
			var group=bins[key]
			var origin=Vector3(key.x*128,0,key.y*128)
			for j in 2:
				var k=group.vertices.size()
				group.vertices.append_array([a[j]-origin,b[j]-origin,b[j+1]-origin,a[j+1]-origin])
				var left=(j-1)*1.59;var right=j*1.59
				group.uv.append_array([Vector2(left,dist),Vector2(left,next),Vector2(right,next),Vector2(right,dist)])
				group.indices.append_array([k,k+1,k+2,k,k+2,k+3])
			dist=next
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://rails.gdshader")
	for key in bins:
		var group=bins[key]
		var arrays=[]
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=PackedVector3Array(group.vertices)
		arrays[Mesh.ARRAY_TEX_UV]=PackedVector2Array(group.uv)
		arrays[Mesh.ARRAY_INDEX]=PackedInt32Array(group.indices)
		var normals=PackedVector3Array()
		normals.resize(group.vertices.size())
		for j in normals.size():normals[j]=Vector3.UP
		arrays[Mesh.ARRAY_NORMAL]=normals
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		var view=MeshInstance3D.new()
		view.mesh=mesh
		view.position=Vector3(key.x*128,0,key.y*128)
		view.material_override=mat
		view.visibility_range_end=215.
		view.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(view)
		groups[key]=view
	valid=true
	return true
