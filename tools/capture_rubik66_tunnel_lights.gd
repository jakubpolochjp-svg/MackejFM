extends SceneTree
# Current real collision surfaces in the road tunnel at twelve historical
# illustrative fixture locations. No model or road modification.
func _init():call_deferred("run")
func cast(g,a,b):
	var q=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var start=Vector3(518.025,-20.56,303.06);var finish=Vector3(556.355,-20.56,288.065)
	var along=(finish-start).normalized();var side=Vector3(-along.z,0,along.x)
	var rows=[];var failures=[]
	for direction in [-1,1]:
		for i in 6:
			var center=start.lerp(finish,(float(i)+.5)/6.)
			g.prioritize(center);await physics_frame;await physics_frame
			var outward=side*direction;var old=center+outward*7.75
			var floor=cast(g,center-Vector3.UP*.5,center-Vector3.UP*7.)
			# Ray from interior to actual wall, above road and below soffit.
			var wall=cast(g,center,center+outward*12.)
			var roof=cast(g,center,center+Vector3.UP*5.)
			if wall.is_empty() or floor.is_empty():failures.append([direction,i,"wall/floor"]);continue
			var p=wall.position
			var row={"side":direction,"index":i,"old":[old.x,old.y,old.z],"wall":[p.x,p.y,p.z],"out":[outward.x,outward.y,outward.z],"wallCollider":String(wall.collider.name),"wallNormal":[wall.normal.x,wall.normal.y,wall.normal.z],"oldDeltaM":(p-old).dot(outward),"floorY":floor.position.y,"heightAboveRoad":p.y-floor.position.y,"roofY":null if roof.is_empty() else roof.position.y}
			rows.append(row);print("TUNNEL LAMP ",row)
	var out=FileAccess.open("user://rubik66_tunnel_lights.json",FileAccess.WRITE);out.store_string(JSON.stringify({"rows":rows,"failures":failures},"  "))
	quit(0 if failures.is_empty() else 1)
