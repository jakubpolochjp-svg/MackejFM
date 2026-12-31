extends SceneTree
# Original three held underside triangles are overlapped by visible coping
# roof 450mm above. Do not duplicate extra lower collision if top protects them.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	# Source indices define the physical fixtures. The live visual S10 may
	# be locally clipped; the exact original file is deliberately preserved.
	var mesh=g.assets.mesh("rubik50_structures")
	var arr=mesh.surface_get_arrays(8);var v=arr[Mesh.ARRAY_VERTEX];var ix=arr[Mesh.ARRAY_INDEX]
	var excludes=[g.player.get_rid(),g.car.get_rid()]
	var failures=[];var n=0;var max_delta=0.
	for i in [4,1282,2788]:
		var a=v[ix[i*3]];var b=v[ix[i*3+1]];var c=v[ix[i*3+2]]
		var center=(a+b+c)/3.
		g.prioritize(center);await physics_frame;await physics_frame
		for j in range(1,12):
			for k in range(1,12-j):
				var u=float(j)/12.;var w=float(k)/12.
				var p=a+(b-a)*u+(c-a)*w
				var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.70,p+Vector3.UP*.33,5,excludes);q.hit_back_faces=true
				var h=g.get_world_3d().direct_space_state.intersect_ray(q);n+=1
				if h.is_empty():failures.append([i,j,k,"missing upper"]);continue
				var d=absf(h.position.y-p.y-.45);max_delta=maxf(max_delta,d)
				if d>.002 or String(h.collider.name)!="RubikOriginalSupport8":failures.append([i,j,k,d,String(h.collider.name)])
	print("THREE HELD UNDERSIDES ",n," actual upper support rays max delta ",max_delta," failures ",failures)
	quit(0 if failures.is_empty() else 1)
