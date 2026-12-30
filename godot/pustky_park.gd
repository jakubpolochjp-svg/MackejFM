extends Node3D
# Original public terrace surfaces, source obstacle shell and efficient height lookup.
var valid=false
var relocated_trees=0
var meta:Dictionary={}
var floor_faces=PackedVector3Array()
var bins={}
var anchor=Vector3.ZERO
var bounds=Rect2()
var body:StaticBody3D
const CELL=2.

func initialize(assets)->bool:
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/html_pustky_meta.fm"))
	if not data is Dictionary or data.schema!=1:return false
	meta=data
	assert(FileAccess.get_sha256("res://world/html_pustky_park.fm")==meta.packedSHA256)
	var fp=FileAccess.get_file_as_bytes("res://world/html_pustky_floor.fm")
	var cp=FileAccess.get_file_as_bytes("res://world/html_pustky_collision.fm")
	assert(assets.inline_key(fp)=="inline:"+String(meta.floorSHA256))
	assert(assets.inline_key(cp)=="inline:"+String(meta.collisionSHA256))
	floor_faces=fp.to_vector3_array()
	assert(floor_faces.size()==int(meta.floorTriangles)*3)
	anchor=Vector3(meta.anchor[0],meta.anchor[1],meta.anchor[2])
	body=StaticBody3D.new();body.name="PustkySourcePark"
	add_child(body);body.position=anchor
	var m=MeshInstance3D.new();m.name=meta.id;m.mesh=assets.mesh(meta.id)
	body.add_child(m);m.visibility_range_end=280.;m.visibility_range_end_margin=22.
	assert(m.mesh.get_surface_count()==meta.materials.size())
	for i in meta.materials.size():
		var p=meta.materials[i]
		var mat:StandardMaterial3D=m.mesh.surface_get_material(i).duplicate()
		mat.roughness=p.roughness;mat.metallic=p.metallic
		if p.transparent:
			mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.albedo_color.a=p.opacity
		m.mesh.surface_set_material(i,mat)
	var skirt=MeshInstance3D.new();skirt.name=meta.skirt.id
	assert(FileAccess.get_sha256("res://world/"+meta.skirt.id+".fm")==meta.skirt.sha256)
	skirt.mesh=assets.mesh(meta.skirt.id)
	assert(skirt.mesh.surface_get_array_index_len(0)/3==int(meta.skirt.faces))
	skirt.visibility_range_end=280.;skirt.visibility_range_end_margin=22.
	body.add_child(skirt)
	var faces=cp.to_vector3_array()
	assert(faces.size()==int(meta.collisionTriangles)*3)
	var shape=ConcavePolygonShape3D.new();shape.set_faces(faces);shape.backface_collision=true
	var c=CollisionShape3D.new();c.name="OriginalTerracesAndObstacles";c.shape=shape;body.add_child(c)
	var mn=Vector2(INF,INF);var mx=Vector2(-INF,-INF)
	for i in range(0,floor_faces.size(),3):
		var a=Vector2(floor_faces[i].x,floor_faces[i].z);var b=Vector2(floor_faces[i+1].x,floor_faces[i+1].z);var d=Vector2(floor_faces[i+2].x,floor_faces[i+2].z)
		var lo=a.min(b).min(d);var hi=a.max(b).max(d)
		mn=mn.min(lo);mx=mx.max(hi)
		var l=Vector2i((lo/CELL).floor());var h=Vector2i((hi/CELL).floor())
		for x in range(l.x,h.x+1):
			for z in range(l.y,h.y+1):
				var key=Vector2i(x,z)
				if not bins.has(key):bins[key]=[]
				bins[key].append(i)
	bounds=Rect2(mn,mx-mn).grow(.001)
	valid=true
	return true

# Local world metres, only return a value for the exact source floor triangles.
func height_at(x:float,z:float):
	if not valid:return null
	var q=Vector2(x-anchor.x,z-anchor.z)
	if not bounds.has_point(q):return null
	var key=Vector2i((q/CELL).floor())
	if not bins.has(key):return null
	var y=-INF
	for i in bins[key]:
		var a=floor_faces[i];var b=floor_faces[i+1];var c=floor_faces[i+2]
		var A=Vector2(a.x,a.z);var U=Vector2(b.x,b.z)-A;var V=Vector2(c.x,c.z)-A
		var P=q-A
		var det=U.cross(V)
		if absf(det)<.000001:continue
		var u=P.cross(V)/det;var v=U.cross(P)/det
		if u<-.00001 or v<-.00001 or u+v>1.00001:continue
		y=maxf(y,a.y+u*(b.y-a.y)+v*(c.y-a.y)+anchor.y)
	if y==-INF:return null
	return y
