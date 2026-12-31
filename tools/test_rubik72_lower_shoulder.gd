extends SceneTree
# Confirm exact existing visible lower concrete strips against packed body and
# actual support. No claim about the held near-route conflicting surfaces.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik72_lower_shoulder_qa.json"))
	var mesh=g.get_node("RubikLegacyStructures/rubik50_shoulders").mesh
	var excluded=[g.player.get_rid(),g.car.get_rid()]
	if g.streetlights.has_node("RubikSO401SupportedMasts"):excluded.append(g.streetlights.get_node("RubikSO401SupportedMasts").get_rid())
	for name in ["RubikWestEndRails"]:
		if g.has_node(name):excluded.append(g.get_node(name).get_rid())
	var body=g.get_node("RubikLowerShoulderSupport")
	var exact=FileAccess.get_file_as_bytes("res://world/rubik72_lower_shoulder_collision.fm").to_vector3_array()
	var focus=Vector3.INF;var total=0;var newhits=0;var samelevel=0;var max_delta=0.;var max_source=0.;var fails=[]
	for j in report.rows.size():
		var row=report.rows[j];var arrays=mesh.surface_get_arrays(int(row.surface));var vertices=arrays[Mesh.ARRAY_VERTEX];var ix=arrays[Mesh.ARRAY_INDEX]
		var i=int(row.triangle)*3;var a=vertices[ix[i]];var b=vertices[ix[i+1]];var c=vertices[ix[i+2]]
		max_source=maxf(max_source,maxf(a.distance_to(exact[j*3]),maxf(b.distance_to(exact[j*3+1]),c.distance_to(exact[j*3+2]))))
		var center=(a+b+c)/3.
		if focus.distance_to(center)>8.:
			g.prioritize(center);await physics_frame;await physics_frame;focus=center
		for p in [center,(a+b+center)/3.,(b+c+center)/3.,(c+a+center)/3.]:
			var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.11,p-Vector3.UP*.12,5,excluded);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
			if h.is_empty():fails.append([i/3,"miss"]);continue
			var delta=absf(h.position.y-p.y);max_delta=maxf(max_delta,delta)
			if delta>.10:fails.append([i/3,delta,String(h.collider.name)])
			elif h.collider==body:newhits+=1
			else:samelevel+=1
	if max_source>.00001:fails.append(["visual mismatch",max_source])
	print("LOWER SHOULDER SUPPORT ",report.triangleCount," triangles ",total," rays ",newhits," new ",samelevel," original near, max delta ",max_delta," exact visual vertex error ",max_source," failures ",fails)
	quit(0 if fails.is_empty() else 1)
