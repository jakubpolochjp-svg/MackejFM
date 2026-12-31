extends SceneTree
# Confirm actual rendered mesh mounted on existing exact floor, vertices and
# triangle-centroid rays; no colliders authored in paint node or player path.
func _init():call_deferred("run")
func cast(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.3,p-Vector3.UP*.3,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik84_north_paint_candidates.json"))
	var report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik84_north_paint_qa.json"))
	var node:MeshInstance3D=g.get_node("rubik84_north_paint");assert(node.get_child_count()==0 and node.visible)
	var arrays=node.mesh.surface_get_arrays(0);var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	assert(v.size()==100 and ix.size()==270)
	var fails=[];var checked=0;var min_offset=INF;var max_offset=-INF;var max_vertex_error=0.;var focus=Vector3.INF
	for j in v.size():
		var p=v[j];var src=data.verticesXZ[j];var e=Vector2(p.x,p.z).distance_to(Vector2(src[0],src[1]));max_vertex_error=maxf(max_vertex_error,e)
		if focus.distance_to(p)>4.:g.prioritize(p);await physics_frame;await physics_frame;focus=p
		var h=cast(g,p)
		if h.is_empty():fails.append(["vertex",j,"miss"]);continue
		var d=p.y-h.position.y;min_offset=minf(min_offset,d);max_offset=maxf(max_offset,d)
		if e>.0001 or absf(d-.028)>.001: fails.append(["vertex",j,e,d])
		checked+=1
	for i in range(0,ix.size(),3):
		var p=(v[ix[i]]+v[ix[i+1]]+v[ix[i+2]])/3.
		if focus.distance_to(p)>4.:g.prioritize(p);await physics_frame;await physics_frame;focus=p
		var h=cast(g,p)
		if h.is_empty():fails.append(["center",i,"miss"]);continue
		var d=p.y-h.position.y;min_offset=minf(min_offset,d);max_offset=maxf(max_offset,d)
		if d<.01 or d>.05:fails.append(["center",i,"offset",d])
		checked+=1
	print("NORTH PAINT ACTUAL ",report.dashes," dashes ",v.size()," vertices ",ix.size()/3," triangles; support ",checked," ray checks offset bounds ",min_offset," to ",max_offset," position error ",max_vertex_error," failures ",fails)
	g.queue_free();await process_frame
	quit(0 if checked==190 and fails.is_empty() else 1)
