extends SceneTree

func _init():
	var lib=preload("res://assets.gd").new()
	var keys={}
	var slots={}
	var proxy={}
	for key in lib.owners:
		var mesh=lib.mesh(key)
		var values=mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2]
		for v in values:
			if v.x>0:proxy[int(v.x)]=true
	var total=0
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")):
		assert(not keys.has(row[0]) and not slots.has(row[7]))
		keys[row[0]]=true
		slots[row[7]]=true
		assert(proxy.has(int(row[7])) or row[0].begins_with("AUX."),row[0])
		assert(row[2]>-1070 and row[2]<5330 and row[4]>-1808 and row[4]<2032)
		var mesh=lib.mesh(row[0])
		var faces=0
		for i in mesh.get_surface_count():
			faces+=mesh.surface_get_array_index_len(i)/3
		assert(faces==int(row[5]),row[0])
		total+=faces
	assert(total==1933237 and keys.size()==1099 and proxy.size()==1093)
	print("PASS additional models ",keys.size()," triangles ",total," LOD saving ",lib.saved_faces," mapped replacements ",proxy.size())
	quit()
