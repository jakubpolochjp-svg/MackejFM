extends SceneTree
# Confirm exact existing marking is still loaded in the actual game,
# unchanged in plan and above the measured floor.
func _init():call_deferred("run")
func cast(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.7,p-Vector3.UP*1.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.prepare_still(Vector3(560,-17,276));g.prioritize(Vector3(560,-17,276));await physics_frame;await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_paint_candidates.json"))
	var ref=g.assets.mesh("rubik81_cad_paint").surface_get_arrays(0)
	var mesh:MeshInstance3D=g.get_node("rubik50_cad_paint")
	var arr=mesh.mesh.surface_get_arrays(0);var vs:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var old:PackedVector3Array=ref[Mesh.ARRAY_VERTEX]
	var ids=arr[Mesh.ARRAY_INDEX];assert(ids==ref[Mesh.ARRAY_INDEX] and arr[Mesh.ARRAY_COLOR]==ref[Mesh.ARRAY_COLOR] and arr[Mesh.ARRAY_TEX_UV]==ref[Mesh.ARRAY_TEX_UV])
	assert(vs.size()==old.size())
	var allowed={};for r in data.vertices:allowed[int(r.index)]=true
	var changed=0;var fails=[];var offsets=[];var fallback=0;var maxdxz=0.
	for i in vs.size():
		var a=old[i];var b=vs[i];maxdxz=maxf(maxdxz,Vector2(a.x-b.x,a.z-b.z).length())
		if a!=b:
			if not allowed.has(i):fails.append(["unexpected vertex",i])
			changed+=1
	for r in data.vertices:
		var b=vs[int(r.index)];var h=cast(g,b);var y=0.
		if h.is_empty():
			var neighbors=[]
			for x in [-.01,0.,.01]:
				for z in [-.01,0.,.01]:
					if x==0. and z==0.:continue
					var k=cast(g,b+Vector3(x,0,z))
					if not k.is_empty():neighbors.append(k.position.y)
			if neighbors.size()!=8 or neighbors.max()-neighbors.min()>.001:fails.append(["unsupported",r.index]);continue
			for n in neighbors:y+=n
			y/=8.;fallback+=1
		else:y=h.position.y
		var d=b.y-y;offsets.append(d)
		if d<.030 or d>.034:fails.append(["mark elevation",r.index,d])
	print("RUBIK90 EAST CAD ",offsets.size()," vertices, ",changed," changed, ",fallback," numerical points, height ",offsets.min(),"..",offsets.max()," delta xz ",maxdxz," failures ",fails)
	g.queue_free();await process_frame
	quit(0 if fails.is_empty() and changed==233 and offsets.size()==717 and maxdxz==0. else 1)
