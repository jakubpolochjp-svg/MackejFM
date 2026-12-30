extends SceneTree
# Regression from the exact traffic sample captured on the Místek–Dobrá trip.
# The player follows the packed lane without auto-braking; compare NPC response
# before and after the approaching-player reservation, without teleporting NPC.
func _init():call_deferred("run")
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	assert(hz in [30,60]);var dt=1./hz
	var life=preload("res://street_life.gd").new();root.add_child(life);life.initialize()
	assert(life.lanes[193].size()==509)
	var f=FileAccess.open("res://tools/mistek_dobra_lanes.fm",FileAccess.READ)
	var n=f.get_32();var coords=f.get_buffer(n*8).to_float32_array()
	var route=PackedVector3Array()
	for i in n:route.append(Vector3(coords[i*2],-20.8,coords[i*2+1]))
	life.spawn_car(life.lanes[193],278,193)
	var a=life.vehicles[0];var far=Vector3(7000,0,5000)
	var results=[]
	for use_reservation in [false,true]:
		a.at=278.41259940667;a.speed=8.17040201119769;a.cruise=8.2
		a.root.transform=life.route_pose(a,0.);a.forward=-a.root.basis.z
		var player_speed=13.45;var player_index=2567.6;var overlaps=0;var reservations=0;var gap=INF
		for step in roundi(230.*hz/60.):
			var pos=route[int(player_index)].lerp(route[int(player_index)+1],fposmod(player_index,1.))
			var forward=(route[int(player_index)+2]-route[int(player_index)-2]).normalized()
			var player=Transform3D(Basis.looking_at(forward),pos)
			if step%maxi(1,roundi(.12*hz))==0:
				life.predict_crossings()
				if use_reservation:life.predict_player_crossings(player,player_speed)
				if life.crossing_limits.has(a):reservations+=1
			life.move_car(a,dt,player.origin,player.origin,far,player)
			if life.overlaps(a.root.transform,player):overlaps+=1
			gap=minf(gap,player.origin.distance_to(a.root.position))
			player_index+=player_speed*dt
		results.append({"reservation":use_reservation,"overlap_steps":overlaps,"reservation_samples":reservations,"min_center_gap":gap})
	print("SLEZSKA fixture ",hz," Hz ",results)
	assert(results[0].overlap_steps>0,"old conflict not reproduced")
	assert(results[1].overlap_steps==0 and results[1].reservation_samples>0,"moving-player reservation did not clear exact conflict")
	print("PASS exact Slezská crossing regression")
	life.queue_free();await process_frame;quit()
