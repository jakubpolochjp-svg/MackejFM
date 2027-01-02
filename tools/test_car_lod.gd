extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.reset()
	var garage=g.garage
	var far=garage.car_far
	var other=garage.spare_far
	assert(far.mesh==other.mesh and far.mesh==g.life.fleet[g.life.TYPES.find("octestate")][0])
	assert(far.mesh.surface_get_array_index_len(0)<g.chassis.mesh.surface_get_array_index_len(0)+g.chassis.mesh.surface_get_array_index_len(1))
	for pair in [[far,[g.chassis]+g.wheels],[other,[garage.parked_shell]+garage.spare_wheels]]:
		assert(pair[0].visibility_range_begin==46. and pair[0].visibility_range_begin_margin==5.)
		for child in pair[1]:assert(child.get_node(child.visibility_parent)==pair[0])
	var blue=far.material_override.get_shader_parameter("paint")
	var olive=other.material_override.get_shader_parameter("paint")
	assert(blue!=olive)
	g.player.position=garage.parked.position+Vector3(0,0,1.8)
	g.interact()
	assert(g.driving and garage.electric)
	assert(far.material_override.get_shader_parameter("paint")==olive)
	assert(other.material_override.get_shader_parameter("paint")==blue)
	g.reset()
	g.set_motorcycle(true)
	assert(not far.visible and other.visible and not g.chassis.visible)
	g.set_motorcycle(false)
	assert(far.visible and g.chassis.visible)
	g.race()
	assert(g.drift.active and not far.visible and other.visible)
	for child in g.drift.parked.get_children():
		if child is MeshInstance3D:assert(child.visibility_parent.is_empty())
	g.reset()
	assert(far.visible and other.visible and not garage.electric)
	print("PASS car LOD dependencies, shared mesh, paint swap, motorcycle, drift and reset")
	g.queue_free()
	await process_frame
	quit()
