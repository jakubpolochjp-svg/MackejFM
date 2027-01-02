extends RefCounted

const SECOND=Vector3(5,0,16.5)
var parked=StaticBody3D.new()
var parked_shell:MeshInstance3D
var electric=false
var petrol_mesh:Mesh
var olive_mesh:ArrayMesh
var reverse=Node3D.new()
var spare_wheels=[]

func initialize(g):
	petrol_mesh=g.chassis.mesh
	olive_mesh=ArrayMesh.new()
	for i in petrol_mesh.get_surface_count():
		var arrays=petrol_mesh.surface_get_arrays(i)
		if i==1:
			var colors:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
			for j in colors.size():
				var shade=clampf(colors[j].v/.49,.4,1.35)
				colors[j]=Color("818648")*Color(shade,shade,shade)
			arrays[Mesh.ARRAY_COLOR]=colors
		olive_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		olive_mesh.surface_set_material(i,petrol_mesh.surface_get_material(i))
	g.add_child(parked)
	parked.name="SecondCar"
	parked.add_child(g.car_shapes[0].duplicate())
	parked_shell=g.chassis.duplicate()
	parked.add_child(parked_shell)
	for i in [4,5]:
		var mat=g.chassis.get_surface_override_material(i).duplicate()
		mat.emission_enabled=false
		parked_shell.set_surface_override_material(i,mat)
	for wheel in g.wheels:
		var spare=wheel.duplicate()
		parked.add_child(spare)
		spare_wheels.append(spare)
	g.chassis.add_child(reverse)
	reverse.hide()
	var white=StandardMaterial3D.new()
	white.albedo_color=Color("f1f8ff")
	white.emission_enabled=true
	white.emission=white.albedo_color
	white.emission_energy_multiplier=3.
	var lens=BoxMesh.new()
	lens.size=Vector3(.19,.047,.045)
	lens.material=white
	for side in [-1,1]:
		var light=MeshInstance3D.new()
		light.mesh=lens
		light.position=Vector3(.55*side,.49,2.38)
		light.rotation.y=.17*side
		reverse.add_child(light)
	var glow=OmniLight3D.new()
	glow.position=Vector3(0,.64,2.78)
	glow.omni_range=3.5
	glow.light_color=Color("e4edff")
	glow.light_energy=1.1
	reverse.add_child(glow)

func paint(g):
	g.chassis.mesh=olive_mesh if electric else petrol_mesh
	parked_shell.mesh=petrol_mesh if electric else olive_mesh
	var blue=Color(.023,.137,.2).linear_to_srgb()
	var olive=Color("818648")
	car_far.material_override.set_shader_parameter("paint",olive if electric else blue)
	spare_far.material_override.set_shader_parameter("paint",blue if electric else olive)

func reset(g):
	electric=false
	paint(g)
	parked.position=g.on_floor(SECOND)-Vector3.UP*.096
	parked.rotation.y=1.57
	parked_shell.transform=Transform3D.IDENTITY
	for i in 4:
		spare_wheels[i].position.y=.317
		spare_wheels[i].rotation=Vector3.ZERO
	reverse.hide()

func nearer(g):
	return g.player.position.distance_squared_to(parked.position)<g.player.position.distance_squared_to(g.car.position)

func enter_nearest(g):
	if not nearer(g) or g.drift.active:return
	if g.player.position.distance_to(parked.position)>4.4:return
	if g.moto_active:g.set_motorcycle(false)
	var old=g.car.transform
	g.car.transform=parked.transform
	parked.transform=old
	parked_shell.transform=g.chassis.transform
	for i in 4:spare_wheels[i].transform=g.wheels[i].transform
	electric=not electric
	paint(g)
	g.speed=0.
	g.steering=0.
	g.road_slip=0.
	g.car.velocity=Vector3.ZERO
	g.suspension(1.,0.,0.)
	g.city_sound.reset_motion()
	g.trail.clear()

# One draw including wheels beyond 46 metres. Godot selects the whole
# close assembly together, with hysteresis shared by all five children.
var car_far:MeshInstance3D
var spare_far:MeshInstance3D
func add_far(body:Node3D,shell:MeshInstance3D,wheels:Array,model:Mesh)->MeshInstance3D:
	var far=MeshInstance3D.new()
	far.name="DistantEstate"
	far.mesh=model
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://traffic.gdshader")
	far.material_override=mat
	far.visibility_range_begin=46.
	far.visibility_range_begin_margin=5.
	body.add_child(far)
	for part in [shell]+wheels:
		part.visibility_parent=part.get_path_to(far)
	return far

func connect_lods(g):
	# The drift display has already cloned its own independent wheels.
	var model=g.life.fleet[g.life.TYPES.find("octestate")][0]
	car_far=add_far(g.car,g.chassis,g.wheels,model)
	spare_far=add_far(parked,parked_shell,spare_wheels,model)
	paint(g)
