extends SceneTree
# Isolated controller-state regression. Actual movement is independently
# covered by stop/go and 600-second population tests. No real road control.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.life.rubik_signal_enabled=true
	var l=g.life;var idx=l.rubik_route_begin+4;var row=l.rubik_signal_rows[idx]
	l.spawn_car(l.lanes[idx],int(row.lineAt)+5,idx)
	var a=l.vehicles[0];l.rubik_signal_group=0;l.rubik_signal_state=2;l.rubik_signal_elapsed=3.
	assert(not l.rubik_clear())
	for i in 300:l.update_rubik_signal(1./60.)
	assert(l.rubik_signal_group==0 and l.rubik_signal_state==2 and l.rubik_signal_clearance_ticks==300)
	# Move fixture to documented exit state, not runtime teleport.
	a.at=float(row.exitAt)+1.
	assert(l.rubik_clear())
	var lower=l.rubik_route_begin;l.spawn_car(l.lanes[lower],int(l.rubik_signal_rows[lower].spawnBefore),lower)
	assert(l.rubik_clear())
	l.update_rubik_signal(1./60.)
	assert(l.rubik_signal_group==1 and l.rubik_signal_state==0)
	var s=l.rubik_signal_visual
	assert(is_instance_valid(s) and s.approach==1 and s.phase==0 and s.lens_materials.size()==12)
	for i in 4:
		for j in 3:
			var expected=(j==2 if i==1 else j==0)
			assert((s.lens_materials[i*3+j].emission_energy_multiplier>0.)==expected)
	print("PASS all-red clearance held 300 ticks, lower bypass, next green and 12 visual lens states")
	g.queue_free();await process_frame;quit()
