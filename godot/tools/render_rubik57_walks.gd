extends SceneTree
# Screenshot actual moving actors in the protected pedestrian simulation,
# at player height and overhead. No composited or generated image.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.prioritize(Vector3(528,-16.5,299));await physics_frame;await physics_frame
	g.player.position=Vector3(528,-16.5,299);g.car.position=Vector3(0,0,0)
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	g.life.set_population_enabled(true)
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-protected-plan",true,14.,Vector3(542.929,75,299.227),Vector3(542.929,-16.8,299.227),91.918,""],
		["02-east-pedestrian-green",false,14.,Vector3(542.6,-14.65,266.7),Vector3(540.8,-15.45,276.8),0.,"NE_outer"],
		["03-south-pedestrian-green",false,16.,Vector3(550.5,-16.1,310.4),Vector3(541.5,-17.2,309.5),0.,"S_main"],
		["04-protected-night",false,22.,Vector3(510.2,-14.8,274.5),Vector3(526.,-16.4,289.),0.,"NW_outer"]
	]
	for p in poses:
		g.cycle.set_hour(p[2]);g.streetlights.update_lights(p[3],g.cycle.night,false)
		var waited=0;var active=0;var matched=false;var step=0
		for t in 60*650:
			g.train.tick(1./60.);g.local_life(1./60.);step+=1
			waited=0;active=0;matched=false
			for a in g.life.vehicles:
				if not a.open_route or not g.life.rubik_signal_rows.has(a.route_index):continue
				var row=g.life.rubik_signal_rows[a.route_index]
				if row.controlled and absf(a.at-float(row.stopAt))<1.6 and a.speed<.5:waited+=1
			for a in g.life.walkers:
				if not a.walk_local or a.walk_crossing=="":continue
				active+=1
				if a.walk_crossing==p[6]:
					# Wait until the actor is actually on the marked zebra.
					for c in g.life.rubik_walk_rows[a.route_index].crossings:
						if c.id==a.walk_crossing and a.at>c.enter+1. and a.at<c.exit-1.:matched=true
			if g.life.rubik_walk_green() and active>=1 and (p[6]=="" or matched):break
			if t%900==0:await process_frame
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if p[1] else Camera3D.PROJECTION_PERSPECTIVE
		if p[1]:g.camera.size=p[5]
		g.camera.position=p[3];g.camera.look_at(p[4],Vector3(-.241019,0.,-.970520) if p[1] else Vector3.UP)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+p[0]+".png")==OK)
		print("PED CAPTURE ",p[0]," green ",g.life.rubik_walk_green()," active ",active," waiting cars ",waited," matching zebra ",matched," steps ",step)
	g.queue_free();await process_frame;quit()
