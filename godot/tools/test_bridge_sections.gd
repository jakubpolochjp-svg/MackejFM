extends SceneTree

# Compare multisets of actual submitted triangles including all attributes
# and winding. Count repeated triangles instead of deduplicating them.
func collect(mesh:ArrayMesh,counts:Dictionary,delta:int):
	assert(mesh.get_surface_count()==1)
	var a=mesh.surface_get_arrays(0)
	var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var normal:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
	var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var color:PackedColorArray=a[Mesh.ARRAY_COLOR]
	var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	for i in range(0,ix.size(),3):
		var face=[]
		for j in 3:
			var k=ix[i+j]
			face.append(pos[k])
			face.append(normal[k])
			face.append(uv[k])
			face.append(color[k])
		var n=counts.get(face,0)+delta
		assert(n>=0)
		if n==0:counts.erase(face)
		else:counts[face]=n

func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g)
	await physics_frame
	g.busy=true
	var catalog=preload("res://bridge_sections.gd").new().catalog
	var total=0
	for id in catalog:
		var parent=g.get_node("FrydaBridge") if id=="fryda_bridge" else g
		var group=parent.get_node(id)
		assert(group.get_child_count()==int(catalog[id].sections))
		var counts={}
		var original=g.assets.mesh(id)
		collect(original,counts,1)
		for piece in group.get_children():
			assert(piece.global_transform==Transform3D.IDENTITY and piece.visible)
			assert(piece.mesh.surface_get_material(0)==original.surface_get_material(0))
			if id.ends_with("deck_outer"):assert(piece.material_override.shader==preload("res://bridge.gdshader"))
			else:assert(piece.material_override==null)
			collect(piece.mesh,counts,-1)
			total+=piece.mesh.surface_get_array_index_len(0)/3
		assert(counts.is_empty())
	assert(total==75261)
	print("PASS bridge sections ",total," triangles, positions, winding, normals, colors, UVs and materials")
	g.queue_free()
	await process_frame
	quit()
