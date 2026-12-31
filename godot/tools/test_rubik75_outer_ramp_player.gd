extends SceneTree
# Real exterior-ramp walking attempts from road shoulder onto adjacent
# terrain and the reverse. No teleports during any walk. Reject sinking
# below the actual physical floor and abrupt unsupported falls.
func _init():call_deferred("run")
func cast(g,p,top,bottom):
	var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,top,p.z),Vector3(p.x,bottom,p.z),5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik75_outer_ramp_edges.json"))
	var n=Vector3(data.normal[0],0,data.normal[1])
	var failures=[];var checked=0;var max_sink=0.;var max_fall=0.;var max_air=0;var blocked=0
	# All sampled station groups with step-risk point 116/124 included.
	for row in data.rows:
		var s=float(row.s)
		if int(absf(s))%16!=0 and s not in [-110.,-104.,-60.,44.,116.,124.,156.]:continue
		var edge=Vector3(row.edgeXZ[0],row.edgeY,row.edgeXZ[1]);var dir=n*float(row.side)
		for reverse in [false,true]:
			g.reset();g.driving=false;g.prioritize(edge);await physics_frame;await physics_frame
			var start=edge+dir*(2.5 if reverse else -1.)
			var floor=cast(g,start,maxf(edge.y+2.,g.ground(start.x,start.z)+1.),edge.y-8.)
			if floor.is_empty():failures.append([s,row.side,reverse,"start gap"]);continue
			g.player.position=floor.position+Vector3.UP*.12;g.player.velocity=Vector3.ZERO
			g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			var forward=-dir if reverse else dir
			g.heading=atan2(-forward.x,-forward.z)
			var worst_sink=0.;var fall=0.;var air=0;var max_air_run=0;var airborne=0;var maxprogress=0.;var prev=g.player.position
			var no_floor=0
			for i in hz*2:
				await physics_frame;g.motion(dt,1.,0.,false,false)
				var p=g.player.position
				var h=cast(g,p,maxf(edge.y+2.,g.ground(p.x,p.z)+1.),edge.y-8.)
				if h.is_empty():no_floor+=1
				else:worst_sink=maxf(worst_sink,h.position.y-p.y)
				if not g.player.is_on_floor():airborne+=1;air+=1;max_air_run=maxi(max_air_run,air)
				else:air=0
				fall=maxf(fall,prev.y-p.y);prev=p
				maxprogress=maxf(maxprogress,(p-start).dot(forward))
				if no_floor>2 or worst_sink>.25:break
			var ok=no_floor==0 and worst_sink<=.25 and fall<.25 and max_air_run<=int(hz*.65) and g.player.is_on_floor()
			print("OUTER WALK ",s," side ",row.side," reverse ",reverse," progress ",maxprogress," sink ",worst_sink," drop/frame ",fall," air ",max_air_run," floor ",g.player.is_on_floor()," PASS ",ok)
			if maxprogress<1.:blocked+=1
			if ok:checked+=1
			else:failures.append([s,row.side,reverse,maxprogress,worst_sink,fall,max_air_run,no_floor])
			max_sink=maxf(max_sink,worst_sink);max_fall=maxf(max_fall,fall);max_air=maxi(max_air,max_air_run)
	print("OUTER WALK MATRIX ",hz," passed ",checked," blocked or curb ",blocked," max sink ",max_sink," max drop/frame ",max_fall," max air ",max_air," failures ",failures)
	quit(0 if failures.is_empty() else 1)
