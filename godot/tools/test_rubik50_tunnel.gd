extends SceneTree
# Every previously open portal-side seam is now blocked by solid concrete.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);g.busy=true;await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik50_tunnel_qa.json"))
	var structure=g.get_node("RubikLegacyStructures")
	assert(structure.has_node("rubik50_portal_joins"))
	var sig=g.get_node("RubikSignals");assert(not sig.has_node("westRamp") and not sig.has_node("eastRamp"))
	var count=0
	for row in data.joins:
		var a=Vector3(row.bottoms[0][0],0.,row.bottoms[0][2]);var b=Vector3(row.bottoms[1][0],0.,row.bottoms[1][2])
		var mid=(a+b)*.5;var v=(b-a).normalized();var side=Vector3(-v.z,0,v.x)
		for height in [-23.1,-21.5,-19.2,-17.85]:
			var p=mid;p.y=height
			var ray=PhysicsRayQueryParameters3D.create(p-side*.9,p+side*.9,1,[g.player.get_rid(),g.car.get_rid()])
			ray.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
			assert(not hit.is_empty() and hit.collider==structure,"open seam "+str(row.portal)+" "+str(row.side)+" "+str(height))
			count+=1
	print("PASS ",count," continuous portal wall collision rays; central island signal poles absent")
	g.queue_free();await process_frame;quit()
