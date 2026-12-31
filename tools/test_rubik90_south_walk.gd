extends SceneTree
# Actual player traversals at three lateral offsets over the missing
# railway sidewalk, both directions, and actual edge barrier checks.
func _init():call_deferred("run")
func cast(g,p):
	var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,-12,p.z),Vector3(p.x,-35,p.z),5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func edge_at(rows,z):
	var k=0
	while k+1<rows.size()-1 and z>float(rows[k+1][0]):k+=1
	var a=rows[k];var b=rows[k+1]
	var t=clampf((z-float(a[0]))/(float(b[0])-float(a[0])),0.,1.)
	return lerpf(float(a[1]),float(b[1]),t)
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_south_walk_qa.json"))
	var failures=[];var walk_count=0;var rail_count=0;var ray_count=0;var max_step=0.;var last_y={}
	for zstep in 28:
		var z=345.25+float(zstep)*.25
		var row=0
		while row+1<data.domainRows.size()-1 and z>float(data.domainRows[row+1][0]):row+=1
		var a=data.domainRows[row];var b=data.domainRows[row+1]
		var t=clampf((z-float(a[0]))/(float(b[0])-float(a[0])),0.,1.)
		var left=lerpf(float(a[1]),float(b[1]),t);var right=lerpf(float(a[2]),float(b[2]),t)
		for j in 5:
			var x=lerpf(left,right,.15+float(j)*.175);var h=cast(g,Vector3(x,0,z))
			if h.is_empty() or h.position.y<-20.3:failures.append(["floor",x,z, h])
			else:
				if last_y.has(j):max_step=maxf(max_step,absf(float(last_y[j])-h.position.y))
				last_y[j]=h.position.y;ray_count+=1
	# Independent actual player walks at the existing high bridge and lower
	# terrain ends, crossing every longitudinal seam.
	for offset in [-1.,0.,1.]:
		for reverse in [false,true]:
			g.reset();g.driving=false
			var a=Vector3(545.55+offset,0.,344.3);var b=Vector3(548.85+offset,0.,352.4)
			var start=b if reverse else a;var end=a if reverse else b
			g.prioritize(start);await physics_frame;await physics_frame
			var h=cast(g,start);if h.is_empty():failures.append(["start",offset,reverse]);continue
			g.player.position=h.position+Vector3.UP*.1;g.player.velocity=Vector3.ZERO;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3
			var delta=end-start;var dir=delta.normalized();g.heading=atan2(-dir.x,-dir.z)
			var prev=g.player.position;var drop=0.;var max_air=0;var air=0;var progress=0.;var miny=prev.y
			for i in hz*7:
				await physics_frame;g.motion(dt,1.,0.,false,false)
				var p=g.player.position;drop=maxf(drop,prev.y-p.y);prev=p;miny=minf(miny,p.y)
				if g.player.is_on_floor():air=0
				else:air+=1;max_air=maxi(max_air,air)
				progress=(p-start).dot(dir)
				if progress>=delta.length()-.30:break
				if miny<-20.7 or drop>.3:break
			var ok=progress>=delta.length()-.4 and miny>-20.7 and drop<.12 and max_air<=int(hz*.65)
			print("SOUTH WALK90 ",offset," reverse ",reverse," progress ",progress," minimum Y ",miny," max step drop ",drop," max air ",max_air," PASS ",ok)
			if not ok:failures.append(["walk",offset,reverse,progress,miny,drop,max_air])
			else:walk_count+=1
	for z in [346.8,348.4,350.1]:
		var row=0
		while row+1<data.domainRows.size()-1 and z>float(data.domainRows[row+1][0]):row+=1
		var a=data.domainRows[row];var b=data.domainRows[row+1];var t=(z-float(a[0]))/(float(b[0])-float(a[0]))
		var edge=lerpf(float(a[1]),float(b[1]),t)
		var start=Vector3(edge+1.5,0,z);var h=cast(g,start);assert(not h.is_empty())
		g.reset();g.driving=false;g.prioritize(h.position);await physics_frame;await physics_frame
		g.player.position=h.position+Vector3.UP*.1;g.player.velocity=Vector3.ZERO;g.player.visible=true;g.player.collision_layer=1;g.player.collision_mask=3;g.heading=PI*.5
		var contacts=0;var minx=999.;var miny=999.;var min_margin=999.;var minz=999.;var maxz=-999.
		for i in hz*2:
			await physics_frame;g.motion(dt,1.,0.,false,false)
			minx=minf(minx,g.player.position.x);miny=minf(miny,g.player.position.y);minz=minf(minz,g.player.position.z);maxz=maxf(maxz,g.player.position.z)
			min_margin=minf(min_margin,g.player.position.x-edge_at(data.domainRows,g.player.position.z))
			for k in g.player.get_slide_collision_count():
				if g.player.get_slide_collision(k).get_collider().name=="RubikSouthWalkOuterEdge":contacts+=1
		var ok=contacts>0 and min_margin>=-.1 and miny>h.position.y-.45
		print("SOUTH WALK90 BARRIER ",z," contacts ",contacts," minx-edge ",min_margin," z range ",minz,"..",maxz," miny-floor ",miny-h.position.y," PASS ",ok)
		if ok:rail_count+=1
		else:failures.append(["barrier",z,contacts,min_margin,miny-h.position.y])
	if max_step>.15:failures.append(["ray height step",max_step])
	print("SOUTH WALK90 MATRIX ",hz," rays ",ray_count," max step ",max_step," walks ",walk_count," barriers ",rail_count," failures ",failures)
	quit(0 if failures.is_empty() else 1)
