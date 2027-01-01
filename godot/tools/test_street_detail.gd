extends SceneTree
func _init():call_deferred("run")

func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	var tex=preload("res://street_detail.gd").coefficients
	assert(tex!=null and tex.get_width()==512 and tex.get_height()==512)
	# Headless servers may not support texture readback.
	var materials=[game.mistek_square.surface.material_override,game.terrain.far_material]
	assert(game.mistek_square.valid)
	for tile in game.region.tiles.values():materials.append(tile.material_override)
	for node in game.east.get_children():
		if node is MeshInstance3D:materials.append(node.material_override)
	for entry in game.terrain_patches.values():
		var patch=entry.node
		assert(patch.surface_material.get_shader_parameter("detail_origin")==patch.rect.position-patch.SOURCE_ORIGIN)
		materials.append(patch.surface_material)
	for point in [Vector3(2,0,13),Vector3(-451,0,1147),Vector3(570,0,359),Vector3(2,0,13)]:
		assert(await game.settle(point))
		for tile in game.terrain.instances:materials.append(tile.material_override)
	for mat in materials:assert(mat.get_shader_parameter("street_detail")==tex)
	assert(game.terrain_patches.size()>=10)
	print("PASS street detail ",materials.size()," bindings, ",game.terrain_patches.size()," patches, one shared texture after reload")
	game.queue_free()
	await process_frame
	quit()
