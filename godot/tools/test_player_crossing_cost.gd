extends SceneTree
# Isolated CPU cost of one moving-player reservation at dense synthetic
# crossing. No renderer, scene streaming or FPS measurement.
func _init():call_deferred("run")
func run():
	var life=preload("res://street_life.gd").new();root.add_child(life);life.initialize()
	for i in 14:
		var path=PackedVector3Array()
		var direction=Vector3.RIGHT.rotated(Vector3.UP,float(i)*PI/7.)
		var offset=direction.cross(Vector3.UP)*(1.2 if i%2==0 else -1.2)
		for j in range(-60,61):path.append(direction*j+offset)
		life.spawn_car(path,42+i%5)
		life.vehicles[-1].speed=8.
	var player=Transform3D(Basis.looking_at(Vector3.FORWARD),Vector3(0,0,15))
	var values=[]
	for i in 360:
		life.crossing_limits.clear()
		var start=Time.get_ticks_usec()
		life.predict_player_crossings(player,12.)
		var t=Time.get_ticks_usec()-start
		if i>=60:values.append(t)
	values.sort()
	var total=0.
	for v in values:total+=v
	print("PASS player crossing CPU us avg ",total/values.size()," p50 ",values[values.size()/2]," p95 ",values[int(values.size()*.95)]," max ",values.back()," (14 agents, 300 samples)")
	life.queue_free();await process_frame;quit()
