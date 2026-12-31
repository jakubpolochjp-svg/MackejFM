extends SceneTree
# Original stage50 lower-side visible concrete strips were visual-only.
# Measure the actual main-scene floor across every horizontal strip triangle,
# excluding the nearby rail solely for diagnostic surface support.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var node=g.get_node("RubikLegacyStructures/rubik50_shoulders")
	var mesh=node.mesh;var rows=[];var focus=Vector3.INF;var total=0;var holes=0
	var excluded=[g.player.get_rid(),g.car.get_rid()]
	if g.streetlights.has_node("RubikSO401SupportedMasts"):excluded.append(g.streetlights.get_node("RubikSO401SupportedMasts").get_rid())
	for name in ["RubikWestEndRails"]:
		if g.has_node(name):excluded.append(g.get_node(name).get_rid())
	for s in mesh.get_surface_count():
		var data=mesh.surface_get_arrays(s);var vertices=data[Mesh.ARRAY_VERTEX];var ix=data[Mesh.ARRAY_INDEX]
		for i in range(0,ix.size(),3):
			var a=vertices[ix[i]];var b=vertices[ix[i+1]];var c=vertices[ix[i+2]]
			var normal=(b-a).cross(c-a);var area=normal.length()*.5
			if area<.0005 or absf(normal.normalized().y)<.75:continue
			var center=(a+b+c)/3.
			if focus.distance_to(center)>8.:
				g.prioritize(center);await physics_frame;await physics_frame;focus=center
			var misses=0;var below=0;var above=0;var max_down=0.;var max_up=0.;var evidence=[];var names=[]
			for p in [center,(a+b+center)/3.,(b+c+center)/3.,(c+a+center)/3.]:
				var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.3,p-Vector3.UP*.8,5,excluded);q.hit_back_faces=true
				var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
				if h.is_empty():misses+=1;evidence.append(null);names.append(null)
				else:
					var v=h.position.y-p.y;max_down=maxf(max_down,-v);max_up=maxf(max_up,v);evidence.append(v);names.append(String(h.collider.name))
					if v<-.10:below+=1
					if v>.10:above+=1
			if misses+below>0:holes+=1
			rows.append({"surface":s,"triangle":i/3,"center":[center.x,center.y,center.z],"area":area,"misses":misses,"below":below,"above":above,"maxDown":max_down,"maxUp":max_up,"samples":evidence,"colliders":names})
	var out=FileAccess.open("user://rubik72_lower_shoulder_support.json",FileAccess.WRITE);out.store_string(JSON.stringify({"rows":rows,"rayCount":total,"suspectFaces":holes}))
	print("LOWER SHOULDER AUDIT ",rows.size()," horizontal faces ",total," rays ",holes," potential unsupported")
	quit()
