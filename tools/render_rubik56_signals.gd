extends SceneTree
# Actual game NPC simulation, camera at driver height/overview.
# Signal colors and waiting cars are captured from one runtime controller.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.prioritize(Vector3(528,-16.5,299));await physics_frame;await physics_frame
	g.player.position=Vector3(528,-16.5,299);g.car.position=Vector3(0,0,0)
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	g.life.rubik_open_enabled=true;g.life.rubik_signal_enabled=true;g.life.set_population_enabled(true)
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-north-green-plan",0,Vector3(542.929,75,299.227),Vector3(542.929,-16.8,299.227),true,91.918,14.],
		["02-south-green-north-red",1,Vector3(518,-13.,249),Vector3(538,-16.4,290),false,0.,14.],
		["03-west-green-day",2,Vector3(520,-16.1,324),Vector3(536,-16.9,296),false,0.,14.],
		["04-east-green-night",3,Vector3(553,-15.1,263),Vector3(538,-16.2,294),false,0.,22.]
	]
	for p in poses:
		g.cycle.set_hour(p[6]);g.streetlights.update_lights(p[2],g.cycle.night,false)
		var waited=0;var elapsed_steps=0;var active=0
		for t in 60*180:
			g.train.tick(1./60.);g.local_life(1./60.);elapsed_steps+=1
			waited=0;active=0
			for a in g.life.vehicles:
				if not a.open_route or not g.life.rubik_signal_rows.has(a.route_index):continue
				var row=g.life.rubik_signal_rows[a.route_index]
				if not row.controlled:continue
				if absf(a.at-float(row.stopAt))<1.3 and a.speed<.5 and not g.life.rubik_green(int(row.group)):waited+=1
				if int(row.group)==p[1] and a.at>row.commitAt and a.at<row.exitAt and a.speed>.5:active+=1
			if g.life.rubik_signal_group==p[1] and g.life.rubik_signal_state==0 and waited>=1 and active>=1:break
			if t%60==0:await process_frame
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if p[4] else Camera3D.PROJECTION_PERSPECTIVE
		if p[4]:g.camera.size=p[5]
		g.camera.position=p[2];g.camera.look_at(p[3],Vector3(-.241019,0.,-.970520) if p[4] else Vector3.UP)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+p[0]+".png")==OK)
		print("SIGNAL CAPTURE ",p[0]," group ",g.life.rubik_signal_group," state ",g.life.rubik_signal_state," red waiting ",waited," active crossings ",active," sim steps ",elapsed_steps)
	g.queue_free();await process_frame;quit()
