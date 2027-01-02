extends SceneTree

func _init():
	var lib=preload("res://assets.gd").new()
	var houses=JSON.parse_string(FileAccess.get_file_as_string("res://world/houses.fm"))
	var ids={}
	var count=0
	var total=0
	for row in houses:
		assert(not ids.has(row[0]))
		ids[row[0]]=true
		if row[1].begins_with("Zámecké nám."):count+=1
		var walls=PackedVector3Array()
		var m=lib.mesh(row[0],walls)
		assert(walls.size()>0,row[0])
		var faces=0
		for i in m.get_surface_count():
			faces+=m.surface_get_array_index_len(i)/3
		assert(faces==int(row[5]))
		total+=faces
	assert(count==31 and ids.size()==152)
	assert(lib.detail.size()==1251 and lib.saved_faces>0)
	print("Distant building triangles ",total-lib.saved_faces," saved ",lib.saved_faces)
	print("PASS ",ids.size()," buildings, ",count," square, ",total," triangles, ",lib.textures.size()," maps")
	quit()
