extends SceneTree
# A moving player's crossing path must be reserved before physical contact.
func _init():call_deferred("run")
func run():
	var life=preload("res://street_life.gd").new();root.add_child(life);life.initialize()
	var path=PackedVector3Array()
	for z in range(-50,51):path.append(Vector3(0,0,z))
	life.spawn_car(path,37)
	var a=life.vehicles[0];a.speed=8.;a.cruise=8.
	var player=Transform3D(Basis.looking_at(Vector3.RIGHT),Vector3(-12,0,0))
	var far=Vector3(7000,0,5000)
	# Stationary, aligned parallel and grade-separated approaches do not
	# acquire a synthetic crossing reservation.
	life.predict_crossings();life.predict_player_crossings(player,0.);assert(not life.crossing_limits.has(a))
	var parallel=Transform3D(Basis.looking_at(Vector3.BACK),Vector3(-2.44,0,-12))
	life.predict_crossings();life.predict_player_crossings(parallel,9.);assert(not life.crossing_limits.has(a))
	var elevated=player;elevated.origin.y=6.
	life.predict_crossings();life.predict_player_crossings(elevated,12.);assert(not life.crossing_limits.has(a))
	# A descending approach shares the same actual future elevation: a
	# height-aware reservation must not confuse it with a flyover.
	life.predict_crossings();life.predict_player_crossings(elevated,12.,func(p):return maxf(0.,-.5*p.x));assert(life.crossing_limits.has(a))
	life.predict_crossings()
	var reserved=0;var min_gap=INF
	for step in 150:
		if step%4==0:
			life.predict_crossings();life.predict_player_crossings(player,12.)
			if life.crossing_limits.has(a):reserved+=1
		life.move_car(a,1./60.,player.origin,player.origin,far,player)
		assert(not life.overlaps(a.root.transform,player),"NPC crossed moving player's reserved path")
		min_gap=minf(min_gap,a.root.position.distance_to(player.origin))
		player.origin.x+=.2
	assert(reserved>0 and min_gap>3.)
	for step in 180:
		if step%4==0:life.predict_crossings()
		life.move_car(a,1./60.,far,far,far,null)
	assert(a.root.position.z>2.,"NPC did not resume after player cleared")
	print("PASS moving player crossing reservation ",reserved," samples, min center gap ",min_gap," resumed to ",a.root.position)
	life.queue_free();await process_frame;quit()
