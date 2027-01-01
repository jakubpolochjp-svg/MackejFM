extends SceneTree
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	game.busy=true
	await physics_frame
	var bridge=game.get_node("FrydaBridge")
	var faces=bridge.get_child(1).shape.get_faces()
	# The first 183 quads span the original opposing inner edges.
	var count=0
	for k in range(0,183*6,6):
		var a=faces[k].lerp(faces[k+1],.5)
		var b=faces[k+5].lerp(faces[k+2],.5)
		var centre=a.lerp(b,.5)
		var hit=game.bridge_at(centre+Vector3.UP*.43)
		assert(not hit.is_empty() and hit.collider==bridge and absf(hit.position.y-centre.y-.81)<.1)
		var across=(b-a);across.y=0.;across=across.normalized()
		for p in [a-across*1.65,b+across*1.65,a-across*5.65,b+across*5.65]:
			hit=game.bridge_at(p+Vector3.UP*.3)
			assert(not hit.is_empty() and hit.collider!=bridge and absf(hit.position.y-p.y)<.2,str(k,p,hit))
			count+=1
	print("PASS Fryda median 183 segments, clear lanes ",count)
	quit()
