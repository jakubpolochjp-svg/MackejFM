extends SceneTree
# Confirm actual renderer transforms for ALL 20 SO401 visible mast
# instances, paired 40 heads and exact positions/basis. Headless dummy
# is not accepted for this visual transform check.
func _init():call_deferred("run")
func run():
	assert(DisplayServer.get_name()!="headless","Requires real renderer")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var l=g.streetlights;var visible=l.get_node("RubikSO401VisibleMasts")
	var failures=[];var max_delta=0.;var max_basis=0.;var heads=0;var checked=0
	if not visible.visible or visible.multimesh.instance_count!=20 or l.rubik_design_placements.size()!=20 or l.high_heads.size()!=40:
		failures.append("runtime counts")
	for i in l.rubik_design_placements.size():
		var r=l.rubik_design_placements[i]
		var t=visible.multimesh.get_instance_transform(i)
		var p:Vector3=r.position;var h:Vector3=r.heading
		var b=Basis(h,Vector3.UP,h.cross(Vector3.UP))
		var d=t.origin.distance_to(p)
		var e=maxf(t.basis.x.distance_to(b.x),maxf(t.basis.y.distance_to(b.y),t.basis.z.distance_to(b.z)))
		max_delta=maxf(max_delta,d);max_basis=maxf(max_basis,e)
		if d>.001 or e>.0001:failures.append([r.id,d,e])
		else:checked+=1
		for side in [-1,1]:
			var v=t*(Vector3(2.5*side,11.96,0))
			var nearest=INF
			for q in l.high_heads.keys():nearest=minf(nearest,v.distance_to(q))
			if nearest>.001:failures.append([r.id,"head",side,nearest])
			else:heads+=1
	print("ACTUAL SO401 VISUAL ",checked," of 20 exact mast transforms, ",heads," head anchors /40, max position error ",max_delta," max basis error ",max_basis," failures ",failures)
	quit(0 if failures.is_empty() else 1)
