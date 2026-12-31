extends SceneTree
# Controller state and visual checks; long physical movement is in live/run matrix.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var l=g.life;var idx=l.rubik_walk_rows.keys()[0];var row=l.rubik_walk_rows[idx];var c=row.crossings[0]
	l.spawn_person(l.paths[idx],int(c.stopForward)-1,idx)
	var a=l.walkers[0];a.walk_waiting=true
	l.rubik_signal_group=3;l.rubik_signal_state=2;l.rubik_signal_elapsed=3.
	var zebra=l.paths[idx][roundi((c.enter+c.exit)*.5)]
	var pose=Transform3D(Basis.IDENTITY,zebra)
	assert(not l.rubik_player_crossing_clear(pose))
	for i in 180:l.update_rubik_signal(1./60.,pose)
	assert(l.rubik_signal_group==3 and l.rubik_signal_state==2)
	l.update_rubik_signal(1./60.)
	assert(l.rubik_walk_green())
	var s=l.rubik_signal_visual
	assert(s.ped_lens_materials.size()==2)
	assert(s.ped_lens_materials[0].emission_energy_multiplier==0. and s.ped_lens_materials[1].emission_energy_multiplier>0.)
	for i in 4:assert(s.lens_materials[i*3].emission_energy_multiplier>0.)
	# Occupancy fixture only, not a production teleport.
	a.walk_crossing=c.id;l.rubik_signal_elapsed=l.RUBIK_WALK_ADMISSION
	l.update_rubik_signal(1./60.)
	assert(not l.rubik_walk_green() and l.rubik_signal_state==2 and s.ped_lens_materials[0].emission_energy_multiplier>0.)
	for i in 600:l.update_rubik_signal(1./60.)
	assert(l.rubik_signal_group==l.RUBIK_WALK_GROUP and l.rubik_signal_state==2)
	a.walk_crossing="";l.update_rubik_signal(1./60.)
	assert(l.rubik_signal_group==0 and l.rubik_signal_state==0)
	assert(s.ped_lens_materials[1].emission_energy_multiplier==0.)
	print("PASS player zebra holds 180 steps; 4 red car groups, 2 pedestrian lens states; committed pedestrian holds 600 steps, then vehicle green")
	g.queue_free();await process_frame;quit()
