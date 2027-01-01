extends SceneTree
func _init():call_deferred("run")
func old_lookup(g,point:Vector2):
	for entry in g.terrain_patches.values():
		var p=entry.node
		if p.contains(point):return p
	return null
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	assert(g.terrain_patches.size()==12)
	var samples=PackedVector2Array()
	var f=FileAccess.open("res://tools/mistek_dobra.fm",FileAccess.READ)
	var n=f.get_32()
	samples=f.get_buffer(n*8).to_vector2_array()
	assert(samples.size()==n)
	for e in g.terrain_patches.values():
		var r:Rect2=e.rect
		assert(not r.grow(128.).intersects(g.core_prefetch))
		samples.append(r.get_center())
		for j in 17:
			for d in [-.02,-.001,0.,.001,.02]:
				for side in [0.,1.]:
					samples.append(r.position+Vector2(r.size.x*side+d,r.size.y*j/16.))
					samples.append(r.position+Vector2(r.size.x*j/16.,r.size.y*side+d))
	for point in samples:assert(g.patch_at(point)==old_lookup(g,point),str(point))
	for i in 3:
		var t=Time.get_ticks_usec()
		for p in samples:old_lookup(g,p)
		var prev=Time.get_ticks_usec()-t
		t=Time.get_ticks_usec()
		for p in samples:g.patch_at(p)
		print("lookup us ",prev," -> ",Time.get_ticks_usec()-t)
	var last=g.terrain_patches.keys().back()
	var center=g.terrain_patches[last].rect.get_center()
	assert(g.patch_at(center)!=null)
	g.disable_patch(last)
	assert(g.patch_at(center)==null and g.patch_entries.size()==11)
	print("PASS region lookup ",samples.size()," queries, all patch borders and unload")
	g.queue_free()
	await process_frame
	quit()
