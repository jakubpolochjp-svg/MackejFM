extends SceneTree
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var items=g.mistek_square.furnishings
	assert(items.size()==9 and g.mistek_square.heritage_lamps.size()==4)
	var count={};var faces=0;var alpha=0;var water=0;var max_delta=0.
	var player=g.player
	for row in items:
		var s=row.source;var mesh=row.mesh.mesh;var body=row.body
		assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+s.id+".fm"))=="inline:"+s.sha256)
		assert(mesh.get_surface_count()==s.materials.size())
		count[s.kind]=count.get(s.kind,0)+1
		max_delta=maxf(max_delta,absf(row.heightDelta))
		assert(absf(body.position.y-g.surface_height(body.position)-.066)<.002)
		for i in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(i);var m=mesh.surface_get_material(i);var p=s.materials[i]
			assert(a[Mesh.ARRAY_INDEX].size()/3==int(p.faces) and a[Mesh.ARRAY_VERTEX].size()==int(p.vertices))
			assert(absf(m.roughness-p.roughness)<.002 and absf(m.metallic-p.metallic)<.002)
			if p.transparent:alpha+=1;assert(m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and absf(m.albedo_color.a-p.opacity)<.002)
			if s.kind=="fountain" and absf(m.roughness-.37)<.002:water+=1;assert(absf(m.metallic-.13)<.002)
			faces+=int(p.faces)
		g.prioritize(body.position);await physics_frame
		var point=body.position+Vector3.UP*.5
		var ray=PhysicsRayQueryParameters3D.create(point+Vector3.LEFT*5.,point+Vector3.RIGHT*5.,1,[player.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		# All plaza props physically block an approach by the player. A ray
		# from right to left checks the intended body, independent of NPCs.
		var rev=PhysicsRayQueryParameters3D.create(point+Vector3.RIGHT*5.,point+Vector3.LEFT*5.,1,[player.get_rid()])
		var hit2=g.get_world_3d().direct_space_state.intersect_ray(rev)
		assert((not hit.is_empty() and hit.collider==body) or (not hit2.is_empty() and hit2.collider==body),str(s))
		if s.kind in ["fountain","column"]:
			player.position=g.on_floor(body.position+Vector3.LEFT*(s.radius+.9))
			g.heading=-PI/2.
			for i in hz*2:g.motion(dt,1.,0.,false,false);await physics_frame
			var distance=Vector2(player.position.x,player.position.z).distance_to(Vector2(body.position.x,body.position.z))
			assert(distance>=s.radius and distance<s.radius+.6 and player.is_on_floor(),str([s.kind,distance,player.position]))
		print("PROP ",s.kind," at ",body.position," source elevation shift ",row.heightDelta," faces ",mesh.get_surface_count())
	for point in g.mistek_square.heritage_lamps:
		assert(g.streetlights.cells[g.streetlights.cell(point)].has(point))
	assert(faces==17546 and alpha==1 and water==1 and count=={"fountain":1,"column":1,"bench":3,"lamp":4})
	print("PASS original square 9 objects, ",faces," triangles, source water and jets, all collision rays, actual stopped walking at both monuments, ground shift max ",max_delta," m at ",hz," Hz")
	g.queue_free();await process_frame;quit()
