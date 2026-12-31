extends SceneTree
# Inspect each actual scene support at the public design coordinates.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik60_lighting_design.json"))
	var rows=[]
	for r in data.records:
		var p=Vector3(r.xz[0],0,r.xz[1]);g.prioritize(p);await physics_frame;await physics_frame
		var h=Vector3(r.heading[0],0,r.heading[1])
		var samples=[]
		for lateral in [-1.0,-.6,-.3,0.,.3,.6,1.0]:
			var q=p+h*lateral
			var ray=PhysicsRayQueryParameters3D.create(q+Vector3.UP*30.,q-Vector3.UP*100.,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
			var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
			if hit.is_empty():
				samples.append({"lateral":lateral,"miss":true});continue
			samples.append({"lateral":lateral,"y":hit.position.y,"normal":[hit.normal.x,hit.normal.y,hit.normal.z],"collider":String(hit.collider.name),"groundFunction":g.ground(q.x,q.z)})
		var row={"id":r.id,"xz":r.xz,"samples":samples}
		rows.append(row)
		print("LAMP SUPPORT ",row)
	var out=FileAccess.open("user://rubik60_lamp_support.json",FileAccess.WRITE);out.store_string(JSON.stringify(rows,"  "))
	quit(0)
