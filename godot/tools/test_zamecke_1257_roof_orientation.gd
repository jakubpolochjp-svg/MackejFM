extends SceneTree
# Original visual vertex position/color/UV and actual building collision are
# immutable. Only exact backwards-facing roof triangle normals/winding change.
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
	assert(await g.settle(front+outward*8.));await physics_frame
	var body=g.resident["BU.29274919"];var inst:MeshInstance3D=body.get_child(0)
	var srcparts=g.assets.decode("BU.29274919")
	var ref=g.assets.upload(preload("res://zamecke_1257_door.gd").visual_parts(srcparts))
	var actual=inst.mesh
	assert(actual.get_surface_count()==2 and actual.get_aabb().is_equal_approx(ref.get_aabb()))
	var a=actual.surface_get_arrays(1);var b=ref.surface_get_arrays(1)
	for key in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:assert(a[key]==b[key])
	var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var bn:PackedVector3Array=b[Mesh.ARRAY_NORMAL]
	var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var bi:PackedInt32Array=b[Mesh.ARRAY_INDEX]
	assert(v.size()==6570 and ix.size()==2192*3)
	var triangles=0;var vertices=0;var chosen={}
	for k in range(0,ix.size(),3):
		assert(ix[k]==bi[k])
		if ix[k+1]==bi[k+2] and ix[k+2]==bi[k+1] and ix[k+1]!=bi[k+1]:
			triangles+=1
			for i in 3:chosen[ix[k+i]]=true
			var gn=(v[ix[k+1]]-v[ix[k]]).cross(v[ix[k+2]]-v[ix[k]]).normalized()
			assert(gn.y<-.8 and n[ix[k]].y>.8 and n[ix[k+1]].y>.8 and n[ix[k+2]].y>.8)
		else:assert(ix[k+1]==bi[k+1] and ix[k+2]==bi[k+2])
	for i in n.size():
		if chosen.has(i):
			assert(n[i].dot(bn[i])<-.999)
			vertices+=1
		else:assert(n[i].dot(bn[i])>.999)
	assert(triangles==1106 and vertices==3314)
	var ma:StandardMaterial3D=actual.surface_get_material(1);var mb:StandardMaterial3D=ref.surface_get_material(1)
	assert(ma.albedo_texture!=null and mb.albedo_texture!=null)
	var ia=ma.albedo_texture.get_image();var ib=mb.albedo_texture.get_image()
	assert(ia.get_size()==ib.get_size() and ia.get_data()==ib.get_data() and ma.roughness==mb.roughness and ma.metallic==mb.metallic and ma.cull_mode==mb.cull_mode)
	# Exact original part0 corrected façade and visual door remain unchanged.
	var pa=actual.surface_get_arrays(0);var pb=ref.surface_get_arrays(0)
	for key in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_COLOR,Mesh.ARRAY_INDEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:assert(pa[key]==pb[key])
	assert(body.has_node("Documented1257CenterDoor"))
	# Actual solid collision at exterior remains tied to same original body,
	# not to visual roof. It is untouched when only the visual mesh changes.
	var hit=cast(g,front+outward*3.+Vector3.UP*1.35,front-outward*2.+Vector3.UP*1.35)
	assert(not hit.is_empty() and hit.collider==body)
	inst.mesh=ref;await physics_frame
	var hit2=cast(g,front+outward*3.+Vector3.UP*1.35,front-outward*2.+Vector3.UP*1.35)
	assert(not hit2.is_empty() and hit2.collider==body and hit2.position.distance_to(hit.position)<.00001)
	print("PASS 1257 roof orientation ",triangles," exact triangles, ",vertices," normals, untouched positions UV and material, same solid exterior collision; ",hz," Hz")
	g.queue_free();await process_frame;quit()
