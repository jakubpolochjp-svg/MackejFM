extends SceneTree
# Move the actual in-game train through the changed bridge in both directions.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);g.busy=true;await physics_frame
	var t=g.train;var indices=[]
	for i in t.route.size():
		var p=t.route[i]
		if p.x>=541. and p.x<=564. and p.z>=322. and p.z<=347.:indices.append(i)
	assert(indices.size()>20)
	var lo=indices.front()-15;var hi=indices.back()+15
	var top=0.
	for c in t.coaches:top=maxf(top,c.mesh.get_aabb().end.y)
	assert(top>2. and top<5.)
	var checks=0;var min_clear=INF
	for dest in [1,0]:
		t.destination=dest;t.distance=lo if dest==1 else hi;t.speed=6.;t.dwell=0.;t.place()
		for step in 60*20:
			await physics_frame;t.tick(1./60.)
			if (dest==1 and t.distance>=hi) or (dest==0 and t.distance<=lo):break
			if step%10!=0:continue
			for c in t.coaches:
				var pos=c.position
				if pos.x<541. or pos.x>564. or pos.z<322. or pos.z>347.:continue
				for dx in [-1.25,0.,1.25]:
					var track=pos+c.basis.x*dx
					var query=PhysicsRayQueryParameters3D.create(track+Vector3.UP*.7,track+Vector3.UP*(top+.15),5)
					query.hit_back_faces=true
					assert(g.get_world_3d().direct_space_state.intersect_ray(query).is_empty(),"Train bridge clearance")
					var beam=PhysicsRayQueryParameters3D.create(track+Vector3.UP*(top+.2),track+Vector3.UP*9.,4)
					beam.hit_back_faces=true
					var hit=g.get_world_3d().direct_space_state.intersect_ray(beam)
					if not hit.is_empty():min_clear=minf(min_clear,hit.position.y-track.y)
					checks+=1
		assert(absf(t.distance-(hi if dest==1 else lo))<1.)
	assert(checks>40 and min_clear>top)
	print("PASS Rubik railway actual train both ways; clearance checks ",checks," roof ",top," road surface above ",min_clear," m")
	g.queue_free();await process_frame;quit()
