extends SceneTree
# Integrated MHD pilot using map action, actual bus physics envelope,
# moving NPCs, normal passenger exit and map pause. One source leg only.
func _init():call_deferred("run")
func press(game,key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true;game._unhandled_input(e)
func run():
	var hz=60;var line_key="310_anenska"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
		elif arg.begins_with("--line="):line_key=arg.get_slice("=",1)
	assert(hz in [30,60]);Engine.physics_ticks_per_second=hz;var dt=1./hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	assert(game.district.bus_pilot_available and game.district.bus_extra_available)
	game.tasks.configure("")
	assert(game.district.bus_extra_route.size()>100)
	var extra=game.district.action_rows().filter(func(row):return row.key==KEY_H)
	assert(extra.size()==1 and game.district.selection_at(extra[0].rect.get_center())==KEY_H)
	press(game,KEY_M);assert(game.district.visible)
	if line_key=="310":press(game,KEY_TAB)
	press(game,KEY_H);assert(game.bus_pilot.current_line==line_key and game.bus_pilot.riding and not game.district.visible and not game.player.visible)
	var bus=game.bus_pilot
	press(game,KEY_E);assert(not bus.riding and game.player.visible)
	press(game,KEY_E);assert(bus.riding and not game.player.visible)
	press(game,KEY_V);await physics_frame;await physics_frame
	assert(bus.inside_view and bus.body.to_local(game.camera.position).distance_to(Vector3(-.48,1.67,.6))<.01)
	press(game,KEY_V);assert(not bus.inside_view)
	press(game,KEY_M);assert(game.district.visible)
	var before=bus.distance;var wait=bus.dwell
	for i in 12:await physics_frame
	assert(bus.distance==before and bus.dwell==wait)
	press(game,KEY_M);assert(not game.busy)
	var last=bus.body.position;var moved=0.;var blocked=0;var frames=0;var denied=false;var peak=0;var overlap=0;var min_gap=INF;var stuck=0;var trace=[]
	for i in 300*hz:
		await physics_frame
		var delta=last.distance_to(bus.body.position);assert(delta<.40);moved+=delta;last=bus.body.position;frames+=1
		if bus.blocked:blocked+=1
		peak=maxi(peak,game.life.vehicles.size())
		for a in game.life.vehicles:
			min_gap=minf(min_gap,a.root.position.distance_to(bus.body.position))
			if game.life.bus_overlap(a.root.transform,bus.body.transform):overlap+=1
		if i%hz==0:trace.append([bus.body.position.x,bus.body.position.y,bus.body.position.z,bus.speed])
		if bus.distance>30. and not bus.arrived and not denied:press(game,KEY_E);assert(bus.riding);denied=true
		if bus.arrived:break
		if delta<.001 and bus.dwell<=0.:stuck+=1
		else:stuck=0
		if stuck>45*hz:
			print("BUS STALL ",bus.distance," ",bus.body.position," obstacle ",bus.last_obstacle)
			for a in game.life.vehicles:
				if a.root.position.distance_to(bus.body.position)<25.:print("NEAR ",a.order," ",a.route_index," ",a.root.position," speed ",a.speed," forward ",a.forward)
			break
	var dump=OS.get_environment("BUS_PILOT_TRACE")
	if not dump.is_empty():var f=FileAccess.open(dump,FileAccess.WRITE);f.store_string(JSON.stringify({"distance":moved,"progress":bus.distance,"blocked":blocked,"peakNPC":peak,"overlaps":overlap,"trace":trace}));f.close()
	print("BUS PILOT LIVE ",hz," Hz distance ",moved," progress ",bus.distance," peak ",peak," overlap ",overlap," blocked ",blocked," frames ",frames," min gap ",min_gap)
	if not bus.arrived or overlap>0 or peak<1 or not denied:quit(1);return
	assert(bus.line_number()=="310" and game.tasks.points()==0)
	assert(bus.door_open<=.01)
	for i in roundi(.8*hz):await physics_frame
	assert(bus.door_open>.99 and bus.can_leave())
	press(game,KEY_E);assert(not bus.riding and game.player.visible and game.player.collision_layer==1 and game.tasks.points()==0)
	for i in 20:await physics_frame
	assert(game.player.is_on_floor())
	assert(game.city_sound.event_counts.get("bus_door",0)>=5 and game.city_sound.event_counts.get("bus_brake",0)>=1)
	var body_id=bus.body.get_instance_id()
	game.reset();assert(not bus.active and bus.body.collision_layer==0)
	press(game,KEY_M)
	if line_key=="310":press(game,KEY_TAB)
	press(game,KEY_H);assert(bus.active and bus.current_line==line_key and bus.body.get_instance_id()==body_id)
	game.reset()
	print("PASS integrated live bus pilot ",line_key," ",bus.current_from," -> ",bus.current_to,", map pause, curb boarding, interior camera, animated doors, arrival, routed door/air brake sounds, safe curb exit, reset")
	game.queue_free();await process_frame;quit()
