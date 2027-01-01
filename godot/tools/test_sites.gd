extends SceneTree
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	game.busy=true
	await physics_frame
	var space=game.get_world_3d().direct_space_state
	for site in ["shell","mol","eurobit","albert","billa","parada","kb","capka"]:
		var mesh=game.get_node("site_"+site)
		assert(mesh.visible and mesh.mesh.get_surface_count()>0)
	for position in [Vector3(1523,0,724),Vector3(1362,0,864),Vector3.ZERO,Vector3(1523,0,724)]:
		game.prepare_still(position)
		await physics_frame
		await physics_frame
		if position.x!=1523:continue
		# The DOT shop occupies z=694.7 to 707.9. Former roof proxy blocked the whole driving aisle under the canopy.
		for offset in [-1.,0.,1.]:
			var a=Vector3(1523+offset,-17.35,710)
			var b=Vector3(1523+offset,-17.35,741)
			var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
			assert(hit.is_empty(),str(hit))
		var roof=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(1523,-10,724),Vector3(1523,-16,724),1))
		assert(not roof.is_empty() and roof.collider==game.get_node("site_shell_body"))
		var pole=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(1523,-16,728.12),Vector3(1516,-16,728.12),1))
		assert(not pole.is_empty() and pole.collider==roof.collider)
	print("PASS sites, Shell aisle, canopy, pump and reload")
	quit()
