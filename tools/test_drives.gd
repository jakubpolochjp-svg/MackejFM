extends SceneTree
var game
func _init():call_deferred("run")
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):
			var hz=int(arg.get_slice("=",1))
			if hz not in [30,60]:
				push_error("Unsupported diagnostic physics rate")
				quit(2)
				return
			Engine.physics_ticks_per_second=hz
	print("PHYSICS_HZ ",Engine.physics_ticks_per_second)
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	game.busy=true
	var data=FileAccess.open("res://tools/drives.fm",FileAccess.READ)
	var failed=0
	var total=0.
	var section=-1
	var traffic="--live-traffic" in OS.get_cmdline_user_args()
	var live_seen=0
	var live_brakes=0
	var impacts=0
	while data.get_position()<data.get_length():
		var route=data.get_buffer(data.get_32()*12).to_vector3_array()
		section+=1
		if "--approaches" in OS.get_cmdline_user_args():
			if section==2:route=route.slice(550,830)
			elif section==3:route=route.slice(825,1040)
			else:continue
		elif "--traffic-short" in OS.get_cmdline_user_args():
			if section not in [0,1,4]:continue
			route=route.slice(0,250)
			# Routes describe the road centreline, not a directional lane.
			# Put the diagnostic driver on the right, matching traffic.py.
			var directed=PackedVector3Array()
			for i in route.size():
				var v=route[mini(i+2,route.size()-1)]-route[maxi(i-2,0)]
				var side=Vector3(-v.z,0,v.x).normalized()*1.22
				directed.append(route[i]+side)
			route=directed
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
		for i in range(route.size()*(18 if traffic else 8)):
			await physics_frame
			game.stream(car.position)
			if traffic:
				game.train.tick(dt)
				game.local_life(dt)
				live_seen=maxi(live_seen,game.life.vehicles.size())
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
			if distance>6 or stuck>(20. if traffic else 2.)/dt or not game.driving:
				for k in car.get_slide_collision_count():
					var contact=car.get_slide_collision(k)
					var node=contact.get_collider()
					print("CONTACT ",node.get_path()," layer ",node.collision_layer," normal ",contact.get_normal()," at ",contact.get_position()," shape ",contact.get_collider_shape().shape)
				print("BLOCK ",progress," ",p," need ",route[progress]," distance ",distance," wall ",car.is_on_wall()," speed ",game.speed)
				if traffic:
					for a in game.life.vehicles:
						var d=car.to_local(a.root.position)
						if d.length()<25.:
							print("NEAR NPC offset ",d," speed ",a.speed," alignment ",a.forward.dot(-car.basis.z)," route at ",a.at)
							print("NPC DETAIL ",a.order," position ",a.root.position," direction ",a.forward," next positions ",a.sample(a.at+2.)," ",a.sample(a.at+5.)," ",a.sample(a.at+9.))
				break
			var ahead=route[mini(progress+5,route.size()-1)]-p
			var later=route[mini(progress+15,route.size()-1)]-p
			var turn=wrapf(atan2(-ahead.x,-ahead.z)-car.rotation.y,-PI,PI)
			var bend=absf(wrapf(atan2(-later.x,-later.z)-car.rotation.y,-PI,PI))
			var target=lerpf(14.,5.,smoothstep(.06,.57,bend))
			if traffic:
				# Test driver yields to active traffic instead of deliberately
				# ramming a slower vehicle. The player physics is unchanged.
				for a in game.life.vehicles:
					var d=car.to_local(a.root.position)
					var along=-d.z
					if along>0 and along<22. and absf(d.x)<2.1 and absf(d.y)<2.1:
						var safe=maxf(0.,(along-6.5)*.8)
						if safe<target:live_brakes+=1
						target=minf(safe,target)
			game.motion(dt,clampf((target-game.speed)*.8,-1.,1.),clampf(-turn*2.35,-1.,1.),false,false)
			if traffic:
				for k in car.get_slide_collision_count():
					var contact=car.get_slide_collision(k)
					var other=contact.get_collider()
					if other is AnimatableBody3D and other.collision_layer==2:impacts+=1
			if not car.is_on_floor():airborne+=1
			speed=maxf(speed,game.speed)
		print("DRIVE ",progress," / ",route.size()," peak ",speed," air ",airborne," deviation ",worst)
		total+=progress
		if progress<route.size()-4:failed+=1
	print("DISTANCE ",total," failures ",failed)
	if traffic:
		print("TRAFFIC peak agents ",live_seen," yielding decisions ",live_brakes," NPC contacts ",impacts)
		if live_seen==0 or impacts>0:failed+=1
	quit(1 if failed>0 else 0)
