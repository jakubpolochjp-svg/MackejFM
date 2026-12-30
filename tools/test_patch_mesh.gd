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
	var far_triangles=0
	var lod_edges=0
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
			var far=patch.mesh_for_tile(key,patch.raw_tile(key),4).surface_get_arrays(0)
			var far_v:PackedVector3Array=far[Mesh.ARRAY_VERTEX]
			var far_n:PackedVector3Array=far[Mesh.ARRAY_NORMAL]
			var far_uv:PackedVector2Array=far[Mesh.ARRAY_TEX_UV]
			far_triangles+=far[Mesh.ARRAY_INDEX].size()/3
			var edge_count=0
			for i in far_v.size():
				var p=far_v[i]
				if absf(p.x)!=64. and absf(p.z)!=48.:continue
				var idx=int((p.z+48.)/2.)*65+int((p.x+64.)/2.)
				assert(p==v[idx] and far_n[i]==n[idx] and far_uv[i]==uv[idx])
				edge_count+=1
			assert(edge_count==2*65+2*49-4)
			lod_edges+=edge_count
			verts_total+=v.size()
			triangles+=ix.size()/3
	var p=patch.rect.position+patch.SIZE*.5-patch.SOURCE_ORIGIN
	assert(patch.follow(p))
	await physics_frame
	assert(not patch.resident.is_empty())
	for b in patch.resident.values():
		assert(b.has_node("Surface") and b.get_node("Surface").material_override==patch.surface_material)
	assert(patch.follow(Vector2(9000,9000)) and patch.resident.is_empty())
	print("PASS patch ArrayMesh surfaces ",64," vertices ",verts_total," tris ",triangles," shared edge samples ",edges.size()," normals/UV exact; distant triangles ",far_triangles," full-res LOD edge samples ",lod_edges)
	quit()
