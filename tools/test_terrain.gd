extends SceneTree

func _init():
	var lib=preload("res://assets.gd").new()
	var heights=FileAccess.get_file_as_bytes("res://world/height.fm").to_float32_array()
	assert(heights.size()==897*577)
	var far_count=0
	for i in 42:
		var tile=lib.mesh("land"+(str(i) if i else ""))
		var a=tile.surface_get_arrays(0)
		var points=a[Mesh.ARRAY_VERTEX]
		assert(points.size()==129*97)
		assert(a[Mesh.ARRAY_INDEX].size()==128*96*6)
		var far_tile=lib.mesh("far"+str(i))
		var low=far_tile.surface_get_arrays(0)
		var border={}
		for p in low[Mesh.ARRAY_VERTEX]:border[p]=true
		far_count+=low[Mesh.ARRAY_INDEX].size()/3
		for j in points.size():
			var p=points[j]
			var x=(i%7)*128+j%129
			var z=floori(i/7.)*96+floori(j/129.)
			assert(p.is_finite() and p.x==x-174 and p.z==z-368)
			assert(p.y==heights[z*897+x])
			if x%128==0 or z%96==0:assert(border.has(p),str(i))
	print("Near ",42*128*96*2," distant ",far_count)
	print("PASS terrain tiles, shared edges and heights")
	quit()
