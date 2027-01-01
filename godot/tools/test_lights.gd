extends SceneTree
func _init():call_deferred("run")
func run():
	var city=load("res://main.tscn").instantiate()
	root.add_child(city)
	await physics_frame
	city.busy=true
	var system=city.streetlights
	var replaced={}
	for file in ["rubik60_lighting_support","rubik63_lighting_end_extensions"]:
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/"+file+".json"))
		for item in data.removedOldGeneric:replaced[int(item.index)]=true
	assert(system.count==4414-replaced.size())
	assert(system.rubik_design_count==20 and system.high_heads.size()==40)
	assert(system.units.size()==6 and not system.cells.is_empty())
	for group in system.cells.values():
		var p=group[0]
		system.update_lights(p,1.,false)
		assert(system.selected.size()>0 and system.selected.size()<=6)
		assert(system.units[0].position.distance_to(p)<.1)
		system.update_lights(p,1.,true)
		assert(system.selected.size()<=3)
		system.update_lights(p,0.,false)
		for light in system.units:assert(not light.visible)
	print("PASS lamp pool and day/night transitions in ",system.cells.size()," cells")
	city.queue_free()
	await process_frame
	quit()
