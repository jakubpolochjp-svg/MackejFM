extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/html_soud_meta.fm")).objects[0]
	var owner=g.get_node("SoudLegalBlock")
	var fallback=owner.get_node("block_12_18")
	var display=owner.get_node(data.id)
	assert(not fallback.visible and display.visible)
	assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/"+data.id+".fm"))=="inline:"+data.sha256)
	var coll=null
	for c in owner.get_children():
		if c is CollisionShape3D:coll=c.shape
	assert(coll is ConcavePolygonShape3D)
	assert(coll.get_faces()==fallback.mesh.create_trimesh_shape().get_faces(),"original fallback collision exact")
	var count=0;var textured=0
	for i in display.mesh.get_surface_count():
		var a=display.mesh.surface_get_arrays(i);var m=display.mesh.surface_get_material(i);var p=data.materials[i]
		assert(a[Mesh.ARRAY_INDEX].size()/3==int(p.faces) and a[Mesh.ARRAY_VERTEX].size()==int(p.vertices))
		assert((m.albedo_texture!=null)==p.textured)
		if p.textured:textured+=1
		count+=int(p.faces)
	assert(count==int(data.runtimeFaces) and count==3683 and textured==3)
	# Exact original block collision is retained despite rendering a different
	# authentic source exterior. Sample six nondegenerate exterior wall faces.
	var a=fallback.mesh.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var samples=0
	for i in range(0,ix.size(),3):
		var p=(v[ix[i]]+v[ix[i+1]]+v[ix[i+2]])/3.
		var n=(v[ix[i+1]]-v[ix[i]]).cross(v[ix[i+2]]-v[ix[i]]).normalized()
		if absf(n.y)>.2 or p.y-g.surface_height(p)<.7:continue
		g.prioritize(p);await physics_frame
		var ray=PhysicsRayQueryParameters3D.create(p+n*.2,p-n*.2,1,[g.player.get_rid(),g.car.get_rid()])
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if not hit.is_empty() and hit.collider==owner:samples+=1
		if samples>=6:break
	assert(samples>=6)
	print("PASS exact original court exterior ",count," faces including dormers, ",textured," textures, original legal mesh collider unchanged, ",samples," wall probes")
	g.queue_free();await process_frame;quit()
