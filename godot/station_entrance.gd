extends Node3D
# Same local frame and soffit elevation as the station in build_landmarks107.
const LEFT=Vector3(477.6,-30.78,853.5)
const RIGHT=Vector3(468.4,-30.78,839.4)
var clock=ShaderMaterial.new()
var tubes=StandardMaterial3D.new()
var display:Label3D
var previous_minute=-1
var next_refresh=0.

func bar(batch,center,size):
	var box=BoxMesh.new()
	box.size=size
	batch.append_from(box,0,Transform3D(Basis.IDENTITY,center))

func finish(batch,material):
	var node=MeshInstance3D.new()
	batch.set_material(material)
	node.mesh=batch.commit()
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end=95
	add_child(node)

func _ready():
	var along=(RIGHT-LEFT).normalized()
	transform=Transform3D(Basis(along,Vector3.UP,along.cross(Vector3.UP)),LEFT)
	var structure=SurfaceTool.new()
	var lights=SurfaceTool.new()
	structure.begin(Mesh.PRIMITIVE_TRIANGLES)
	lights.begin(Mesh.PRIMITIVE_TRIANGLES)
	var length=LEFT.distance_to(RIGHT)
	for x in [.4,2.7,6.5,10.3,14.1,16.3]:
		bar(structure,Vector3(x,4.49,1.81),Vector3(.13,.16,3.8))
	for z in [.53,3.62]:
		bar(structure,Vector3(length*.5,4.48,z),Vector3(length+.29,.16,.12))
	for x in [1.55,4.6,8.4,12.2,15.2]:
		bar(structure,Vector3(x,4.48,1.82),Vector3(1.7,.16,.28))
		bar(lights,Vector3(x,4.38,1.82),Vector3(1.58,.06,.19))
	for x in [3.41,5.79,12.2]:
		bar(structure,Vector3(x,4.06,3.34),Vector3(.06,.89,.06))
	bar(structure,Vector3(4.6,3.44,3.34),Vector3(3.43,.93,.16))
	var metal=StandardMaterial3D.new()
	metal.albedo_color=Color("113039")
	metal.metallic=.55
	metal.roughness=.38
	finish(structure,metal)
	tubes.albedo_color=Color("fcf6dc")
	tubes.emission_enabled=true
	tubes.emission=Color("ffe2ac")
	finish(lights,tubes)
	var dial=MeshInstance3D.new()
	var face=QuadMesh.new()
	face.size=Vector2(1.12,1.12)
	dial.mesh=face
	clock.shader=preload("res://station_clock.gdshader")
	dial.material_override=clock
	dial.position=Vector3(12.2,3.48,3.4)
	dial.visibility_range_end=62
	dial.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dial)
	display=Label3D.new()
	display.position=Vector3(4.6,3.44,3.44)
	display.font_size=42
	display.pixel_size=.0057
	display.outline_size=0
	display.modulate=Color("ffd271")
	display.visibility_range_end=43
	display.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(display)

func service_text(service):
	if service.dwell>0. and service.destination==1:
		return "DOBRÁ\nOdjezd za %d s"%ceili(service.dwell)
	if service.dwell>0.:return "DOBRÁ\nSouprava v Dobré"
	if service.destination==0:return "Z DOBRÉ\nVlak přijíždí" if absf(service.distance-service.stations[0])<250. else "Z DOBRÉ\nNa cestě"
	return "DOBRÁ\nVlak odjel"

func refresh(service,cycle,point,dt):
	next_refresh-=dt
	if next_refresh>0.:return
	next_refresh=.2
	if point.distance_squared_to(position)>115.*115.:return
	var minute=floori(cycle.hour*60.)
	if previous_minute!=minute:
		previous_minute=minute
		clock.set_shader_parameter("hour",minute/60.)
		clock.set_shader_parameter("night",cycle.night)
		tubes.emission_energy_multiplier=cycle.night*2.
	var message=service_text(service)
	if display.text!=message:display.text=message
