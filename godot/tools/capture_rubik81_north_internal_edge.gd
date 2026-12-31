extends SceneTree
# Diagnostic targeted to stage80's actual same-camera north road A/B.
# A raised original road edge lies visibly inside the newly textured lane.
func _init():call_deferred("run")
func cast(g,a,b):
	var q=PhysicsRayQueryParameters3D.create(a,b,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func run():
	root.size=Vector2i(1280,720)
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var p=Vector3(510.5,-14.85,240.)
	g.prepare_still(p);g.prioritize(p);await physics_frame;await physics_frame
	var f=cast(g,p+Vector3.UP*2.,p-Vector3.UP*2.);assert(not f.is_empty())
	var eye=f.position+Vector3.UP*1.65
	g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=75.;g.camera.position=eye;g.camera.look_at(Vector3(524.,-16.5,271.))
	await physics_frame
	var rows=[]
	for xy in [[250,665],[270,652],[286,647],[300,645],[310,640],[330,630],[343,644],[365,600],[400,558],[420,537],[450,512],[475,500],[500,480],[520,462],[545,453],[570,440],[600,430],[625,420],[300,700],[550,650]]:
		var screen=Vector2(xy[0],xy[1]);var r=g.camera.project_ray_origin(screen);var dir=g.camera.project_ray_normal(screen)
		var hit=cast(g,r,r+dir*100.)
		if hit.is_empty():rows.append({"pixel":xy,"hit":null})
		else:
			var a=hit.position;var n=hit.normal;var b=hit.collider
			var children=[]
			for c in b.get_children():
				if c is MeshInstance3D or c is CollisionShape3D:children.append([str(c.name),str(c.get_class()),str(c.mesh.resource_path) if c is MeshInstance3D else str(c.shape.get_class())])
			rows.append({"pixel":xy,"hit":[a.x,a.y,a.z],"normal":[n.x,n.y,n.z],"collider":String(b.name),"path":str(b.get_path()),"shapeIndex":hit.shape,"children":children,"ground":g.ground(a.x,a.z)})
	var sections=[]
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik80_north_road_mask_qa.json"))
	for z in [235.,238.,240.,243.,246.,250.,254.,258.]:
		var row=d.bounds[roundi((z-233.)*8)]
		var left=float(row[1]);var right=float(row[2])
		g.prioritize(Vector3((left+right)*.5,0.,z));await physics_frame;await physics_frame
		var vals=[]
		for i in range(ceil((right-left)/.10)):
			var x=left+.05+i*.1
			if x>=right:break
			var y=g.ground(x,z);var at=Vector3(x,y,z);var h=cast(g,at+Vector3.UP*.8,at-Vector3.UP*.8)
			if not h.is_empty(): vals.append([x,h.position.y,str(h.collider.name),h.shape,y])
		sections.append({"z":z,"left":left,"right":right,"rows":vals})
	var out=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE);out.store_string(JSON.stringify({"eye":[eye.x,eye.y,eye.z],"rows":rows,"sections":sections},"\t"))
	print("NORTH INTERNAL EDGE PROBE ",rows)
	g.queue_free();await process_frame;quit()
