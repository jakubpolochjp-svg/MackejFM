extends SceneTree
# Current real main-scene vehicle materials and two original interior
# liner insets. No collision, exterior mesh positions or routes changed.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik82_octestate_liner_repair.json"))
	assert(g.life.fleet.size()==4)
	for kind in ["fleet_octestate","fleet_octestate_near"]:
		var near=kind.ends_with("_near")
		var original=g.assets.mesh(kind)
		var repaired=g.life.fleet[0][int(near)]
		var old=original.surface_get_arrays(0);var new=repaired.surface_get_arrays(0)
		var a:PackedVector3Array=old[Mesh.ARRAY_VERTEX];var b:PackedVector3Array=new[Mesh.ARRAY_VERTEX]
		assert(a.size()==b.size() and old[Mesh.ARRAY_INDEX]==new[Mesh.ARRAY_INDEX] and old[Mesh.ARRAY_COLOR]==new[Mesh.ARRAY_COLOR] and old[Mesh.ARRAY_TEX_UV]==new[Mesh.ARRAY_TEX_UV])
		var changed=0
		for i in a.size():
			if a[i]!=b[i]:
				changed+=1
				assert(absf(a[i].x-b[i].x)<.00001 and absf(a[i].z-b[i].z)<.00001 and b[i].y<a[i].y)
		assert(changed==6)
		for r in report.models[kind].changedStationPositions:
			var p=Vector3(r.xyzAfter[0],r.xyzAfter[1],r.xyzAfter[2])
			assert(b[int(r.vertex)].distance_to(p)<.00001)
		print("ACTUAL FLEET MESH ",kind," exterior points unchanged ",a.size()-32," triangles ",old[Mesh.ARRAY_INDEX].size()/3," interior positions changed ",changed)
	var agent=g.life.make_car()
	var body=agent.root;var collider=body.get_child(0) as CollisionShape3D
	assert(collider.shape.size==Vector3(1.81,1.34,4.2))
	var code=(agent.view.material_override as ShaderMaterial).shader.code
	assert(code.contains("cull_disabled") and not code.contains("if(!FRONT_FACING)") and not code.contains("NORMAL=n"))
	assert(g.life.rubik_handoffs.size()==14)
	body.free()
	print("ACTUAL FLEET RUNTIME PASS unchanged vehicle collision box, complete four near/far types and exact local handoffs")
	g.queue_free();await process_frame;quit()
