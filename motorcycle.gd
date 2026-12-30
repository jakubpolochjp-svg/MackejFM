extends Node3D
# Original HTML geometry, meters, front -Z. Handling is game-only tuning.
const META_PATH="res://world/legacy_moto_meta.fm"
var ready_model=false
var fork:Node3D
var front:Node3D
var rear:Node3D
var head_material:StandardMaterial3D
var tail_material:StandardMaterial3D
var front_offset=Vector3(0,.3335,-.7105)
var rear_offset=Vector3(0,.3335,.7105)
var radius=.3335
var wheelbase=1.421
var spin=0.
var shapes:Array[CollisionShape3D]=[]
var beam:SpotLight3D
var rider:MeshInstance3D

func pivot(parent:Node3D,at:Vector3)->Node3D:
	var n=Node3D.new()
	parent.add_child(n)
	n.position=at
	return n

func vec(a:Array)->Vector3:
	return Vector3(a[0],a[1],a[2])

func model_part(assets,parent:Node3D,record:Dictionary)->MeshInstance3D:
	var m=MeshInstance3D.new()
	m.name=record.sourcePart
	m.mesh=assets.mesh(record.id)
	parent.add_child(m)
	if record.sourcePart=="rider":
		var rider_mat=m.mesh.surface_get_material(0).duplicate()
		rider_mat.roughness=.83
		rider_mat.metallic=0.
		m.material_override=rider_mat
		rider=m
		rider.hide()
		return m
	var mat=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	# The shared packer stores source linear colors as sRGB bytes.
	mat.vertex_color_is_srgb=true
	mat.roughness=record.material.roughness
	mat.metallic=record.material.metallic
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	if record.material.emission!=null:
		mat.vertex_color_use_as_albedo=false
		mat.albedo_color=Color("fff4cf") if record.sourcePart=="head" else Color("7a1010")
		mat.emission_enabled=true
		mat.emission=Color(record.material.emission)
		mat.emission_energy_multiplier=record.material.emissionIntensity
		if record.sourcePart=="head":head_material=mat
		else:tail_material=mat
	m.material_override=mat
	return m

func collision(body:CharacterBody3D,geometry:Shape3D,offset:Vector3):
	var c=CollisionShape3D.new()
	c.shape=geometry
	c.disabled=true
	body.add_child(c)
	c.position=offset
	shapes.append(c)

func initialize(assets,body:CharacterBody3D)->bool:
	hide()
	var data=JSON.parse_string(FileAccess.get_file_as_string(META_PATH))
	if not data is Dictionary or data.schema!=1:return false
	for rec in data.parts:
		var file=FileAccess.open("res://world/"+String(rec.id)+".fm",FileAccess.READ)
		if file==null or FileAccess.get_sha256(file.get_path())!=rec.sha256:return false
	front_offset=vec(data.metadata.fwheel)
	rear_offset=vec(data.metadata.rwheel)
	radius=data.metadata.tire
	wheelbase=data.metadata.wb
	fork=pivot(self,vec(data.metadata.fork))
	front=pivot(fork,front_offset-fork.position)
	rear=pivot(self,rear_offset)
	for rec in data.parts:
		var parent:Node3D=self
		match rec.sourcePart:
			"fork","head":parent=fork
			"fwheel":parent=front
			"rwheel":parent=rear
		model_part(assets,parent,rec)
	# Narrow bevelled upper collision envelope, including seated rider's
	# space, and two rounded supports. Visual lean is deliberately separate.
	var upper=ConvexPolygonShape3D.new()
	var hull=PackedVector3Array()
	for ring in [[.40,.19,.55],[.75,.42,1.08],[1.13,.42,.90],[1.57,.29,.43]]:
		for x in [-ring[1],ring[1]]:
			for z in [-ring[2],ring[2]]:hull.append(Vector3(x,ring[0],z))
	upper.points=hull
	collision(body,upper,Vector3.ZERO)
	for offset in [front_offset,rear_offset]:
		var tire=SphereShape3D.new()
		tire.radius=radius
		collision(body,tire,offset)
	beam=SpotLight3D.new()
	fork.add_child(beam)
	beam.position=Vector3(0,.14,-.27)
	beam.rotation_degrees.x=-5.
	beam.spot_angle=28.
	beam.spot_range=36.
	beam.light_color=Color("fff0b0")
	beam.hide()
	ready_model=true
	return true

func set_active(on:bool):
	visible=on
	for c in shapes:c.set_deferred("disabled",not on)
	if not on and beam!=null:beam.hide()
	if rider!=null:rider.hide()

func suspension(game,dt:float,accel:float,distance:float):
	spin=wrapf(spin-distance/radius,-PI,PI)
	front.rotation.x=spin
	rear.rotation.x=spin
	fork.rotation.y=game.steering
	var ahead:Vector3=game.car.to_global(front_offset)
	var behind:Vector3=game.car.to_global(rear_offset)
	var f:float=game.road_height(ahead)-game.car.position.y
	var r:float=game.road_height(behind)-game.car.position.y
	var blend=1.-exp(-dt*11.)
	position.y=lerpf(position.y,(f+r)*.5,blend)
	rotation.x=lerpf(rotation.x,atan2(f-r,wheelbase)+clampf(accel*.0018,-.028,.028),blend)
	# Visual banking, not rigid-body fall simulation.
	var lean=clampf(game.steering*minf(absf(game.speed)*.72,3.8),-.42,.42)
	rotation.z=lerpf(rotation.z,lean,blend)

func lighting(night:float,driving:bool,braking:bool):
	if not ready_model:return
	var lit=night if driving and visible else 0.
	if rider!=null:rider.visible=driving and visible
	beam.visible=lit>.02
	beam.light_energy=lit*18.
	head_material.emission_energy_multiplier=.11+lit*.85
	tail_material.emission_energy_multiplier=1.1 if driving and braking else .30+lit*.45

func drive(game,dt:float,throttle:float,steer:float,brake:bool):
	var v=absf(game.speed)
	var lock_angle=lerpf(.5,.10,smoothstep(2.,21.,v))
	game.steering=move_toward(game.steering,-steer*lock_angle,dt*(2.5 if absf(steer)<.01 else 1.65))
	var forward:Vector3=-game.car.basis.z
	var f:float=game.road_height(game.car.position+forward*wheelbase*.5)
	var r:float=game.road_height(game.car.position-forward*wheelbase*.5)
	var slope=clampf((f-r)/wheelbase,-.32,.32)
	if brake or throttle*game.speed<0.:
		game.speed=move_toward(game.speed,0.,dt*(13.5 if brake else 9.))
	else:
		var accel=throttle*(9.8 if throttle>0. else 2.8)
		if throttle!=0. or v>.05:game.speed+=dt*(accel-9.81*slope)
		game.speed=clampf(move_toward(game.speed,0.,dt*(.65+.011*v*v)),-2.8,27.)
	var yaw=game.speed*tan(game.steering)/wheelbase
	var cap=minf(1.7,7.6/maxf(v,1.))
	game.car.rotation.y+=clampf(yaw,-cap,cap)*dt
	game.road_slip=0.
	game.car.velocity=Vector3.FORWARD.rotated(Vector3.UP,game.car.rotation.y)*game.speed+Vector3.DOWN*2.
	if absf(game.speed)>1.:game.heading=lerp_angle(game.heading,game.car.rotation.y,minf(dt*4.5,1.))
