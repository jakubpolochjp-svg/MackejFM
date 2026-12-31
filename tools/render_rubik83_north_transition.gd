extends SceneTree
# Actual main scene, same-camera shader A/B, both source mask and conservative
# extension. Nothing placed in the scene for the render.
func _init():call_deferred("run")
func floor_at(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*2.,p-Vector3.UP*2.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var mat:ShaderMaterial=g.region.tiles.values()[0].material_override
	var new_mask=mat.get_shader_parameter("rubik_north_road_mask")
	var new_origin=mat.get_shader_parameter("rubik_north_road_origin")
	var new_size=mat.get_shader_parameter("rubik_north_road_size")
	var old=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik80_north_road_mask_qa.json"))
	var old_image=Image.new();assert(old_image.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/rubik80_north_road_mask.fm"))==OK)
	var old_mask=ImageTexture.create_from_image(old_image)
	var p=Vector3(519.,-15.45,254.);g.prepare_still(p);g.prioritize(p);await physics_frame;await physics_frame
	var f=floor_at(g,p);assert(not f.is_empty())
	var street=f.position+Vector3.UP*1.65
	var plan=Vector3(510.,44.,234.);var poses=[["01-transition-plan",plan,Vector3(510.,-15.,234.),true],["02-opposite-driver",street,Vector3(509.,-14.5,235.),false]]
	for r in poses:
		g.prepare_still(r[1]);g.prioritize(r[1]);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(r[1],false,false)
		g.player.position=r[1];g.player.hide()
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if r[3] else Camera3D.PROJECTION_PERSPECTIVE
		if r[3]:g.camera.size=62.
		else:g.camera.fov=75.
		g.camera.position=r[1];g.camera.look_at(r[2],Vector3(0,0,-1) if r[3] else Vector3.UP)
		for state in ["before","after"]:
			mat.set_shader_parameter("rubik_north_road_mask",old_mask if state=="before" else new_mask)
			mat.set_shader_parameter("rubik_north_road_origin",Vector2(old.originXZ[0],old.originXZ[1]) if state=="before" else new_origin)
			mat.set_shader_parameter("rubik_north_road_size",Vector2(old.sizeM[0],old.sizeM[1]) if state=="before" else new_size)
			for j in 4:await RenderingServer.frame_post_draw
			var img=root.get_texture().get_image();assert(not img.is_empty() and img.get_width()>=1000)
			var name=r[0]+"-"+state+".jpg";assert(img.save_jpg(folder+"/"+name,.94)==OK)
			print("ACTUAL NORTH TRANSITION ",name," eye ",r[1]," size ",img.get_size())
	print("ACTUAL NORTH TRANSITION RENDER PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
