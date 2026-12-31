extends SceneTree
# Actual render of the real NPC route at the newly validated east turn
# and each legacy handoff. Seed initial QA car; then physically advance.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;var l=g.life;l.set_population_enabled(false);l.rubik_signal_enabled=false
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var far=Vector3(7000,0,5000)
	var poses=[
		["01-east-turn",3,Vector3(1461.5,-17.,287.),false,15.],
		["02-east-handoff",3,Vector3(1450,-15.4,79.),true,15.],
		["03-west-handoff",1,Vector3(-203.1,-34.9,965.6),true,15.],
		["04-west-handoff-night",1,Vector3(-203.1,-34.9,965.6),true,22.]
	]
	for p in poses:
		l.set_population_enabled(false);l.set_population_enabled(true);l.set_population_enabled(false)
		var idx=l.rubik_route_begin+int(p[1]);var r=l.lanes[idx];var nearest=0;var best=INF
		for i in r.size():
			var d=r[i].distance_to(p[2])
			if d<best:nearest=i;best=d
		if p[3]:nearest=int(l.rubik_handoffs[idx].openAt)-9
		var seed=maxi(2,nearest-14);l.spawn_car(r,seed,idx);var a=l.vehicles[0];a.cruise=5.;a.speed=4.
		g.prioritize(r[nearest]);await physics_frame;await physics_frame
		g.cycle.set_hour(p[4]);g.streetlights.update_lights(r[nearest],g.cycle.night,false)
		var steps=0
		for i in 60*20:
			l.move_car(a,1./60.,far,far,far);steps+=1
			if (not p[3] and a.at>=nearest) or (p[3] and not a.open_route and a.at>=int(l.rubik_handoffs[idx].legacyAt)+1):break
			if steps%120==0:await process_frame
		var pos=a.root.position;var dir=a.forward
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if not p[3] else Camera3D.PROJECTION_PERSPECTIVE
		if not p[3]:
			g.camera.size=31.;g.camera.position=pos+Vector3.UP*45.;g.camera.look_at(pos,Vector3(0,0,-1))
		else:
			g.camera.position=pos-dir*10.+a.root.basis.x*3.5+Vector3.UP*3.8;g.camera.look_at(pos+dir*6.+Vector3.UP*.8)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+p[0]+".png")==OK)
		print("EW CAPTURE ",p[0]," route ",a.route_index," open ",a.open_route," pos ",pos," steps ",steps)
	g.queue_free();await process_frame;quit()
