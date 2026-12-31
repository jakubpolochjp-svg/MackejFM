extends SceneTree
# Confirm exact packed source vertices AND actual body ray hits; separate S8/S10.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik70_original_support_qa.json"))
	# Source indices define the physical fixtures. The live visual S10 may
	# be locally clipped; the exact original file is deliberately preserved.
	var mesh=g.assets.mesh("rubik50_structures")
	var excluded=[g.player.get_rid(),g.car.get_rid()]
	if g.streetlights.has_node("RubikSO401SupportedMasts"):excluded.append(g.streetlights.get_node("RubikSO401SupportedMasts").get_rid())
	for name in ["RubikWestEndRails"]:
		if g.has_node(name):excluded.append(g.get_node(name).get_rid())
	var fails=[];var all_rays=0
	for row in report.surfaces:
		var s=int(row.surface);var name="RubikOriginalSupport%d"%s
		if not g.has_node(name):continue
		var body=g.get_node(name)
		var exact=FileAccess.get_file_as_bytes("res://world/rubik70_original_support_%d.fm"%s).to_vector3_array()
		var arrays=mesh.surface_get_arrays(s);var vertices=arrays[Mesh.ARRAY_VERTEX];var ix=arrays[Mesh.ARRAY_INDEX]
		var focus=Vector3.INF;var total=0;var newhits=0;var samelevel=0;var max_delta=0.;var max_source=0.
		for j in row.triangles.size():
			var i=int(row.triangles[j])*3
			var a=vertices[ix[i]];var b=vertices[ix[i+1]];var c=vertices[ix[i+2]]
			max_source=maxf(max_source,maxf(a.distance_to(exact[j*3]),maxf(b.distance_to(exact[j*3+1]),c.distance_to(exact[j*3+2]))))
			var center=(a+b+c)/3.
			if focus.distance_to(center)>8.:
				g.prioritize(center);await physics_frame;await physics_frame;focus=center
			for p in [center,(a+b+center)/3.,(b+c+center)/3.,(c+a+center)/3.]:
				var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.11,p-Vector3.UP*.12,5,excluded);q.hit_back_faces=true
				var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
				if h.is_empty():fails.append([s,i/3,"miss"]);continue
				var delta=absf(h.position.y-p.y);max_delta=maxf(max_delta,delta)
				if delta>.10:fails.append([s,i/3,delta,String(h.collider.name)])
				elif h.collider==body:newhits+=1
				else:samelevel+=1
		if max_source>.00001:fails.append([s,"visual mismatch",max_source])
		print("ORIGINAL SUPPORT ",s," source triangles ",row.triangleCount," rays ",total," added ",newhits," other near surface ",samelevel," max delta ",max_delta," exact visual vertex error ",max_source)
		all_rays+=total
	print("ORIGINAL SUPPORT MATRIX ",all_rays," failures ",fails.size()," examples ",fails.slice(0,20))
	quit(0 if fails.is_empty() else 1)
