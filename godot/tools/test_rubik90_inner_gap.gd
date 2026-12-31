extends SceneTree
# Actual player walks transversely from original supported upper shoulder
# to original road and back, crossing only verified patched seam.
func _init():call_deferred("run")
func cast(g,p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*2.,p-Vector3.UP*1.5,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_fine_gap_evidence.json"))
	var wanted={-1:[-145.,-130.,-119.25,-105.25,-90.5,-75.25,-60.25,-48.5,42.,60.5,77.,90.5,105.25,120.75,135.5,150.25,160.75],1:[-138.,-120.75,-105.25,-90.5,-75.25,-60.25,-48.,40.25,46.,60.5,75.25,90.5,105.25,120.75,135.5,150.25,157.5]}
	var fail=[];var checked=0;var max_fall=0.;var max_air_all=0;var found=0
	for r in data.qualified:
		if not r.isOpen or not float(r.s) in wanted[int(r.side)]:continue
		found+=1;var gap=r.gaps[0];var a=gap.innerSupported;var b=gap.outerSupported
		var inner=Vector3(a[1],a[2],a[3]);var outer=Vector3(b[1],b[2],b[3]);var across=(outer-inner);across.y=0.;across=across.normalized()
		for reverse in [false,true]:
			var start=outer+across*.42 if reverse else inner-across*.42
			var target=inner-across*.42 if reverse else outer+across*.42
			g.reset();g.driving=false;g.prioritize(start);await physics_frame;await physics_frame
			var f=cast(g,start);var endfloor=cast(g,target)
			if f.is_empty() or endfloor.is_empty():fail.append([r.s,r.side,reverse,"endpoint"]);continue
			if absf(f.position.y-start.y)>.25 or absf(endfloor.position.y-target.y)>.25:fail.append([r.s,r.side,reverse,"endpoint grade",f.position.y,start.y,endfloor.position.y,target.y]);continue
			g.player.position=f.position+Vector3.UP*.1;g.player.velocity=Vector3.ZERO;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			var dir=-across if reverse else across;g.heading=atan2(-dir.x,-dir.z)
			var progress=0.;var maxdrop=0.;var air=0;var maxair=0;var miny=g.player.position.y;var prev=g.player.position
			for i in hz*2:
				await physics_frame;g.motion(dt,1.,0.,false,false)
				var p=g.player.position;progress=(p-start).dot(dir);miny=minf(miny,p.y);maxdrop=maxf(maxdrop,prev.y-p.y);prev=p
				if g.player.is_on_floor():air=0
				else:air+=1;maxair=maxi(air,maxair)
				if progress>=(target-start).length()-.12:break
				if miny<minf(f.position.y,endfloor.position.y)-.35:break
			var ok=progress>=(target-start).length()-.2 and miny>minf(f.position.y,endfloor.position.y)-.30 and maxdrop<.13 and maxair<=int(hz*.65)
			print("RUBIK90 GAP WALK ",r.s," side ",r.side," reverse ",reverse," progress ",progress," drop ",maxdrop," air ",maxair," PASS ",ok)
			if ok:checked+=1
			else:fail.append([r.s,r.side,reverse,progress,miny,maxdrop,maxair])
			max_fall=maxf(max_fall,maxdrop);max_air_all=maxi(max_air_all,maxair)
	print("RUBIK90 GAP MATRIX ",hz," stations ",found," walks ",checked," drop/frame ",max_fall," air ",max_air_all," failures ",fail)
	quit(0 if fail.is_empty() and found>=30 else 1)
