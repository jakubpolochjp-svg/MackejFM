extends SceneTree
func _init():call_deferred("run")
func run():
	var t=preload("res://road_trip_task.gd").new();assert(t.initialize())
	for which in 2:
		var route=t.routes[which]
		assert(t.begin(which,route[0]))
		var forward=(route[45]-route[0]).normalized()
		assert(t.guidance(forward)=="↑ trasa • M",t.guidance(forward))
		assert(t.guidance(-forward)=="↓ trasa • M")
		assert(t.guidance(forward.rotated(Vector3.UP,PI/2.))=="→ trasa • M",t.guidance(forward.rotated(Vector3.UP,PI/2.)))
		assert(t.guidance(forward.rotated(Vector3.UP,-PI/2.))=="← trasa • M")
		assert(t.guidance(Vector3.ZERO)=="M mapa")
		var cp=t.checkpoints.size()-1
		t.checkpoint=cp;t.last=t.checkpoints[cp]
		assert(t.guidance(forward)=="Zastav v cíli")
		t.last=Vector3(-15000,0,-15000)
		assert(t.guidance(forward)=="Mimo trasu • M")
		t.cancel("Jízda přerušena")
		assert(t.message()=="Jízda přerušena")
		for i in 190:t.advance(Vector3.ZERO,false,0.,1./30.)
		assert(t.message()=="")
	print("PASS directional cue in both tours, off route, arrival, expiring cancel notice")
	quit()
