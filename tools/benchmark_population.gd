extends SceneTree
# Fixed 60 Hz replay. Only StreetLife.tick is timed. Include spawn and crossing ticks.
func _init():call_deferred("run")
func run():
	var life=preload("res://street_life.gd").new()
	root.add_child(life)
	life.initialize()
	var far=Vector3(7000,0,5000)
	var costs=PackedInt32Array()
	var digest=HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	var counts=Vector2i.ZERO
	for start in [Vector3(2,1.7,13),Vector3(528,-16.5,299),Vector3(-451,0,1147),Vector3(1240,7,562),Vector3(-18,10,-745)]:
		for i in 900:
			var p=start+Vector3(i*.21-94.,0,0)
			var pose=Transform3D(Basis.looking_at(Vector3.RIGHT),p)
			var t=Time.get_ticks_usec()
			life.tick(1./60,p,p,p,far,1.,false,pose,12.6)
			costs.append(Time.get_ticks_usec()-t)
			counts+=Vector2i(life.vehicles.size(),life.walkers.size())
			if i%10==0:
				for a in life.vehicles+life.walkers:
					digest.update(var_to_bytes([a.root.transform,a.speed,a.at,a.brake]))
				for a in life.walkers:
					for bone in life.civilians.rig.tracks:
						digest.update(var_to_bytes(a.root.get_bone_pose_rotation(int(bone))))
	var total=0
	for cost in costs:total+=cost
	costs.sort()
	assert(counts.x>30000 and counts.y>30000)
	print("POP ticks ",costs.size()," agents ",counts," mean_us ",total/float(costs.size())," p95 ",costs[4275]," p99 ",costs[4455]," digest ",digest.finish().hex_encode())
	quit()
