extends SceneTree
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	game.busy=true
	await physics_frame
	var total=0
	var missing=0
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://world/bridge_checks.fm")):
		var point=Vector3(row[1],row[2],row[3])
		var hit=game.bridge_at(point)
		var height=game.road_height(point+Vector3.UP*.32)
		if hit.is_empty() or absf(hit.position.y-point.y)>.15 or height<point.y-.15:
			print("MISS ",row," wheel ",height)
			missing+=1
		total+=1
	print("PASS bridge profiles " if missing==0 else "FAIL bridge profiles ",total," missing ",missing)
	quit(0 if missing==0 and total>=36 else 1)
