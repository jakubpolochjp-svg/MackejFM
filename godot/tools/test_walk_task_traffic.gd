extends SceneTree
# Source plaza surface and pedestrian ground, not asserted as exact GPU view.
var dt=1./60.
func _init():call_deferred("run")
func run():
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--physics-hz="):
			var hz=int(a.get_slice("=",1));assert(hz in [30,60]);Engine.physics_ticks_per_second=hz;dt=1./hz
	var game=load("res://main.tscn").instantiate();root.add_child(game);await physics_frame
	game.busy=true
	var square=game.mistek_square
	assert(square.valid and square.polygon.size()==65)
	var mesh=square.surface.mesh.surface_get_arrays(0);var verts:PackedVector3Array=mesh[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=mesh[Mesh.ARRAY_INDEX]
	var error=0.
	for p in verts:error=maxf(error,absf(p.y-game.surface_height(p)-.065))
	assert(error<.002 and absf(square.mesh_area_m2-square.area_m2)<.12)
	game.busy=false
	game.district.show()
	var event=InputEventKey.new();event.physical_keycode=KEY_U;event.pressed=true;game._unhandled_input(event)
	game.busy=true
	assert(not game.district.visible and not game.driving and game.district.mistek_center_available)
	game.tasks.configure("")
	assert(game.walk_task.active and game.walk_marker.visible and game.walk_marker_index==0)
	game.map_frame();assert(game.district.walk_route_active and game.district.walk_next.is_finite() and game.district.walk_route_world.size()==17)
	assert(Vector2(game.car.position.x,game.car.position.z).distance_to(Vector2(square.car_start.x,square.car_start.z))<.1)
	var initial=game.player.position
	for i in 20:game.motion(dt,0.,0.,false,false);await physics_frame
	assert(game.player.is_on_floor())
	var trace=[];var targets=[Vector2(-466,1131),Vector2(-443,1125),Vector2(-429,1152),Vector2(-449,1170),Vector2(-440,1144),Vector2(-445.1,1111.8),Vector2(-445.2,1104.5),Vector2(-443.9,1098.0),Vector2(-438.9,1094.8),Vector2(-455.1,1068.0),Vector2(-456.9,1064.9),Vector2(-470.6,1040.8),Vector2(-479.9,1025.1),Vector2(-495.8,1019.3),Vector2(-509.9,1053.4),Vector2(-517.4,1074.9)]
	var distance=0.;var peak_cars=0;var peak_walkers=0;var npc_contacts=0
	for target in targets:
		# First five targets are within the source plaza; remaining targets
		# follow mapped Farní náměstí, footway 222827052 and U Staré pošty.
		var reached=false
		for i in 1200:
			var p=game.player.position
			var delta=target-Vector2(p.x,p.z)
			if delta.length()<.40:reached=true;break
			game.heading=atan2(-delta.x,-delta.y)
			game.stream(p);game.train.tick(dt);game.local_life(dt);peak_cars=maxi(peak_cars,game.life.vehicles.size());peak_walkers=maxi(peak_walkers,game.life.walkers.size())
			game.motion(dt,1.,0.,false,false);game.update_walk_task(dt);await physics_frame
			for k in game.player.get_slide_collision_count():
				var collider=game.player.get_slide_collision(k).get_collider()
				if collider is AnimatableBody3D and collider.collision_layer==2:npc_contacts+=1
			distance+=game.player.position.distance_to(p)
			if i%15==0:trace.append([game.player.position.x,game.player.position.y,game.player.position.z])
		if not reached:
			for k in game.player.get_slide_collision_count():
				var c=game.player.get_slide_collision(k);print("CONTACT ",c.get_collider().get_path()," ",c.get_position()," normal ",c.get_normal())
			push_error("blocked square walk at "+str(game.player.position)+" toward "+str(target));quit(1);return
		assert(game.player.is_on_floor())
	assert(not game.walk_task.active and not game.walk_marker.visible and game.tasks.points()==100 and peak_cars>0 and peak_walkers>0 and npc_contacts==0, str([peak_cars,peak_walkers,npc_contacts]))
	game.interact();assert(game.driving,"normal entry to car on U Staré pošty")
	var car_start=game.car.position
	for i in roundi(95./60./dt):
		game.stream(game.car.position);game.motion(dt,.55,0.,false,false);await physics_frame
	var moved=game.car.position.distance_to(car_start)
	assert(moved>3. and game.car.is_on_floor())
	var path=OS.get_environment("MISTEK_SQUARE_TRACE")
	if not path.is_empty():
		var file=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify({"area":square.area_m2,"meshArea":square.mesh_area_m2,"triangles":ix.size()/3,"vertices":verts.size(),"distance":distance,"carMove":moved,"trace":trace}));file.close()
	print("PASS walking mission +100, Místek square source area ",square.area_m2," clipped mesh ",square.mesh_area_m2," triangles ",ix.size()/3," floor height max error ",error," walking metres ",distance," car start movement ",moved," NPC peak ",peak_cars,"/",peak_walkers," contacts ",npc_contacts)
	game.queue_free();await process_frame;quit()
