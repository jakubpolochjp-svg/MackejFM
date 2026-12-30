extends SceneTree
func _init():call_deferred("run")
func v(a):return Vector3(a[0],a[1],a[2])
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/magistrat_html_meta.fm"))
	assert(g.assets.inline_key(FileAccess.get_file_as_bytes("res://world/magistrat_html_overlay.fm"))=="inline:"+data.overlaySHA256)
	var mesh=g.get_node("magistrat_html_overlay").mesh
	assert(mesh.get_surface_count()==16)
	var faces=0;var textured=0;var alpha=0
	for i in mesh.get_surface_count():
		var a=mesh.surface_get_arrays(i);var m=mesh.surface_get_material(i);var src=data.materials[i]
		assert(a[Mesh.ARRAY_INDEX].size()/3==int(src.faces) and a[Mesh.ARRAY_VERTEX].size()==int(src.vertexCount))
		faces+=int(src.faces)
		assert((m.albedo_texture!=null)==src.textured)
		if m.albedo_texture!=null:textured+=1
		if m.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA:alpha+=1;assert(src.transparent and m.albedo_texture.get_image().detect_alpha()!=Image.ALPHA_NONE)
	assert(faces==4334 and faces==int(data.runtimeTriangles) and textured==4 and alpha==1)
	var bottom=v(data.steps.bottom);var landing=v(data.steps.landing);var door=v(data.steps.doorSide);var approach=(landing-bottom);approach.y=0.;approach=approach.normalized()
	g.prioritize(bottom);await physics_frame
	for i in 12:await physics_frame
	for p in [bottom.lerp(landing,.3),bottom.lerp(landing,.7),landing.lerp(door,.3)]:
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.35,p-Vector3.UP*.35,1)
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		print("STAIR SAMPLE ",p," hit ",hit)
		assert(not hit.is_empty() and hit.collider.name=="MagistratExteriorSteps" and absf(hit.position.y-p.y)<.06)
	g.player.position=g.on_floor(bottom-approach*.8);g.heading=atan2(-approach.x,-approach.z)
	for i in 20:g.motion(dt,0.,0.,false,false);await physics_frame
	var start=g.player.position
	for i in (hz*5):
		if Vector2(g.player.position.x,g.player.position.z).distance_to(Vector2(landing.x,landing.z))<.32:break
		g.motion(dt,1.,0.,false,false);await physics_frame
	print("WALK start ",start," end ",g.player.position," landing ",landing," floor ",g.player.is_on_floor())
	for i in g.player.get_slide_collision_count():
		var c=g.player.get_slide_collision(i);print("CONTACT ",c.get_collider().name," ",c.get_normal())
	assert(g.player.position.y>bottom.y+.85 and g.player.is_on_floor() and Vector2(g.player.position.x,g.player.position.z).distance_to(Vector2(landing.x,landing.z))<.35)
	print("PASS original Magistrat exterior ",faces," faces, ",textured," textures, transparent sign and actual climb ",g.player.position.y-start.y," m at ",hz," Hz")
	g.queue_free();await process_frame;quit()
