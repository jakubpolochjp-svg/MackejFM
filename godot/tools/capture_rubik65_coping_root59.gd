extends SceneTree
# Current main scene survey of the held SO401 exact design root and adjacent
# road levels. No scene modifications. Rays don't infer current as-built.
func _init():call_deferred("run")
func cast(g,p):
	var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,2.,p.y),Vector3(p.x,-50.,p.y),5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	var h=g.get_world_3d().direct_space_state.intersect_ray(q)
	if h.is_empty():return null
	return {"y":h.position.y,"normalY":h.normal.y,"body":String(h.collider.name)}
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var origin=Vector2(538.,295.);var axis=Vector2(.932,-.363).normalized();var n=Vector2(-axis.y,axis.x)
	var rows=[]
	for si in range(37):
		var s=108.5+si*.25;var center=origin+axis*s+n*14.
		g.prioritize(Vector3(center.x,-20.,center.y));await physics_frame;await physics_frame
		var vals=[]
		for k in range(41):
			var cross=9.+k*.25;var p=origin+axis*s+n*cross
			vals.append({"n":cross,"hit":cast(g,p)})
		rows.append({"s":s,"samples":vals})
	var out=FileAccess.open("user://rubik65_coping_59_support.json",FileAccess.WRITE);out.store_string(JSON.stringify(rows));print("COPING ROOT59 ",rows.size()," stations at 41 cross positions")
	quit()
