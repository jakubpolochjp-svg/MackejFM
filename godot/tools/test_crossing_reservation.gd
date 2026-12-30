extends SceneTree
# Two perpendicular routes with a shared conflict. Both must eventually
# clear the intersection, not merely avoid collisions by stopping forever.
func _init():call_deferred("run")
func run():
	var life=preload("res://street_life.gd").new()
	root.add_child(life)
	life.initialize()
	var far=Vector3(7000,0,5000)
	var pa=PackedVector3Array()
	var pb=PackedVector3Array()
	for x in range(-40,120):
		pa.append(Vector3(x,0,0))
		pb.append(Vector3(0,0,x))
	life.spawn_car(pa,25)
	life.spawn_car(pb,24)
	var a=life.vehicles[0]
	var b=life.vehicles[1]
	a.cruise=5.;b.cruise=5.
	a.speed=3.;b.speed=3.
	var yielded=0
	for i in 420:
		if i%4==0:
			life.predict_crossings()
			if life.crossing_limits.has(a) or life.crossing_limits.has(b):yielded+=1
		life.move_car(a,1./30,far,far,far)
		life.move_car(b,1./30,far,far,far)
		assert(not life.overlaps(a.root.transform,b.root.transform))
	assert(yielded>0)
	assert(a.root.position.x>18. and b.root.position.z>18.,"Crossing didn't clear")
	print("PASS crossing reservation: both passed; ",yielded," yield samples, position ",a.root.position.x," ",b.root.position.z)
	quit()
