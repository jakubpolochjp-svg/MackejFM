extends Node3D
# A source polygon with tagged stone-sett surface, aligned to the existing
# 2m terrain grid. Cosmetic only: original terrain collision remains.
var polygon=PackedVector2Array()
var area_m2=0.
var mesh_area_m2=0.
var surface:MeshInstance3D
var pedestrian_start=Vector3.ZERO
var car_start=Vector3.ZERO
var car_yaw=0.
var valid=false
var furnishings=[]
var heritage_lamps=[]
func area(points:PackedVector2Array):
	var sum=0.;var origin=points[0]
	for i in points.size():sum+=(points[i]-origin).cross(points[(i+1)%points.size()]-origin)
	return absf(sum*.5)
func initialize(game):
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://world/mistek_square.json"))
	if not d is Dictionary or d.get("schema",0)!=1 or d.source.id!=26582889 or d.source.surface!="sett":return false
	for q in d.polygon:
		var p=Vector2(q[0],q[1])
		if not p.is_finite() or not game.BASE_WORLD.has_point(p):return false
		polygon.append(p)
	if polygon.size()<3 or polygon.size()>200:return false
	area_m2=area(polygon)
	if area_m2<2000. or area_m2>15000.:return false
	var center=Vector2(d.pedestrianStart[0],d.pedestrianStart[1])
	if not Geometry2D.is_point_in_polygon(center,polygon):return false
	pedestrian_start=Vector3(center.x,0,center.y)
	car_start=Vector3(d.carStart[0],0,d.carStart[1]);car_yaw=float(d.carYaw)
	if not game.BASE_WORLD.has_point(Vector2(car_start.x,car_start.z)):return false
	var main=make_surface(game,[polygon],area_m2,false)
	if main==null:return false
	surface=main
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/arcade_paving.fm"))
	var corridors=[]
	for ring in data.polygons:
		var points:=PackedVector2Array()
		for q in ring:points.append(Vector2(q[0],q[1]))
		corridors.append(points)
	arcades=make_surface(game,corridors,data.area,true)
	valid=true
	_load_furnishings(game)
	return true

var arcades:MeshInstance3D
func make_surface(game,rings:Array,expected:float,covered:bool)->MeshInstance3D:
	var measured:=0.
	var vertices=PackedVector3Array();var normals=PackedVector3Array();var indices=PackedInt32Array()
	for ring:PackedVector2Array in rings:
		var bounds=Rect2(ring[0],Vector2.ZERO)
		for p in ring:bounds=bounds.expand(p)
		for x in range(floori(bounds.position.x/2.)*2,ceili(bounds.end.x/2.)*2,2):
			for z in range(floori(bounds.position.y/2.)*2,ceili(bounds.end.y/2.)*2,2):
				var tile=PackedVector2Array([Vector2(x,z),Vector2(x+2,z),Vector2(x+2,z+2),Vector2(x,z+2)])
				for piece in Geometry2D.intersect_polygons(ring,tile):
					if piece.size()<3:continue
					var tris=Geometry2D.triangulate_polygon(piece)
					if tris.is_empty():continue
					measured+=area(piece)
					var first=vertices.size()
					for p in piece:
						var world=Vector3(p.x,0,p.y);world.y=game.surface_height(world)+.065
						vertices.append(world);normals.append(Vector3.UP)
					for i in tris:indices.append(first+i)
	if vertices.is_empty() or absf(measured-expected)>.12:
		push_error("Paving area mismatch: %f vs %f" % [measured,expected])
		return null
	if not covered:mesh_area_m2=measured
	var arrays=[];arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices;arrays[Mesh.ARRAY_NORMAL]=normals;arrays[Mesh.ARRAY_INDEX]=indices
	var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var display=MeshInstance3D.new();display.mesh=mesh
	var material=ShaderMaterial.new();material.shader=preload("res://mistek_square.gdshader");display.material_override=material
	preload("res://street_detail.gd").bind_ground(material)
	preload("res://street_detail.gd").bind_center(material,"mistek")
	display.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	display.visibility_range_end=210.;display.visibility_range_end_margin=15.
	material.set_shader_parameter("arcade",covered)
	add_child(display)
	return display

# Direct legacy HTML public plaza scene. Each mesh is in its authentic
# local origin; adjust only its height to the streamed Godot ground.
func _load_furnishings(game):
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://world/mistek_props.fm"))
	assert(d.schema==1 and d.objects.size()==9)
	for row in d.objects:
		var loc=Vector3(row.x,0,row.z);assert(Geometry2D.is_point_in_polygon(Vector2(loc.x,loc.z),polygon))
		loc.y=game.surface_height(loc)+.066
		var body=StaticBody3D.new();body.name=row.id;add_child(body);body.position=loc
		var display=game.display_mesh(row.id,body,Vector3.ZERO)
		display.visibility_range_end=110. if row.kind=="column" else 85.
		display.visibility_range_end_margin=12.
		assert(display.mesh.get_surface_count()==row.materials.size())
		for i in row.materials.size():
			var q=row.materials[i]
			var mat=game.assets.apply_pbr(display.mesh.surface_get_material(i),{"roughness":q.roughness,"metallic":q.metallic})
			if q.transparent:mat=game.assets.apply_alpha(mat,{"mode":"BLEND","opacity":q.opacity,"textured":false})
			display.mesh.surface_set_material(i,mat)
		var collision=CollisionShape3D.new()
		if row.kind=="bench":
			var box=BoxShape3D.new();box.size=Vector3(1.7,.98,.46);collision.shape=box;collision.rotation.y=row.yaw;collision.position.y=.49
		else:
			var cylinder=CylinderShape3D.new();cylinder.radius=row.radius
			cylinder.height=1.0 if row.kind=="fountain" else (2.65 if row.kind=="column" else 4.1)
			collision.shape=cylinder;collision.position.y=cylinder.height*.5
		body.add_child(collision)
		if row.kind=="lamp":heritage_lamps.append(loc+Vector3.UP*4.06)
		furnishings.append({"source":row,"body":body,"mesh":display,"heightDelta":loc.y-row.sourceY})
