extends SceneTree
# Diagnostic targeted to stage78 actual north-approach plan image: green
# terrain visible BETWEEN documented outer lane edge markings.
func _init():call_deferred("run")
func run():
	root.size=Vector2i(1280,720)
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var eye=Vector3(538.,105.,295.);g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
	g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL;g.camera.size=180.
	g.camera.position=eye;g.camera.look_at(Vector3(538.,-20.,295.),Vector3(0,0,-1))
	var mask=Image.new();assert(mask.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/streets.fm"))==OK)
	var rows=[]
	for xy in [[524,135],[530,140],[525,150],[530,150],[535,160],[530,170],[540,180],[535,190],[540,200],[542,210],[510,150],[570,150],[550,160],[560,180],[540,230]]:
		var screen=Vector2(xy[0],xy[1]);var f=g.camera.project_ray_origin(screen);var dir=g.camera.project_ray_normal(screen)
		g.prioritize(Vector3(f.x,0.,f.z));await physics_frame;await physics_frame
		var ray=PhysicsRayQueryParameters3D.create(f,f+dir*180.,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty():rows.append({"pixel":xy,"hit":null})
		else:
			var p=hit.position;var uv=Vector2(p.x+1070.,p.z+1040.)/Vector2(2048.,2016.)
			var ix=clampi(int(uv.x*mask.get_width()),0,mask.get_width()-1);var iz=clampi(int(uv.y*mask.get_height()),0,mask.get_height()-1)
			var m=mask.get_pixel(ix,iz)
			rows.append({"pixel":xy,"hit":[p.x,p.y,p.z],"collider":String(hit.collider.name),"ground":g.ground(p.x,p.z),"networkRGB":[m.r,m.g,m.b]})
	var out=FileAccess.open(OS.get_environment("RUBIK_MAST_AUDIT"),FileAccess.WRITE);out.store_string(JSON.stringify({"eye":[eye.x,eye.y,eye.z],"rows":rows},"\t"))
	print("NORTH GREEN PIXEL PROBE ",rows)
	g.queue_free();await process_frame;quit()
