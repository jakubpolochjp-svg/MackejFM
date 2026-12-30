extends SceneTree
var game
func _init():call_deferred("run")
func press(key):
	var event=InputEventKey.new()
	event.physical_keycode=key
	event.pressed=true
	game._unhandled_input(event)
func run():
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	for i in 25:await physics_frame
	press(KEY_M)
	press(KEY_6)
	for i in 20:await physics_frame
	assert(game.driving and game.car.is_on_floor())
	game.busy=true
	for i in 155:
		game.motion(1./60,1,0,false,false)
		game.remember_position()
		await physics_frame
	var p=game.car.position
	var v=game.speed
	var train=game.train.distance
	game.busy=false
	press(KEY_M)
	for i in 30:await physics_frame
	assert(game.district.visible and v>1 and game.speed==v and p==game.car.position and train==game.train.distance)
	# Model an occupied return point with a parked car on the traffic layer.
	var block=StaticBody3D.new()
	block.collision_layer=2
	var spot=Transform3D.IDENTITY
	for i in range(game.trail.size()-1,-1,-1):
		if game.trail[i].origin.distance_to(p)>=5.:
			spot=game.trail[i]
			break
	assert(spot!=Transform3D.IDENTITY)
	block.transform=spot
	game.add_child(block)
	var box=BoxShape3D.new()
	box.size=Vector3(1.81,1.34,4.2)
	game.shape(block,box,Vector3.UP*.69)
	await physics_frame
	press(KEY_M)
	press(KEY_BACKSPACE)
	for i in 5:await physics_frame
	assert(game.car.position.distance_to(spot.origin)>4.)
	block.queue_free()
	print(game.rescue_note," ",p.distance_to(game.car.position))
	assert(game.car.position.distance_to(p)>4.8 and absf(game.speed)<.5)
	# Stale trail from an earlier location must not teleport the player.
	var saved=game.car.position
	game.trail=[Transform3D(Basis.IDENTITY,saved+Vector3(250,0,0))]
	game.recover()
	assert(game.car.position==saved and game.rescue_note=="Zatím není volné místo pro návrat")
	# Empty history must also keep the current transform unchanged.
	game.trail.clear()
	game.recover()
	assert(game.car.position==saved)
	press(KEY_R)
	assert(game.trail.is_empty())
	press(KEY_M)
	press(KEY_9)
	await physics_frame
	assert(game.train.riding)
	press(KEY_R)
	press(KEY_M)
	press(KEY_TAB)
	press(KEY_8)
	for i in 32:await physics_frame
	assert(game.driving and game.car.is_on_floor())
	print("PASS map pause, recovery, train, reset and travel")
	quit()
