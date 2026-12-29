extends Node3D
const ORIGIN = Vector3(1110,41,1070)
const START = Vector3(2,0,9)
const PARK = Vector3(5,0,8)
var assets = preload("res://assets.gd").new()
var heights: PackedFloat32Array
var player := CharacterBody3D.new()
var car := CharacterBody3D.new()
var avatar := MeshInstance3D.new()
var camera := Camera3D.new()
var sun := DirectionalLight3D.new()
var frames: Array = []
var driving = false
var speed = 0.0
var heading = 0.0
var pitch = 0.15
var stride = 0.0
var hud := Label.new()
var hint := Label.new()
var test = "--check" in OS.get_cmdline_user_args()
var shots = "--shots" in OS.get_cmdline_user_args()
var busy = true

func ground(x,z):
	var u = clampi(roundi(x)+174,0,384)
	var v = clampi(roundi(z)+176,0,306)
	return heights[v*385+u]

func on_floor(p):
	return Vector3(p.x,ground(p.x,p.z)+0.12,p.z)

func display_mesh(id,parent,position3,walls=null):
	var m=MeshInstance3D.new()
	parent.add_child(m)
	m.mesh=assets.mesh(id,walls)
	m.position=position3
	m.name=id
	return m

func shape(body,geom,offset):
	var collision=CollisionShape3D.new()
	collision.shape=geom
	body.add_child(collision)
	collision.position=offset

func obstacle(spot,r):
	var body=StaticBody3D.new()
	add_child(body)
	var cyl=CylinderShape3D.new()
	cyl.radius=r
	cyl.height=2.0
	shape(body,cyl,on_floor(spot)+Vector3.UP*0.8)

func lighting():
	var env=Environment.new()
	var sky=Sky.new()
	var sky_mat=ProceduralSkyMaterial.new()
	sky_mat.sky_top_color=Color("3975ad")
	sky_mat.sky_horizon_color=Color("d9e3eb")
	sky.sky_material=sky_mat
	env.sky=sky
	env.background_mode=Environment.BG_SKY
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("c5d6ef")
	env.ambient_light_energy=0.36
	env.fog_enabled=true
	env.fog_density=0.0026
	env.fog_light_color=Color("c3d6e5")
	env.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	camera.environment=env
	sun.rotation_degrees=Vector3(-39,-38,0)
	sun.light_energy=0.395
	sun.light_color=Color("ffedce")
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=96
	add_child(sun)

func nature():
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/nature.fm"))
	for lamp in data[1]:
		obstacle(Vector3(lamp[0],0,lamp[1])-ORIGIN,0.15)
	obstacle(Vector3(data[0][0],0,data[0][1])-ORIGIN,3.15)
	# Share the silhouette across the map and cull the leaf clusters by block.
	var blocks={}
	var canopy=[]
	for t in data[2]:
		var p=Vector3(t[0],0,t[1])-ORIGIN
		p.y=ground(p.x,p.z)
		var h=clampf(t[2],3,16)
		var id=canopy.size()
		var basis=Basis(Vector3.UP,id*2.4).scaled(Vector3(.83+.05*(id%5),1,.91)*h)
		var instance=Transform3D(basis,p)
		var cell=Vector2i(floori(p.x/32),floori(p.z/32))
		if not blocks.has(cell):blocks[cell]=[]
		blocks[cell].append(instance)
		canopy.append(instance)
		obstacle(p,h*.021)
	tree_batch(assets.mesh("tree"),canopy,false)
	var leaves=assets.mesh("leaves")
	for batch in blocks.values():tree_batch(leaves,batch,true)

func tree_batch(mesh,transforms,detail):
	var inst=MultiMeshInstance3D.new()
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.mesh=mesh
	mm.instance_count=transforms.size()
	for i in transforms.size():mm.set_instance_transform(i,transforms[i])
	inst.multimesh=mm
	if detail:
		inst.visibility_range_end=66
		inst.visibility_range_end_margin=7
		inst.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(inst)

func _ready():
	var start=Time.get_ticks_msec()
	add_child(camera)
	camera.fov=65
	camera.far=420
	lighting()
	heights=FileAccess.get_file_as_bytes("res://world/height.fm").to_float32_array()
	var land=StaticBody3D.new()
	add_child(land)
	var terrain=display_mesh("land",land,Vector3.ZERO)
	var paving=ShaderMaterial.new()
	paving.shader=preload("res://paving.gdshader")
	paving.set_shader_parameter("atlas",terrain.mesh.surface_get_material(0).albedo_texture)
	terrain.material_override=paving
	var map=HeightMapShape3D.new()
	map.map_width=385
	map.map_depth=307
	map.map_data=heights
	shape(land,map,Vector3(18,0,-23))
	var houses=JSON.parse_string(FileAccess.get_file_as_string("res://world/houses.fm"))
	for row in houses:
		var b=StaticBody3D.new()
		add_child(b)
		b.position=Vector3(row[2],row[3],row[4])
		var faces=PackedVector3Array()
		var facade=display_mesh(row[0],b,Vector3.ZERO,faces)
		facade.visibility_range_end=245
		facade.visibility_range_end_margin=12
		if not faces.is_empty():
			var hull=ConcavePolygonShape3D.new()
			hull.backface_collision=true
			hull.set_faces(faces)
			shape(b,hull,Vector3.ZERO)
	display_mesh("props",self,Vector3.ZERO)
	nature()
	add_child(car)
	add_child(player)
	var box=BoxShape3D.new()
	box.size=Vector3(1.82,1.38,4.52)
	shape(car,box,Vector3.UP*.71)
	display_mesh("car",car,Vector3.ZERO)
	var capsule=CapsuleShape3D.new()
	capsule.height=1.78
	capsule.radius=.32
	shape(player,capsule,Vector3.UP*.89)
	player.add_child(avatar)
	for i in 14:frames.append(assets.mesh("walk"+str(i)))
	avatar.mesh=frames[0]
	for body in [car,player]:
		body.floor_snap_length=.45
		body.floor_constant_speed=true
	reset()
	interface()
	if not test and not shots: Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	print("CITY READY ",houses.size()," houses in ",Time.get_ticks_msec()-start," ms")
	busy=false
	if test or shots: verify()

func interface():
	var layer=CanvasLayer.new()
	add_child(layer)
	for label in [hud,hint]:
		layer.add_child(label)
		var panel=StyleBoxFlat.new()
		panel.bg_color=Color("0c1a21dd")
		panel.set_corner_radius_all(10)
		panel.content_margin_left=18
		panel.content_margin_right=18
		panel.content_margin_top=10
		panel.content_margin_bottom=10
		panel.border_color=Color("9fb991")
		panel.border_width_left=3
		label.add_theme_stylebox_override("normal",panel)
		label.add_theme_font_size_override("font_size",16)
		label.add_theme_color_override("font_color",Color("effad3"))
	hud.position=Vector2(22,20)
	hint.position=Vector2(22,650)

func reset():
	driving=false
	player.visible=true
	player.collision_layer=1
	player.collision_mask=1
	player.position=on_floor(START)
	player.velocity=Vector3.ZERO
	car.position=on_floor(PARK)-Vector3.UP*.096
	car.rotation.y=1.57
	car.velocity=Vector3.ZERO
	speed=0
	heading=-.72
	pitch=.16

func interact():
	if not driving:
		if player.position.distance_to(car.position)>4.4:return
		driving=true
		player.visible=false
		player.collision_layer=0
		player.collision_mask=0
		heading=car.rotation.y
		pitch=.22
	elif abs(speed)<.7:
		for side in [-1,1]:
			var exit_point=on_floor(car.position+car.basis.x*2*side)
			var query=PhysicsShapeQueryParameters3D.new()
			query.shape=player.get_child(0).shape
			query.transform=Transform3D(Basis.IDENTITY,exit_point+Vector3.UP*.89)
			if not get_world_3d().direct_space_state.intersect_shape(query).is_empty():continue
			player.position=exit_point
			player.velocity=Vector3.ZERO
			player.collision_layer=1
			player.collision_mask=1
			player.visible=true
			driving=false
			speed=0
			break

func _unhandled_input(e):
	if busy or test or shots:return
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_ESCAPE: Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
			KEY_R: reset()
			KEY_E: interact()
			KEY_F11: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
			KEY_F2: sun.shadow_enabled=not sun.shadow_enabled
	if e is InputEventMouseButton and e.pressed:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	if e is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		heading-=e.relative.x*.003
		pitch=clamp(pitch+e.relative.y*.003,-.15,.85)

func axis(a,b):
	return float(Input.is_physical_key_pressed(a))-float(Input.is_physical_key_pressed(b))

func motion(dt,throttle,steer,brake,run):
	var body=car if driving else player
	if driving:
		var goal=throttle*(17.0 if throttle>=0 else 6.0)
		speed=move_toward(speed,0 if brake else goal,dt*(16 if brake or speed*throttle<0 else (6 if throttle else 3)))
		car.rotation.y-=steer*clampf(speed*.16,-1.62,1.62)*dt
		heading=lerp_angle(heading,car.rotation.y,minf(dt*4,1)) if abs(speed)>1 else heading
		car.velocity=-car.basis.z*speed+Vector3.DOWN*2
	else:
		var dir=Vector3(steer,0,-throttle).normalized().rotated(Vector3.UP,heading)
		player.velocity=dir*(5.6 if run else 2.45)+Vector3.DOWN*2
		if dir.length_squared()>.1:
			avatar.rotation.y=lerp_angle(avatar.rotation.y,atan2(-dir.x,-dir.z),minf(dt*13,1))
			stride+=dt*(18 if run else 11)
			avatar.mesh=frames[1+int(stride)%13]
		else:avatar.mesh=frames[0]
	body.move_and_slide()
	if driving and body.is_on_wall():speed*=.4
	if body.position.x < -169 or body.position.x >205 or body.position.z < -171 or body.position.z>125 or body.position.y < -35:
		reset()
		return
	var target=body.position+Vector3.UP*(1.55 if driving else 1.48)
	var offset=Vector3(0,sin(pitch),cos(pitch)).rotated(Vector3.UP,heading)*(7.3 if driving else 4.1)
	var ray=PhysicsRayQueryParameters3D.create(target,target+offset,1,[body.get_rid()])
	var hit=get_world_3d().direct_space_state.intersect_ray(ray)
	camera.position=target+offset if hit.is_empty() else hit.position+hit.normal*.15
	if camera.position.distance_to(target)>.05:camera.look_at(target)
	hud.text="MAČKEJ  F-M    /    2.0     •     FRÝDEK     /     PROTOTYP  02"
	if driving:
		hint.text="%d km/h     W S  plyn a brzda     A D  řízení     Mezerník  brzda     E  vystoupit po zastavení"%int(abs(speed)*3.6)
	else:
		var dist=player.position.distance_to(car.position)
		hint.text="W A S D  pohyb     Shift  běh     %s     R  návrat     F2  stíny"%("E  nastoupit" if dist<4.4 else "Auto  %d m"%int(dist))

func _physics_process(dt):
	if busy or test or shots:return
	var active=Input.mouse_mode==Input.MOUSE_MODE_CAPTURED
	motion(dt,axis(KEY_W,KEY_S) if active else 0,axis(KEY_D,KEY_A) if active else 0,not active or Input.is_key_pressed(KEY_SPACE),Input.is_key_pressed(KEY_SHIFT))

func verify():
	await get_tree().physics_frame
	for i in 12:
		motion(1./60,0,0,false,false)
		await get_tree().physics_frame
	print("START ",player.position," ",car.position," ",player.is_on_floor())
	if shots:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot0.jpg",.94)
		for pose in [[7,13,16,-4],[14,6,22,-4],[52,37,48,54],[18,-6,9,-26]]:
			camera.position=on_floor(Vector3(pose[0],0,pose[1]))+Vector3.UP*2.15
			camera.look_at(on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*3.1)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot"+str(pose[0])+".jpg",.94)
		get_tree().quit()
		return
	interact()
	var origin=car.position
	for i in 170:
		motion(1./60,1,.12,false,false)
		await get_tree().physics_frame
	var travel=origin.distance_to(car.position)
	print("DRIVE ",driving," ",travel," ",car.position)
	var ok=driving and travel>10 and car.is_on_floor()
	for i in 75:
		motion(1./60,0,0,true,false)
		await get_tree().physics_frame
	interact()
	ok=ok and not driving and player.visible
	print("CHECK ",ok)
	get_tree().quit(0 if ok else 1)
