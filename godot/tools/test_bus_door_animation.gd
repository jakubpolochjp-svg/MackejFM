extends SceneTree
# Source-based door geometry is shared and moves in both directions. Export
# actual near bus mesh and door positions for clearly labeled QA previews.
func _init():call_deferred("run")
func dump_mesh(mesh:Mesh,transform:Transform3D):
	var surfaces=[]
	for i in mesh.get_surface_count():
		var a=mesh.surface_get_arrays(i);var points=[];var ids=[]
		for p in a[Mesh.ARRAY_VERTEX]:
			var q=transform*p;points.append([q.x,q.y,q.z])
		for j in a[Mesh.ARRAY_INDEX]:ids.append(j)
		var m=mesh.surface_get_material(i)
		surfaces.append({"points":points,"indices":ids,"color":[m.albedo_color.r,m.albedo_color.g,m.albedo_color.b,m.albedo_color.a]})
	return surfaces
func run():
	var bus=load("res://bus_model.gd").new();root.add_child(bus);assert(bus.initialize("309",Color("3a9a46"),"Ostravská",true))
	var doors=bus.door_animation;assert(doors.leaves.size()==6)
	var shared=doors.leaves[0].node.mesh
	for leaf in doors.leaves:assert(leaf.node.mesh==shared)
	var trace=[]
	for fraction in [0.,1.,0.]:
		bus.set_doors(fraction)
		for leaf in doors.leaves:
			assert(absf(leaf.node.position.x-leaf.home.x-.12*fraction)<.0001)
			assert(absf(leaf.node.position.z-leaf.home.z-leaf.side*.42*fraction)<.0001)
		if OS.get_environment("BUS_DOOR_TRACE")!="":
			var data=dump_mesh(bus.mesh.mesh,bus.mesh.transform)
			for leaf in doors.leaves:data.append_array(dump_mesh(shared,leaf.node.transform))
			trace.append({"fraction":fraction,"surfaces":data})
	if not OS.get_environment("BUS_DOOR_TRACE").is_empty():
		var f=FileAccess.open(OS.get_environment("BUS_DOOR_TRACE"),FileAccess.WRITE);f.store_string(JSON.stringify(trace));f.close()
	print("PASS six shared door leaves .42m travel each, .12m outward, .84m opening, exact close")
	bus.queue_free();await process_frame;quit()
