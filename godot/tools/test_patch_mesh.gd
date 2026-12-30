extends SceneTree
# Actual decoded patch textures, mesh arrays, shared normals/UV and bounded
# streaming. Dummy driver cannot verify fragments on a physical GPU.
func _init():call_deferred("run")
func run():
	var height_dir=""
	var surface_dir=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--patch-dir="):height_dir=arg.get_slice("=",1)
		if arg.begins_with("--surface-dir="):surface_dir=arg.get_slice("=",1)
	var patch=preload("res://height_patch.gd").new()
	root.add_child(patch)
	assert(patch.initialize(height_dir))
	assert(patch.attach_surface(surface_dir))
	assert(patch.surface_material.get_shader_parameter("streets").get_size()==Vector2(1024,768))
	var edges={}
	var verts_total=0
	var triangles=0
	for z in 8:
		for x in 8:
			var key=Vector2i(x,z)
			var mesh=patch.mesh_for_tile(key,patch.raw_tile(key))
			assert(mesh!=null)
			var a=mesh.surface_get_arrays(0)
			var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
			var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
			var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			assert(v.size()==65*49 and n.size()==v.size() and uv.size()==v.size() and ix.size()==64*48*6)
			for i in v.size():
				assert(v[i].is_finite() and n[i].is_finite() and absf(n[i].length()-1.)<.00001)
				var row=i/65
				var col=i%65
				if col!=0 and col!=64 and row!=0 and row!=48:continue
				# Use integer global sample coordinates to compare shared edges.
				var global=Vector2i(x*64+col,z*48+row)
				var value=[v[i].y,n[i],uv[i]]
				if edges.has(global):assert(edges[global]==value,"Shared vertex, normal or UV differs "+str(global))
				else:edges[global]=value
			verts_total+=v.size()
			triangles+=ix.size()/3
	var p=Vector2(5160+64-1110,3102+48-1070)
	assert(patch.follow(p))
	await physics_frame
	for b in patch.resident.values():
		assert(b.has_node("Surface") and b.get_node("Surface").material_override==patch.surface_material)
	assert(patch.follow(Vector2(9000,9000)) and patch.resident.is_empty())
	print("PASS patch ArrayMesh surfaces ",64," vertices ",verts_total," tris ",triangles," shared edge samples ",edges.size()," normals/UV exact")
	quit()
