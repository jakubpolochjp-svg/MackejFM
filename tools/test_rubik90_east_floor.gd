extends SceneTree
# Actual dense local floor: precisely bound low/missing samples between
# compatible existing upper surfaces. A high curb is not a missing floor.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var origin=Vector3(538,-17,295)
	var axis=Vector3(.931816916,0,-.362928692)
	var normal=Vector3(.362928692,0,.931816916)
	var fails=[];var old=Vector3.INF;var rays=0;var upper=0
	for si in range(760,1681):
		var s=float(si)*.025
		var p=origin+axis*s
		if old.distance_to(p)>15.:
			g.prepare_still(p);g.prioritize(p);await physics_frame;await physics_frame;old=p
		var samples=[]
		for ni in range(320,501):
			var n=-float(ni)*.025
			var x=p+normal*n
			var q=PhysicsRayQueryParameters3D.create(x+Vector3.UP*2.,x-Vector3.UP*8.,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(q);rays+=1
			if not h.is_empty():samples.append([n,h.position.y,h.normal.y,str(h.collider.name)])
			else:samples.append([n,null,0.,"none"])
		var i=0
		while i<samples.size():
			var a=samples[i]
			if a[1]!=null and float(a[1])>=-17.24:
				i+=1;upper+=1;continue
			var j=i
			while i<samples.size() and (samples[i][1]==null or float(samples[i][1])<-17.24):i+=1
			if j==0 or i==samples.size():continue
			var l=samples[j-1];var b=samples[i]
			if float(l[2])<.85 or float(b[2])<.85 or absf(float(l[1])-float(b[1]))>.25 or maxf(float(l[1]),float(b[1]))>-16.75 or i-j>60:continue
			fails.append([s,l,b,i-j])
	print("RUBIK90 EAST FLOOR ",rays," actual rays; upper ",upper," bounded low holes ",fails)
	g.queue_free();await process_frame
	quit(0 if rays==166701 and fails.is_empty() else 1)
