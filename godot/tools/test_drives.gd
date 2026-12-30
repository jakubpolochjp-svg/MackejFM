extends SceneTree
var game
func _init():call_deferred("run")
func run():
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	game.busy=true
	var data=FileAccess.open("res://tools/drives.fm",FileAccess.READ)
	var failed=0
	var total=0.
	var section=-1
	while data.get_position()<data.get_length():
		var route=data.get_buffer(data.get_32()*12).to_vector3_array()
		section+=1
		if "--approaches" in OS.get_cmdline_user_args():
			if section==2:route=route.slice(550,830)
			elif section==3:route=route.slice(825,1040)
			else:continue
		game.reset()
		var car=game.car
		car.position=route[0]+Vector3.UP*.15
		var forward=route[5]-route[0]
		car.rotation.y=atan2(-forward.x,-forward.z)
		game.prioritize(car.position)
		game.player.position=car.position+car.basis.x*2
		game.interact()
		var progress=0
		var stuck=0
		var airborne=0
		var speed=0.
		var worst=0.
		var dt=1./Engine.physics_ticks_per_second
		for i in range(route.size()*8):
			await physics_frame
			game.stream(car.position)
			var p=car.position
			var distance=INF
			var last=progress
			for j in range(progress,mini(progress+8,route.size())):
				var d=Vector2(p.x-route[j].x,p.z-route[j].z).length()
				if d<distance:
					distance=d
					progress=j
			worst=maxf(distance,worst)
			if progress>=route.size()-4:break
			stuck=stuck+1 if last==progress else 0
			if distance>6 or stuck>2/dt or not game.driving:
				for k in car.get_slide_collision_count():
					var contact=car.get_slide_collision(k)
					var node=contact.get_collider()
					print("CONTACT ",node.get_path()," layer ",node.collision_layer," normal ",contact.get_normal()," at ",contact.get_position()," shape ",contact.get_collider_shape().shape)
				print("BLOCK ",progress," ",p," need ",route[progress]," distance ",distance," wall ",car.is_on_wall()," speed ",game.speed)
				break
			var ahead=route[mini(progress+5,route.size()-1)]-p
			var later=route[mini(progress+15,route.size()-1)]-p
			var turn=wrapf(atan2(-ahead.x,-ahead.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var target=lerpf(14.,5.,smoothstep(.06,.57,bend))
			game.motion(dt,clampf((target-game.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
			if not car.is_on_floor():airborne+=1
			speed=maxf(speed,game.speed)
		print("DRIVE ",progress," / ",route.size()," peak ",speed," air ",airborne," deviation ",worst)
		total+=progress
		if progress<route.size()-4:failed+=1
	print("DISTANCE ",total," failures ",failed)
	quit(1 if failed>0 else 0)
