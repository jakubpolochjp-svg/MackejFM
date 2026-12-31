extends SceneTree
# Confirm exact source plane and actual physical support of held shoulder
# fragments clipped outside all known continuous same-level route corridors.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik73_lower_shoulder_clipped_qa.json"))
	var mesh=g.get_node("RubikLegacyStructures/rubik50_shoulders").mesh
	var excluded=[g.player.get_rid(),g.car.get_rid()]
	var body=g.get_node("RubikLowerClippedSupport")
	var exact=FileAccess.get_file_as_bytes("res://world/rubik73_lower_shoulder_clipped.fm").to_vector3_array()
	var focus=Vector3.INF;var total=0;var newhits=0;var samelevel=0;var max_delta=0.;var max_source=0.;var fails=[]
	var arrays=mesh.surface_get_arrays(0);var vertices=arrays[Mesh.ARRAY_VERTEX];var ix=arrays[Mesh.ARRAY_INDEX]
	for row in report.rows:
		var i=int(row.triangle)*3;var a=vertices[ix[i]];var b=vertices[ix[i+1]];var c=vertices[ix[i+2]]
		var plane=Plane(a,b,c)
		for j in range(int(row.first),int(row.first)+int(row.triangleCount)):
			var v=exact[j*3];var w=exact[j*3+1];var u=exact[j*3+2]
			for p in [v,w,u]:
				max_source=maxf(max_source,absf(plane.distance_to(p)))
			var center=(v+w+u)/3.
			if focus.distance_to(center)>8.:
				g.prioritize(center);await physics_frame;await physics_frame;focus=center
			for p in [center,(v+w+center)/3.,(w+u+center)/3.,(u+v+center)/3.]:
				var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.11,p-Vector3.UP*.12,5,excluded);q.hit_back_faces=true
				var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
				if h.is_empty():fails.append([i/3,j,"miss"]);continue
				var delta=absf(h.position.y-p.y);max_delta=maxf(max_delta,delta)
				if delta>.10:fails.append([i/3,j,delta,String(h.collider.name)])
				elif h.collider==body:newhits+=1
				else:samelevel+=1
	if max_source>.0001:fails.append(["source plane",max_source])
	print("CLIPPED LOWER SUPPORT ",report.triangleCount," triangles ",total," rays ",newhits," new ",samelevel," original near, max delta ",max_delta," exact visual plane max error ",max_source," failures ",fails)
	quit(0 if fails.is_empty() else 1)
