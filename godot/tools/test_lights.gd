extends SceneTree
func _init():call_deferred("run")
func ground(_x,_z):return 0.
func run():
	var system=preload("res://street_lights.gd").new()
	root.add_child(system)
	system.initialize(self)
	assert(system.count==4422)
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
	quit()
