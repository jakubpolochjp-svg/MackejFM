extends SceneTree
# Actual main-scene image capture. No dummy rendering, no imported/private
# reference photos, no post-composite image. Six fixed QA camera poses.
func _init():call_deferred("run")
func floor_at(g, p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.7,p-Vector3.UP*1.1,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	assert(DisplayServer.get_name()!="headless","A real graphical renderer is required")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	assert(not folder.is_empty())
	var upper=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik70_original_edges.json"))
	var lower=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik72_lower_edges.json"))
	var upper_row=upper.rows.filter(func(r):return is_equal_approx(float(r.s),-45.7) and int(r.side)==1)[0]
	var lower_row=lower.rows.filter(func(r):return is_equal_approx(float(r.s),-45.7) and int(r.side)==1)[0]
	var n=Vector3(upper.normal[0],0,upper.normal[1])
	var e=Vector3(upper_row.edgeXZ[0],upper_row.baseY,upper_row.edgeXZ[1])
	g.prioritize(e);await physics_frame;await physics_frame
	var u_floor=floor_at(g,e+n*float(upper_row.startDistanceM));assert(not u_floor.is_empty())
	var upper_eye=u_floor.position+Vector3.UP*1.65+n*.3
	var le=Vector3(lower_row.edgeXZ[0],lower_row.baseY,lower_row.edgeXZ[1])
	g.prioritize(le);await physics_frame;await physics_frame
	var l_floor=floor_at(g,le-n*float(lower_row.startDistanceM));assert(not l_floor.is_empty())
	var lower_eye=l_floor.position+Vector3.UP*1.65-n*.3
	var axis=Vector3(.9318169159622531,0.,-.36292869151748697)
	var ext=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik75_outer_ramp_edges.json"))
	var rr=ext.rows.filter(func(x):return is_equal_approx(float(x.s),-110.) and int(x.side)==-1)[0]
	var outer_edge=Vector3(rr.edgeXZ[0],rr.edgeY,rr.edgeXZ[1])
	g.prioritize(outer_edge);await physics_frame;await physics_frame
	var road_floor=floor_at(g,outer_edge+n*1.25);assert(not road_floor.is_empty())
	var west_eye=road_floor.position+Vector3.UP*1.65

	var poses=[
		["01-plan",14.,Vector3(538.,105.,295.),Vector3(538.,-20.,295.),true,180.],
		["02-west-upper-day",14.,upper_eye,upper_eye+axis*11.-n*3.-Vector3.UP*.8,false,0.],
		["03-lower-shoulder-day",14.,lower_eye,lower_eye+axis*14.+n*3.-Vector3.UP*.8,false,0.],
		["04-tunnel-night",22.,Vector3(532,-21.7,299),Vector3(553,-22.1,291),false,0.],
		["05-west-approach-day",14.,west_eye,west_eye+axis*20.+n*1.5-Vector3.UP*.5,false,0.],
		["06-west-approach-night",22.,west_eye,west_eye+axis*20.+n*1.5-Vector3.UP*.5,false,0.]
	]
	print("VISUAL RENDERER ",DisplayServer.get_name()," ",RenderingServer.get_video_adapter_name()," / ",RenderingServer.get_current_rendering_method())
	print("ACTUAL FLOOR POSES upper ",u_floor.position," lower ",l_floor.position," west ",road_floor.position)
	for r in poses:
		g.prepare_still(r[2]);g.prioritize(r[2]);await physics_frame;await physics_frame
		g.cycle.set_hour(r[1]);g.streetlights.update_lights(r[2],g.cycle.night,false)
		g.player.position=r[2];g.player.hide()
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if r[4] else Camera3D.PROJECTION_PERSPECTIVE
		if r[4]:g.camera.size=r[5]
		else:g.camera.fov=75.
		g.camera.position=r[2];g.camera.look_at(r[3],Vector3(0,0,-1) if r[4] else Vector3.UP)
		for j in 4:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty())
		assert(img.get_width()>=1000 and img.get_height()>=600)
		var darkest=1.;var brightest=0.
		for x in range(0,img.get_width(),32):
			for y in range(0,img.get_height(),32):
				var c=img.get_pixel(x,y);var v=(c.r+c.g+c.b)/3.;darkest=minf(darkest,v);brightest=maxf(brightest,v)
		assert(brightest-darkest>.12,"Empty or blank rendered image")
		assert(img.save_jpg(folder+"/"+r[0]+".jpg",.94)==OK)
		print("ACTUAL SCREEN ",r[0]," size ",img.get_size()," range ",darkest,"..",brightest)
	g.queue_free();await process_frame
	print("ACTUAL GRAPHIC CAPTURE PASS ",poses.size()," views")
	quit()
