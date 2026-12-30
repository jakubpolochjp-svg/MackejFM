extends SceneTree
# Confirm measured roof tiers, closed surface mesh, and no old fallback collision.
func _init():call_deferred("run")
func vertex_key(v:Vector3)->String:
	return str(Vector3i(roundi(v.x*100000.),roundi(v.y*100000.),roundi(v.z*100000.)))
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame;g.busy=true
	g.life.set_population_enabled(false)
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_measured_shells.fm"))
	var rec=d.blocks.block_12_12
	assert(rec.id=="BU.29276222" and rec.exclusiveBlock and rec.status=="MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING")
	assert(rec.legalIoU>.995 and rec.removedTriangles==40 and rec.retainedTriangles==0)
	assert(FileAccess.get_sha256("res://world/block_12_12.fm")==rec.beforeBlockSHA256)
	var focus=Vector3(rec.anchor[0],rec.anchor[1],rec.anchor[2])
	assert(await g.settle(focus));await physics_frame
	assert(not g.by_id.has(rec.id) and g.find_children("block_12_12","MeshInstance3D",true,false).is_empty(),"Old generic fallback still visible")
	assert(g.resident.has("BU.29276221") and g.resident.has("BU.29276223"),"Adjacent original models not loaded")
	var body=g.get_node("Measured_BU_29276222");assert(body.get_child_count()==2)
	var mesh=body.get_child(0).mesh;assert(mesh.get_surface_count()==5)
	var edges={};var faces=0
	for j in mesh.get_surface_count():
		var a=mesh.surface_get_arrays(j);var mat=mesh.surface_get_material(j)
		assert(mat is StandardMaterial3D and mat.albedo_texture!=null and mat.albedo_texture.get_width()==128)
		assert(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and mat.roughness>.85)
		var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		assert(ix.size()/3==int(rec.surfaceTriangles[j]));faces+=ix.size()/3
		for i in range(0,ix.size(),3):
			var keys=[vertex_key(v[ix[i]]),vertex_key(v[ix[i+1]]),vertex_key(v[ix[i+2]])]
			for k in 3:
				var pair=[keys[k],keys[(k+1)%3]];pair.sort();var key="|".join(pair)
				edges[key]=edges.get(key,0)+1
	assert(faces==70 and edges.size()==105 and edges.size()==int(rec.closedEdgeCount))
	for key in edges:assert(edges[key]==2,"Nonmanifold actual packed mesh "+key)
	var levels={}
	for probe in rec.roofProbes:
		var point=Vector3(probe.xz[0],0.,probe.xz[1]);point.y=g.surface_height(point)
		var q=PhysicsRayQueryParameters3D.create(point+Vector3.UP*30,point+Vector3.UP*.1,1,[g.player.get_rid(),g.car.get_rid()])
		var roof=g.get_world_3d().direct_space_state.intersect_ray(q)
		assert(not roof.is_empty() and roof.collider==body and absf(roof.position.y-float(probe.roofY))<.025,"Incorrect stepped roof "+str(probe)+" got "+str(roof))
		levels[probe.tier]=roof.position.y
	assert(levels.main-levels.terrace>5.9 and absf(levels.north-levels.terrace)<.5)
	var q=rec.wallProbeXZ;var start=Vector3(q[0][0],0.,q[0][1]);start.y=g.surface_height(start)+1.2
	var end=Vector3(q[1][0],start.y,q[1][1])
	g.prioritize(start);await physics_frame
	var wall=g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(start,end,1,[g.player.get_rid(),g.car.get_rid()]))
	assert(not wall.is_empty() and wall.collider==body and absf(wall.normal.y)<.2,"Missing physical wall "+str(wall))
	g.driving=false;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.player.position=g.on_floor(start);g.player.velocity=Vector3.ZERO
	var dir=end-start;dir.y=0.;dir=dir.normalized();g.heading=atan2(-dir.x,-dir.z)
	var hit=false
	for i in int(hz*2.):
		await physics_frame;g.stream(g.player.position);g.motion(1./hz,1.,0.,false,false)
		for j in g.player.get_slide_collision_count():
			if g.player.get_slide_collision(j).get_collider()==body and absf(g.player.get_slide_collision(j).get_normal().y)<.69:hit=true
		if hit:break
	assert(hit,"Actor passed through legal exterior wall")
	assert(await g.settle(Vector3(860,0,800)))
	assert(is_instance_valid(body) and body.get_child_count()==2)
	assert(await g.settle(focus));await physics_frame
	print("PASS Hasičská 3036 three physically distinct measured surfaces ",levels," 70 triangles/105 closed edges, 4 rays/1 blocked walk; old fallback gone, adjacent originals preserved; facade PENDING at ",hz," Hz")
	g.queue_free();await process_frame;quit()
