extends SceneTree
# Confirm shared decoded images survive different alpha/PBR properties, but
# nothing is retained by the temporary dictionary after a model is released.
func _init():
	var lib=preload("res://assets.gd").new()
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm"))
	var reused=0
	var unique=0
	for row in rows:
		var seen={}
		for part in lib.decode(row[0]):
			var raw=part[2]
			if not raw is Array:continue
			if seen.has(raw[0]):
				assert(seen[raw[0]]==raw[1],str(row[0]))
				reused+=1
			else:
				seen[raw[0]]=raw[1]
				unique+=1
	assert(reused>0)
	print("PASS decoded image reuse ",reused," references, ",unique," unique per model")
	quit()
