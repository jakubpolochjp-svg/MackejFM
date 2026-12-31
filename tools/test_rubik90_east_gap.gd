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
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_dense_evidence.json"))
	# Samples cover six independently measured holes, and the narrow
	# marked east seam near s34.25. Prefer widest gap where multiple runs.
	var wanted=[19.75,22.95,23.15,24.25,24.50,25.25,26.75,27.,27.95,28.10,34.25,37.15,37.60,37.85]
	var selected={}
	for r in data.qualified:
		for s in wanted:
			if absf(float(r.s)-float(s))<.001:
				if not selected.has(s) or float(r.gaps[0].maxWidthM)>float(selected[s].gaps[0].maxWidthM):selected[s]=r
	var fail=[];var checked=0;var barriers=0;var steps=0;var max_fall=0.;var max_air_all=0;var found=0
	for r in selected.values():
		found+=1;var gap=r.gaps[0];var a=gap.innerSupported;var b=gap.outerSupported
		var inner=Vector3(a[1],a[2],a[3]);var outer=Vector3(b[1],b[2],b[3]);var across=(outer-inner);across.y=0.;across=across.normalized()
		for reverse in [false,true]:
			var start=outer+across*.20 if reverse else inner-across*.20
			var target=inner-across*.20 if reverse else outer+across*.20
			g.reset();g.driving=false;g.prioritize(start);await physics_frame;await physics_frame
			var f=cast(g,start);var endfloor=cast(g,target)
			if f.is_empty() or endfloor.is_empty():fail.append([r.s,r.side,reverse,"endpoint"]);continue
			if absf(f.position.y-start.y)>.25 or absf(endfloor.position.y-target.y)>.25:fail.append([r.s,r.side,reverse,"endpoint grade",f.position.y,start.y,endfloor.position.y,target.y]);continue
			g.player.position=f.position+Vector3.UP*.1;g.player.velocity=Vector3.ZERO;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			var dir=-across if reverse else across;g.heading=atan2(-dir.x,-dir.z)
			var contacts={};var progress=0.;var maxdrop=0.;var air=0;var maxair=0;var miny=g.player.position.y;var prev=g.player.position
			for i in hz*2:
				await physics_frame;g.motion(dt,1.,0.,false,false)
				for k in g.player.get_slide_collision_count():
					var col=g.player.get_slide_collision(k);var name=str(col.get_collider().name)
					if absf(col.get_normal().y)<.7:contacts[name]=int(contacts.get(name,0))+1
				var p=g.player.position;progress=(p-start).dot(dir);miny=minf(miny,p.y);maxdrop=maxf(maxdrop,prev.y-p.y);prev=p
				if g.player.is_on_floor():air=0
				else:air+=1;maxair=maxi(air,maxair)
				if progress>=(target-start).length()-.12:break
				if miny<minf(f.position.y,endfloor.position.y)-.35:break
			var goal=(target-start).length()
			var safe=miny>minf(f.position.y,endfloor.position.y)-.30 and maxair<=int(hz*.65)
			var ok=progress>=goal-.2 and safe and maxdrop<.13
			# These exact positions encountered pre-existing rails/curbs
			# in the unmodified stage90c baseline. They are not intended
			# through-walks. Require actual original barrier contact, never
			# accept missing floor or a newly introduced collision as a stop.
			var expected_barrier=(absf(float(r.s)-27.)<.001 or (reverse and (absf(float(r.s)-24.5)<.001 or absf(float(r.s)-28.1)<.001 or absf(float(r.s)-37.85)<.001)))
			var original_barrier=contacts.has("RubikOriginalSupport8") or contacts.has("RubikLegacyStructures")
			var barrier_ok=expected_barrier and original_barrier and safe and maxdrop<.13
			# Existing curb top at s37.85 produces a measured 0.3375m
			# descent from the start surface; unchanged versus 90c.
			var step_ok=not reverse and absf(float(r.s)-37.85)<.001 and safe and progress>=goal-.2 and maxdrop<=.35
			print("RUBIK90 EAST GAP WALK ",r.s," side ",r.side," reverse ",reverse," progress ",progress," minimum Y ",miny," drop ",maxdrop," air ",maxair," contacts ",contacts," PASS ",ok or barrier_ok or step_ok)
			if ok:checked+=1
			elif barrier_ok:barriers+=1
			elif step_ok:steps+=1
			else:fail.append([r.s,r.side,reverse,progress,miny,maxdrop,maxair,contacts])
			max_fall=maxf(max_fall,maxdrop);max_air_all=maxi(max_air_all,maxair)
	print("RUBIK90 EAST GAP MATRIX ",hz," stations ",found," walks ",checked," original barrier stops ",barriers," unchanged curb descents ",steps," drop/frame ",max_fall," air ",max_air_all," failures ",fail)
	quit(0 if fail.is_empty() and found==14 and checked+barriers+steps==28 else 1)
