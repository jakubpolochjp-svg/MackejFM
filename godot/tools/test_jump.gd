extends SceneTree
# Test actual city player collision, one grounded jump, no midair double jump.
func _init():call_deferred("run")
func press_space(game):
	var e=InputEventKey.new()
	e.physical_keycode=KEY_SPACE
	e.pressed=true
	game._unhandled_input(e)
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	for i in 30:
		game.motion(1./60.,0,0,false,false)
		await physics_frame
	assert(game.player.is_on_floor())
	var base=game.player.position
	game.busy=false
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	press_space(game)
	# Headless display may refuse cursor capture; exercise same queue in that
	# environment without claiming a physical keyboard event was seen.
	if not game.jump_requested:
		assert(DisplayServer.get_name()=="headless")
		game.jump_requested=true
	game.busy=true
	var peak=base.y
	var air=0
	var landed=false
	for i in 100:
		if i==10:game.jump_requested=true # repeated press in midair, must not launch again
		game.motion(1./60.,0,0,false,false)
		await physics_frame
		peak=maxf(peak,game.player.position.y)
		if not game.player.is_on_floor():air+=1
		elif i>20:landed=true;break
	assert(air>10 and landed)
	assert(peak-base.y>.55 and peak-base.y<1.05)
	assert(absf(game.player.position.y-base.y)<.06)
	assert(absf(game.player.floor_snap_length-.45)<.00001)
	game.driving=true
	game.jump_requested=true
	game.motion(1./60.,0,0,true,false)
	assert(not game.jump_requested)
	print("PASS grounded jump apex ",peak-base.y,"m; airborne frames ",air,"; no double-jump; vehicle queue cleared")
	quit()
