extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	var square=g.mistek_square
	assert(square.valid and square.arcades!=null)
	var pavement=square.arcades
	assert(pavement.material_override.get_shader_parameter("arcade"))
	assert(not square.surface.material_override.get_shader_parameter("arcade"))
	assert(pavement.material_override.get_shader_parameter("street_detail")==square.surface.material_override.get_shader_parameter("street_detail"))
	assert(pavement.mesh.get_surface_count()==1 and pavement.get_child_count()==0)
	var arrays=pavement.mesh.surface_get_arrays(0)
	var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var area:=0.
	var max_gap:=0.
	for point in v:assert(absf(point.y-g.surface_height(point)-.065)<.002)
	for i in range(0,ix.size(),3):
		var a:=v[ix[i]]
		var b:=v[ix[i+1]]
		var c:=v[ix[i+2]]
		area+=absf((b-a).cross(c-a).y)*.5
		var p:=(a+b+c)/3.
		max_gap=maxf(max_gap,absf(p.y-g.surface_height(p)-.065))
		assert(not Geometry2D.is_point_in_polygon(Vector2(p.x,p.z),square.polygon))
	print("PAVING ",area," m2, ",ix.size()/3," triangles, max height error ",max_gap)
	assert(absf(area-785.043)<.12 and max_gap<.005)
	print("PASS arcade paving, terrain, material sharing and plaza boundary")
	g.queue_free()
	await process_frame
	quit()
