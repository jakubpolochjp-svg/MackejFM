extends SceneTree
func _init():call_deferred("run")
func run():
	var life=preload("res://street_life.gd").new()
	root.add_child(life)
	life.initialize()
	var far=Vector3(7000,0,5000)
	var total=0
	var min_gap=100.
	var moved=0.
	var sampled={}
	for start in [Vector3(2,1.7,13),Vector3(-18,10,-745),Vector3(1240,7,562),Vector3(4825,10,1695)]:
		for i in 550:
			var before=Time.get_ticks_usec()
			life.tick(1./30,start,start,far,far,1.,false)
			total+=Time.get_ticks_usec()-before
			for a in life.vehicles:
				assert(a.root.transform.is_finite())
				sampled[a.variant]=true
				moved+=a.speed/30.
				for b in life.vehicles:
					if a==b:continue
					assert(not life.overlaps(a.root.transform,b.root.transform))
					min_gap=minf(min_gap,a.root.position.distance_to(b.root.position))
			for a in life.walkers:
				assert(a.root.transform.is_finite() and a.root.get_bone_count()==65)
		print("Local ",start," cars ",life.vehicles.size()," walkers ",life.walkers.size()," minimum centre gap ",min_gap)
	print("Average tick us ",total/2200.," travelled ",moved)
	assert(sampled.size()==4 and moved>500)
	life.tick(.016,life.focus,life.focus,far,far,0.,true)
	assert(life.vehicles.size()<=7 and life.walkers.size()<=6)
	for i in 24:
		var s=life.civilians.create(i)
		root.add_child(s)
		life.civilians.pose(s,i,.38,true)
		var feet=s.get_bone_global_pose(s.find_bone("foot_l")).origin
		assert(feet.is_finite() and absf(feet.y)<.8)
		s.free()
	print("PASS civilian skins, walking cycles and vehicle movement")
	quit()
