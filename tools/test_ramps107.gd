extends SceneTree
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	g.busy=true
	await physics_frame
	var ramps=JSON.parse_string(FileAccess.get_file_as_string("res://world/ramp_checks.fm"))
	var space=g.get_world_3d().direct_space_state
	var span=g.get_node("FrydaBridge")
	var n=0
	for key in ramps:
		for pair in ramps[key]:
			var p=Vector3(pair[0][0],pair[0][1],pair[0][2])
			var edge=Vector3(pair[1][0],pair[1][1],pair[1][2])
			var normal=(edge-p).normalized()
			var deck=g.bridge_at(p+Vector3.UP*.12)
			assert(not deck.is_empty() and absf(deck.position.y-p.y)<.2,str(key,p,deck))
			var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.64,edge+normal*.4+Vector3.UP*.64,4))
			assert(not hit.is_empty() and hit.collider==span and hit.position.distance_to(p+Vector3.UP*.64)>2.35,str(key,p,hit))
			n+=1
	assert(ramps.size()==4 and n>60)
	print("PASS ramps ",n," deck and rail probes")
	g.queue_free()
	await process_frame
	quit()
