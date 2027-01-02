extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	g.life.set_population_enabled(false)
	for key in g.city_sites.RANGES:
		var mesh=g.assets.mesh(key)
		var a=mesh.surface_get_arrays(0)
		var u=a[Mesh.ARRAY_TEX_UV2]
		var ix=a[Mesh.ARRAY_INDEX]
		var hidden=0
		for i in range(0,ix.size(),3):
			var slot=u[ix[i]].x
			assert(slot==u[ix[i+1]].x and slot==u[ix[i+2]].x,key)
			if slot==g.city_sites.SLOT:hidden+=1
		assert(hidden>0)
	var probes={"richtr":[466.6,715.44],"kb":[499.98,811.51],"nadrazi":[479.47,865.56],"mcd":[129.08,488.03],"kovarna":[1136.33,910.6],"adria":[1114.65,952.7]}
	for key in probes:
		var pos=probes[key]
		var p=Vector3(pos[0],0,pos[1])
		assert(await g.settle(p))
		await physics_frame
		p.y=g.surface_height(p)
		var body=g.get_node("site_"+key)
		var box=body.mesh.get_aabb()
		assert(body.visible and box.size.x>3 and box.size.z>1 and body.mesh.get_surface_count()>=2)
		if key!="adria":assert(box.position.y<p.y+.05 and box.end.y>p.y+4,key)
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*45,p+Vector3.UP,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		assert(not hit.is_empty() and hit.position.y>p.y+3,key)
		assert(g.replacement_mask.get_pixel(g.city_sites.SLOT,0).r>.5)
	g.city_sites.tick(0.,0.)
	assert(not g.city_sites.strip.visible)
	g.city_sites.tick(1.,1.)
	var old=g.city_sites.led.emission
	g.city_sites.tick(5.,1.)
	assert(g.city_sites.strip.visible and old!=g.city_sites.led.emission)
	print("PASS landmark collisions, masks, arena LEDs")
	g.queue_free()
	await process_frame
	quit()
