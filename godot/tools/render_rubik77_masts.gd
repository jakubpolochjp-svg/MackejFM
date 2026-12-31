extends SceneTree
# Actual main-scene rendered signal masts and exact shaft/collider transforms.
func _init():call_deferred("run")
func floor_at(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.8,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var signals=g.get_node("RubikSignals");var checked=0;var saved=0;var max_delta=0.
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik77_mast_anchors.json"))
	for stand in signals.get_children():
		var body=stand.get_node("RubikMast_"+str(stand.name))
		var shape=body.get_child(0) as CollisionShape3D
		var shaft:MeshInstance3D=null
		for child in stand.get_children():
			if child is MeshInstance3D and child.mesh is CylinderMesh and is_equal_approx(child.mesh.height,3.55):shaft=child
		assert(shaft!=null and shaft.is_visible_in_tree())
		var delta=shape.global_position.distance_to(shaft.global_position);max_delta=maxf(max_delta,delta)
		assert(delta<.001 and absf(shaft.mesh.bottom_radius-shape.shape.radius)<.0001)
		checked+=1
		if not rows.anchors.any(func(a):return a.id==str(stand.name)):continue
		var p:Vector3=stand.position
		g.prioritize(p);await physics_frame;await physics_frame
		var front=-stand.global_basis.z
		var eye=Vector3.INF
		for radius in [4.1,3.8,3.4]:
			var sample=p+front*radius
			var h=floor_at(g,sample)
			if not h.is_empty():eye=h.position+Vector3.UP*1.65;break
		assert(eye!=Vector3.INF,"No supported camera floor")
		g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false)
		g.player.position=eye;g.player.hide()
		g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye
		g.camera.look_at(p+Vector3.UP*1.775,Vector3.UP)
		for j in 4:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty())
		assert(img.save_jpg("%s/07-mast-%s.jpg"%[folder,stand.name],.94)==OK)
		saved+=1
		print("ACTUAL SIGNAL MAST SCREEN ",stand.name," eye ",eye," shaft ",shaft.global_position," collider ",shape.global_position)
	assert(checked==6 and saved==4)
	print("ACTUAL SIGNAL MAST RENDERER ",DisplayServer.get_name()," ",RenderingServer.get_video_adapter_name()," / ",RenderingServer.get_current_rendering_method()," visible ",checked," exact aligned shaft/collider max delta ",max_delta," captured ",saved)
	g.queue_free();await process_frame;quit()
