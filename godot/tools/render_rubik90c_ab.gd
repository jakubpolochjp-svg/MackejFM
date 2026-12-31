extends SceneTree
# Actual same-camera A/B: latest user NE paving note and measured inner
# upper ramp slit. Only visual nodes toggled; no physics or global shader change.
func _init():call_deferred("run")
func shot(folder,name):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("RUBIK90B AB ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var gap=g.get_node("RubikUpperInnerGapSupport")
	var surf:MeshInstance3D=g.get_node("rubik52_surface");var after=surf.mesh
	assert(FileAccess.file_exists("res://world/rubik90a_crossing_snapshot.fm"))
	assert(FileAccess.get_sha256("res://world/rubik90a_crossing_snapshot.fm")=="e69acb0183ee5e01133086639fa872c619f85b83f012d777bb6e75c702486178")
	var before=g.assets.mesh("rubik90a_crossing_snapshot")
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_fine_gap_evidence.json"))
	var poses=[["01-ne-road-paving",Vector3(544.,-8.,274.),Vector3(541.,-16.5,272.),14.,false]]
	var axis=Vector3(.9318169159622531,0.,-.36292869151748697)
	for selected in [[-60.25,-1,14.,"02-nw-inner-ramp-day"],[-60.25,-1,23.5,"03-nw-inner-ramp-night"],[-80.,1,14.,"04-sw-inner-ramp-day"],[60.5,-1,14.,"05-ne-inner-ramp-day"]]:
		var row=d.qualified.filter(func(r):return is_equal_approx(float(r.s),float(selected[0])) and int(r.side)==int(selected[1]))[0]
		var gg=row.gaps[0];var a=gg.innerSupported;var b=gg.outerSupported
		var inner=Vector3(a[1],a[2],a[3]);var outer=Vector3(b[1],b[2],b[3]);var n=outer-inner;n.y=0.;n=n.normalized()
		var dir=axis if float(selected[0])<0. else -axis
		var eye=outer+n*1.6+Vector3.UP*3.0-dir*3.
		var target=(inner+outer)*.5+dir*6.
		poses.append([selected[3],eye,target,float(selected[2]),true])
	poses.append(["06-west-ramp-transition",Vector3(497.,-13.6,296.5),Vector3(512.,-16.5,288.8),14.,true])
	poses.append(["07-south-ramp-transition",Vector3(507.,-14.4,323.0),Vector3(524.,-17.5,315.),14.,true])
	poses.append(["08-east-ramp-transition",Vector3(569.,-13.8,269.8),Vector3(550.,-16.7,275.),14.,true])
	for r in poses:
		var eye=r[1];g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(r[3]);g.streetlights.update_lights(eye,g.cycle.night,false)
		g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
		g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.;g.camera.position=eye;g.camera.look_at(r[2])
		for state in ["before","after"]:
			gap.visible=state=="after" if r[4] else true
			surf.mesh=after if r[4] or state=="after" else before
			await shot(folder,r[0]+"-"+state)
	gap.visible=true;surf.mesh=after
	print("RUBIK90B AB PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
