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
	var bounds=Rect2(polygon[0],Vector2.ZERO)
	for p in polygon:bounds=bounds.expand(p)
	var vertices=PackedVector3Array();var normals=PackedVector3Array();var indices=PackedInt32Array()
	for x in range(floori(bounds.position.x/2.)*2,ceili(bounds.end.x/2.)*2,2):
		for z in range(floori(bounds.position.y/2.)*2,ceili(bounds.end.y/2.)*2,2):
			var tile=PackedVector2Array([Vector2(x,z),Vector2(x+2,z),Vector2(x+2,z+2),Vector2(x,z+2)])
			for piece in Geometry2D.intersect_polygons(polygon,tile):
				if piece.size()<3:continue
				var tris=Geometry2D.triangulate_polygon(piece)
				if tris.is_empty():continue
				mesh_area_m2+=area(piece)
				var first=vertices.size()
				for p in piece:
					var world=Vector3(p.x,0,p.y);world.y=game.surface_height(world)+.065
					vertices.append(world);normals.append(Vector3.UP)
				for i in tris:indices.append(first+i)
	if vertices.is_empty() or absf(mesh_area_m2-area_m2)>.12:return false
	var arrays=[];arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices;arrays[Mesh.ARRAY_NORMAL]=normals;arrays[Mesh.ARRAY_INDEX]=indices
	var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	surface=MeshInstance3D.new();surface.mesh=mesh
	var material=ShaderMaterial.new();material.shader=preload("res://mistek_square.gdshader");surface.material_override=material
	surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	surface.visibility_range_end=210.;surface.visibility_range_end_margin=15.
	add_child(surface);valid=true;return true
