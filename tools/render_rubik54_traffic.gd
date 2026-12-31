extends SceneTree
# Actual NPC simulation and four fixed player-height/overview captures.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.prioritize(Vector3(528,-16.5,299));await physics_frame;await physics_frame
	g.player.position=Vector3(528,-16.5,299);g.car.position=Vector3(0,0,0)
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	g.life.rubik_open_enabled=true;g.life.set_population_enabled(true)
	var folder=OS.get_environment("FM_VISUAL_QA")
	var poses=[
		["01-traffic-upper-plan",Vector3(542.929,75,299.227),Vector3(542.929,-16.8,299.227),true,91.918,14.],
		["02-traffic-north-driver",Vector3(518,-13.,249),Vector3(538,-16.4,290),false,0.,14.],
		["03-traffic-upper-night",Vector3(536,-14.5,310),Vector3(532,-16.2,285),false,0.,22.],
		["04-traffic-tunnel-night",Vector3(532,-21.7,299),Vector3(553,-22.1,291),false,0.,22.]
	]
	for i in poses.size():
		var p=poses[i];g.cycle.set_hour(p[5]);g.streetlights.update_lights(p[1],g.cycle.night,false)
		var count=0;var elapsed_steps=0;var seen=[]
		for t in 60*120:
			g.train.tick(1./60.);g.local_life(1./60.);elapsed_steps+=1
			count=0;seen=[]
			for a in g.life.vehicles:
				if not a.open_route or a.speed<.5:continue
				if Vector2(a.root.position.x-538.,a.root.position.z-295.).length()<42. and ((a.root.position.y<-20.)==(i==3)):
					count+=1;seen.append(a.route_index-g.life.rubik_route_begin)
			if count>=(1 if i==3 else 3):break
			if t%60==0:await process_frame
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if p[3] else Camera3D.PROJECTION_PERSPECTIVE
		if p[3]:g.camera.size=p[4]
		g.camera.position=p[1];g.camera.look_at(p[2],Vector3(-.241019,0.,-.970520) if p[3] else Vector3.UP)
		await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_png(folder+"/"+p[0]+".png")==OK)
		print("TRAFFIC CAPTURE ",p[0]," actual in level ",count," routes ",seen," simulated steps ",elapsed_steps)
	g.queue_free();await process_frame;quit()
