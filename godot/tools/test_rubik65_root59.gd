extends SceneTree
# Confirm exact twentieth design mast visible transform and actual supporting
# collision, without creating an invisible mast/rail obstruction.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik65_root59_qa.json"))
	var p=Vector3(data.position[0],data.position[1],data.position[2])
	g.prioritize(p);await physics_frame;await physics_frame
	var l=g.streetlights;var visible=l.get_node("RubikSO401VisibleMasts")
	var pos=visible.multimesh.get_instance_transform(visible.multimesh.instance_count-1).origin
	var support=g.get_node("RubikSO401Coping59");var mast=l.get_node("RubikSO401SupportedMasts")
	var failures=[];var checked=0;var max_delta=0.;var shaft_hits=0
	var headless=DisplayServer.get_name()=="headless"
	var intended=l.rubik_design_placements[-1]
	if l.rubik_design_count!=20 or l.high_heads.size()!=40 or intended.id!=59 or intended.position.distance_to(p)>.001:
		failures.append(["intended fixture",intended,p])
	# The dummy rendering server returns zero from MultiMesh transform getters.
	# In an actual renderer this exact visual transform must independently pass.
	if not headless and pos.distance_to(p)>.001:failures.append(["visible fixture",pos,p])
	for i in 16:
		var a=TAU*i/16.;var q=p+Vector3(cos(a),0,sin(a))*.14
		var ray=PhysicsRayQueryParameters3D.create(q+Vector3.UP*.15,q-Vector3.UP*.15,5,[mast.get_rid(),g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty() or hit.collider!=support:failures.append(["ring",i])
		else:checked+=1;max_delta=maxf(max_delta,absf(hit.position.y-p.y))
	for i in 4:
		var a=TAU*i/4.;var q=p+Vector3.UP*2.;var v=Vector3(cos(a),0,sin(a))
		var ray=PhysicsRayQueryParameters3D.create(q+v*.45,q-v*.45,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
		var hit=g.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty() or hit.collider!=mast:failures.append(["shaft",i,String(hit.collider.name) if not hit.is_empty() else "miss"])
		else:shaft_hits+=1
	# Lower shaft and small flange footprint are clear of original solids;
	# exclude only the new support and new mast being deliberately tested.
	var capsule=CylinderShape3D.new();capsule.radius=.145;capsule.height=2.
	var q=PhysicsShapeQueryParameters3D.new();q.shape=capsule;q.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*1.04);q.collision_mask=5
	q.exclude=[support.get_rid(),mast.get_rid(),g.player.get_rid(),g.car.get_rid()]
	var others=g.get_world_3d().direct_space_state.intersect_shape(q)
	if not others.is_empty():failures.append(["original physical object overlap",others.size()])
	print("ROOT59 intended ",intended.position," actual renderer transform ",pos if not headless else "unobservable in headless"," ring ",checked," max ",max_delta," shaft directional hits ",shaft_hits," original collider overlap ",others.size()," failures ",failures)
	quit(0 if failures.is_empty() else 1)
