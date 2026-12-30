extends SceneTree
# Confirm geometric vehicle clearance using the production traffic mover.
func _init():call_deferred("run")
func run():
	var life=preload("res://street_life.gd").new()
	root.add_child(life)
	life.initialize()
	var far=Vector3(7000,0,5000)
	var path=PackedVector3Array()
	for z in range(-40,80):path.append(Vector3(1.22,0,z))
	life.spawn_car(path,20)
	var a=life.vehicles[0]
	a.cruise=5.
	a.speed=0.
	var other=Transform3D(Basis.looking_at(Vector3.FORWARD),Vector3(-1.22,0,0))
	for i in 300:
		life.move_car(a,1./30,other.origin,other.origin,far,other)
		assert(not life.overlaps(a.root.transform,other))
	assert(a.root.position.z>12.,"Adjacent lane falsely blocked")
	var passed_z=a.root.position.z
	a.root.position=path[20]
	a.root.basis=Basis.looking_at(Vector3.BACK)
	a.forward=Vector3.BACK
	a.at=20.
	a.speed=0.
	other.origin=Vector3(1.22,0,0)
	for i in 300:
		life.move_car(a,1./30,other.origin,other.origin,far,other)
		assert(not life.overlaps(a.root.transform,other))
	assert(a.root.position.z<=-4.9 and absf(a.speed)<.2,"Same lane was not blocked")
	print("PASS adjacent lane cleared to ",passed_z,", occupied lane stop ",a.root.position.z)
	quit()
