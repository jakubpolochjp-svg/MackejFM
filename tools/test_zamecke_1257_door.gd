extends SceneTree
# Original frontage and collision remain; the duplicate visible door leaf is
# a small documented repair, not a new interior, building, or source geometry.
func _init():call_deferred("run")
func cast(g,a,b):
	var q=PhysicsRayQueryParameters3D.create(a,b,1,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false)
	var front=Vector3(5.75,2.171113,36.75);var outward=Vector3(.153,0.,-.988).normalized()
	var along=Vector3(-.988,0.,-.153).normalized()
	assert(await g.settle(front+outward*8.));await physics_frame
	var body=g.resident["BU.29274919"];var old:MeshInstance3D=body.get_child(0)
	var node:MeshInstance3D=body.get_node("Documented1257CenterDoor")
	assert(node!=null and int(g.by_id["BU.29274919"][5])==11498 and old.mesh.get_surface_count()==2)
	var source_mesh=g.assets.upload(g.assets.decode("BU.29274919"))
	var original=source_mesh.surface_get_arrays(0)
	var src=old.mesh.surface_get_arrays(0);var a=node.mesh.surface_get_arrays(0)
	assert(src[Mesh.ARRAY_VERTEX]==original[Mesh.ARRAY_VERTEX] and src[Mesh.ARRAY_INDEX]==original[Mesh.ARRAY_INDEX] and src[Mesh.ARRAY_NORMAL]==original[Mesh.ARRAY_NORMAL] and src[Mesh.ARRAY_TEX_UV2]==original[Mesh.ARRAY_TEX_UV2])
	var wanted={}
	for r in preload("res://zamecke_1257_door.gd").PLASTER_RUNS:
		for j in range(r[0],r[0]+r[1]):wanted[j]=true
	assert(wanted.size()==1039)
	var changed=0
	var sc:PackedColorArray=src[Mesh.ARRAY_COLOR];var oc:PackedColorArray=original[Mesh.ARRAY_COLOR]
	for j in sc.size():
		if wanted.has(j):
			assert(sc[j].is_equal_approx(Color8(233,232,226)))
			if not sc[j].is_equal_approx(oc[j]):changed+=1
		else:assert(sc[j].is_equal_approx(oc[j]),"protected original color "+str(j))
	assert(changed>900)
	# Exact roof geometry/texture remain unchanged; stage87 separately
	# checks the deliberate visual-only source winding/normals repair.
	var roof=old.mesh.surface_get_arrays(1);var original_roof=source_mesh.surface_get_arrays(1)
	for key in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:assert(roof[key]==original_roof[key])
	print("PASS 1257 exact facade source plane normalization, ",changed," changed vertices, 1039 selected, all protected source colors and roof geometry/material preserved")
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var c:PackedColorArray=a[Mesh.ARRAY_COLOR];var uv2:PackedVector2Array=a[Mesh.ARRAY_TEX_UV2];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	assert(p.size()==308 and idx.size()==516)
	var tags=0;var min_u=INF;var max_u=-INF;var min_d=INF;var max_d=-INF
	for k in p.size():
		var v=p[k]+body.position-front
		var u=v.dot(along);var d=v.dot(outward)
		min_u=minf(min_u,u);max_u=maxf(max_u,u);min_d=minf(min_d,d);max_d=maxf(max_d,d)
		assert(u>=-1.183 and u<=-.127 and d>=-.65 and d<=-.54 and p[k].y>=.139 and p[k].y<=2.641,"door must stay inside original opening/recess")
		if uv2[k].x>.001:tags+=1
	assert(tags==4)
	var hits=[]
	for t in [.35,1.15,2.35]:
		var point=front+along*(-.65)+Vector3.UP*t
		var hit=cast(g,point+outward*3.,point-outward*2.)
		assert(not hit.is_empty() and hit.collider==body,"original center door collision")
		hits.append(hit.position)
	node.hide();await physics_frame
	for i in 3:
		var point=front+along*(-.65)+Vector3.UP*[.35,1.15,2.35][i]
		var hit=cast(g,point+outward*3.,point-outward*2.)
		assert(not hit.is_empty() and hit.collider==body and hit.position.distance_to(hits[i])<.00001)
	node.show()
	print("PASS 1257 exact door visual copy 172 triangles 308 vertices 4 original glass tags; original collision unchanged 3 rays; ",hz," Hz; u ",min_u,"..",max_u," depth ",min_d,"..",max_d)
	g.queue_free();await process_frame;quit()
