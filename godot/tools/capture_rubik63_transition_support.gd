extends SceneTree
# Current game lower/upper approach heights near registered design transition.
# No runtime geometry modification. Actual physics rays, independently sampled.
func _init():call_deferred("run")
func probe(g,xz,y0,y1):
	var p=Vector3(xz.x,0,xz.y)
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*y0,p+Vector3.UP*y1,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	var h=g.get_world_3d().direct_space_state.intersect_ray(q)
	if h.is_empty():return null
	return {"y":h.position.y,"normalY":h.normal.y,"kind":String(h.collider.name)}
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_west_transition_profiles.json"))
	var n=Vector2(data.normal[0],data.normal[1])
	var result=[]
	for w in data.walls:
		var list=[];var focus=Vector3.INF
		for r in w.rows:
			var p=Vector2(r.centerXZ[0],r.centerXZ[1])
			var spot=Vector3(p.x,-22,p.y)
			if focus.distance_to(spot)>6.:
				g.prioritize(spot);await physics_frame;await physics_frame;focus=spot
			var sign_=1. if w.wall=="R2" else -1.
			var inner=p+n*sign_*r.widthM*.5
			var outer=p-n*sign_*r.widthM*.5
			var low=[]
			for x in [.2,.7,1.3,2.0,2.8]:
				low.append(probe(g,inner+n*sign_*x,0.,-50.))
			var up=[]
			for x in [.2,.6,1.2,2.0,2.8]:
				up.append(probe(g,outer-n*sign_*x,0.,-50.))
			var cap=[]
			for u in [0.,.2,.5,.8,1.]:
				cap.append(probe(g,inner.lerp(outer,u),0.,-50.))
			list.append({"stationM":r.stationM,"lower":low,"upper":up,"center":cap})
		result.append({"wall":w.wall,"rows":list})
		print("WEST SUPPORT ",w.wall," rows ",list.size())
	var out=FileAccess.open("user://rubik63_transition_support.json",FileAccess.WRITE);out.store_string(JSON.stringify(result))
	quit()
