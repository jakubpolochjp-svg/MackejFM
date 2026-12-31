extends SceneTree
# Audit actual original rendered asphalt shoulder (surface10), plus horizontal
# coping faces (surface8). Never add physical faces solely from a visual mesh
# without measuring existing collision and route clearance.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	# Source indices define the physical fixtures. The live visual S10 may
	# be locally clipped; the exact original file is deliberately preserved.
	var mesh=g.assets.mesh("rubik50_structures")
	var rows=[];var focus=Vector3.INF;var total=0;var holes=0
	# Exclude actual masts and rails from downward support audit only. Their
	# physical tests remain separate; this is a floor-plane diagnostic.
	var excluded=[g.player.get_rid(),g.car.get_rid()]
	if g.streetlights.has_node("RubikSO401SupportedMasts"):excluded.append(g.streetlights.get_node("RubikSO401SupportedMasts").get_rid())
	for name in ["RubikWestEndRails"]:
		if g.has_node(name):excluded.append(g.get_node(name).get_rid())
	for s in [10,8]:
		var data=mesh.surface_get_arrays(s);var vertices=data[Mesh.ARRAY_VERTEX];var ix=data[Mesh.ARRAY_INDEX]
		for i in range(0,ix.size(),3):
			var a=vertices[ix[i]];var b=vertices[ix[i+1]];var c=vertices[ix[i+2]]
			var normal=(b-a).cross(c-a);var area=normal.length()*.5
			if area<.0005 or absf(normal.normalized().y)<.85:continue
			var center=(a+b+c)/3.
			if focus.distance_to(center)>8.:
				g.prioritize(center);await physics_frame;await physics_frame;focus=center
			var misses=0;var below=0;var above=0;var max_down=0.;var max_up=0.;var evidence=[]
			for p in [center,(a+b+center)/3.,(b+c+center)/3.,(c+a+center)/3.]:
				var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.3,p-Vector3.UP*.8,5,excluded);q.hit_back_faces=true
				var h=g.get_world_3d().direct_space_state.intersect_ray(q);total+=1
				if h.is_empty():misses+=1;evidence.append(null)
				else:
					var v=h.position.y-p.y;max_down=maxf(max_down,-v);max_up=maxf(max_up,v);evidence.append(v)
					if v<-.10:below+=1
					if v>.10:above+=1
			if misses+below>0:holes+=1
			rows.append({"surface":s,"triangle":i/3,"center":[center.x,center.y,center.z],"area":area,"misses":misses,"below":below,"above":above,"maxDown":max_down,"maxUp":max_up,"samples":evidence})
	var out=FileAccess.open("user://rubik69_original_coping_support.json",FileAccess.WRITE);out.store_string(JSON.stringify({"rows":rows,"rayCount":total,"suspectFaces":holes}))
	print("COPING AUDIT ",rows.size()," horizontal faces ",total," rays ",holes," potential unsupported")
	quit()
