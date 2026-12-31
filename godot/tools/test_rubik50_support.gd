extends SceneTree
# Confirm physical support over the authoritative slab and documented walkable
# polygons; independent ray grid plus lack of old obstacles.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);g.busy=true;await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik50_cad_qa.json"))
	g.prioritize(Vector3(540,-16,295));await physics_frame
	var total=0;var missing=0;var off=0;var maxerr=0.
	for row in data.floorChecks:
		var p=Vector3(row[0],row[1],row[2])
		var query=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.65,p-Vector3.UP*.70,5,[g.player.get_rid(),g.car.get_rid()])
		query.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(query)
		total+=1
		if hit.is_empty():
			missing+=1
			if missing<=20:print("FLOOR MISS ",p)
		else:
			var err=absf(hit.position.y-p.y);maxerr=maxf(maxerr,err)
			if err>.45:off+=1
	var old=g.get_node("RubikLegacyStructures").get_node("rubik50_structures")
	assert(old.mesh.get_surface_count()==15 and g.get_node("RubikLegacyPlate").has_node("rubik50_top_repair"))
	assert(g.has_node("rubik50_cad_paint"))
	var raw=FileAccess.get_file_as_bytes("res://world/lights.fm").size()/16
	var new=FileAccess.get_file_as_bytes("res://world/rubik50_lights.fm").size()/16
	var renew=0
	if FileAccess.file_exists("res://tools/rubik60_lighting_support.json"):
		var data60=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik60_lighting_support.json"))
		renew=data60.removedOldGeneric.size()
		var count60=int(data60.fixtureCount)
		if FileAccess.file_exists("res://tools/rubik63_lighting_end_extensions.json"):
			var e63=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_lighting_end_extensions.json"))
			renew+=e63.removedOldGeneric.size();count60+=int(e63.fixtureCount)
		if FileAccess.file_exists("res://tools/rubik65_lighting_coping_extension.json"):
			var e65=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik65_lighting_coping_extension.json"))
			count60+=int(e65.fixtureCount)
		assert(g.streetlights.rubik_design_count==count60)
	assert(raw-new==6 and g.streetlights.count==new-renew)
	print("SUPPORT probes ",total," missing ",missing," deviations over .45m ",off," maxhit ",maxerr," light poles removed ",raw-new+renew)
	g.queue_free();await process_frame
	quit(0 if missing==0 and off==0 else 1)
