extends SceneTree
# Exact source-route stationary gridlock cases from the road trip; allow
# slow movement only where the actual collision dimensions remain clear.
func _init():call_deferred("run")
func run():
	var life=preload("res://street_life.gd").new();root.add_child(life);life.initialize()
	var cases=[
		[72,1790.4117207305,Vector3(3898.7097168,1.380229,1256.86242676),1.85874342918396,true],
		[20,941.161735727408,Vector3(3891.03759766,1.303043,1256.10131836),-2.38645148277283,true],
		[72,122.639206636084,Vector3(4067.11645508,3.365922,1501.68640137),-0.724952638149261,false]
	]
	var far=Vector3(7000,0,5000)
	for c in cases:
		life.spawn_car(life.lanes[c[0]],int(c[1]),c[0]);var a=life.vehicles[-1]
		a.at=c[1];a.speed=0.;a.cruise=5.;a.root.transform=life.route_pose(a,0.);a.forward=-a.root.basis.z
		var p=Transform3D(Basis(Vector3.UP,c[3]),c[2]);var allow=life.can_creep_past(a,p)
		assert(allow==c[4],str(c)+" "+str(allow))
		if allow:
			var begin=a.at
			for i in 420:
				life.move_car(a,1./60.,p.origin,p.origin,far,p,0.)
				assert(not life.precise_player_overlap(a.root.transform,p))
				if a.at-begin>4.:break
			if a.at-begin<=4.:push_error("clear turn advanced "+str(a.at-begin)+" speed "+str(a.speed)+" creep "+str(life.can_creep_past(a,p))+" limit "+str(life.car_obstacle_limit(a,p)));quit(1);return
			print("PASS stationary safe creep source route ",c[0]," advanced ",a.at-begin)
		else:print("PASS genuinely obstructed turn kept blocked ",c[0])
		life.vehicles.erase(a);a.root.queue_free();await process_frame
	life.queue_free();await process_frame;quit()
