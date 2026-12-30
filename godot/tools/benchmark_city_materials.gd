extends SceneTree
# Fixed loading order and a moving window of 110 meshes. No rendering.
func _init():call_deferred("run")
func run():
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm"))
	var library=preload("res://assets.gd").new()
	var window=[]
	var total=0
	var durations=[]
	var start=Time.get_ticks_usec()
	for row in rows:
		var before=Time.get_ticks_usec()
		var parts=library.decode(row[0])
		window.append(library.upload(parts))
		if window.size()>110:window.pop_front()
		total+=parts.size()
		durations.append(Time.get_ticks_usec()-before)
	var elapsed=Time.get_ticks_usec()-start
	durations.sort()
	print("BENCH ",elapsed," us surfaces ",total," median ",durations[durations.size()/2]," p95 ",durations[int(durations.size()*.95)]," cache ",library.textures.size())
	quit()
