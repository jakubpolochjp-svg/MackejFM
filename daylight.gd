extends Node3D
# A full day takes 24 real minutes. Limit expensive sky refreshes to 2 Hz.
var hour=15.0
var timer=0.
var night=0.
var lamps=[]
var bulb_material=StandardMaterial3D.new()
var beams=[]
var head
var rear
var env:Environment
var sun:DirectionalLight3D
var water_surfaces=[]
var stone_surfaces=[]
var windows:ShaderMaterial
var blocks:ShaderMaterial
var landmark_windows

func initialize(camera,light,glass,car,body):
	env=camera.environment
	sun=light
	windows=glass
	bulb_material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	head=body.get_surface_override_material(4)
	rear=body.get_surface_override_material(5)
	for material in [head,rear]:material.emission_enabled=true
	head.emission=Color("f7faff")
	rear.emission=Color("ff2110")
	for side in [-1,1]:
		var beam=SpotLight3D.new()
		beam.position=Vector3(.66*side,.66,-2.16)
		beam.rotation_degrees=Vector3(-5,-3*side,0)
		beam.spot_angle=24
		beam.spot_range=36
		beam.spot_attenuation=1.25
		beam.light_specular=.36
		beam.spot_angle_attenuation=1.6
		beam.light_color=Color("e4f0ff")
		car.add_child(beam)
		beams.append(beam)
	set_hour(hour)

func lantern(point):
	var light=OmniLight3D.new()
	light.position=point+Vector3.UP*3.48
	light.light_color=Color("ffca79")
	light.omni_range=10.5
	light.omni_attenuation=1.3
	light.distance_fade_enabled=true
	light.distance_fade_begin=45
	light.distance_fade_length=22
	add_child(light)
	var bulb=MeshInstance3D.new()
	var shape=CylinderMesh.new()
	shape.top_radius=.214
	shape.bottom_radius=.134
	shape.height=.46
	shape.radial_segments=12
	bulb.mesh=shape
	bulb.material_override=bulb_material
	bulb.position.y=.06
	bulb.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	light.add_child(bulb)
	lamps.append(light)

func set_hour(value):
	hour=fposmod(value,24.)
	var elevation=sin((hour-6.)*PI/12.)
	var day=smoothstep(-.19,.24,elevation)
	var gold=1.-smoothstep(.0,.54,abs(elevation))
	night=1.-smoothstep(-.12,.13,elevation)
	var sky=env.sky.sky_material
	var haze=Color("213250").lerp(Color("aec9e1"),day).lerp(Color("fc9966"),gold*.81)
	sky.set_shader_parameter("zenith",Color("061028").lerp(Color("195589"),day))
	sky.set_shader_parameter("horizon",haze)
	sky.set_shader_parameter("ground",Color("111929").lerp(Color("756857"),day))
	sky.set_shader_parameter("daylight",day)
	sky.set_shader_parameter("sunset",gold)
	sky.set_shader_parameter("drift",hour/24.)
	env.fog_light_color=haze
	env.ambient_light_color=Color("819bdd").lerp(Color("c5d6ef"),day)
	env.ambient_light_energy=lerpf(.205,.36,day)
	sun.rotation_degrees=Vector3(-maxf(5,abs(elevation)*47),34-hour*6,0)
	sky.set_shader_parameter("solar",sun.basis.z)
	sun.light_energy=lerpf(.065,.38,day)*(1.-gold*.26)
	sun.light_color=Color("849fec").lerp(Color("ffe1bc"),day).lerp(Color("ff9f56"),gold)
	if landmark_windows:landmark_windows.dusk(night)
	for stone in stone_surfaces:stone.set_shader_parameter("night",night)
	for glass in [windows,blocks]+water_surfaces:
		if glass==null:continue
		glass.set_shader_parameter("night",night)
		glass.set_shader_parameter("evening",1.-smoothstep(-.13,.21,elevation))
		glass.set_shader_parameter("glass_horizon",haze)
		glass.set_shader_parameter("glass_zenith",Color("061028").lerp(Color("195589"),day))
		glass.set_shader_parameter("glass_sun",sun.basis.z)
		glass.set_shader_parameter("glass_sun_color",sun.light_color)
	bulb_material.albedo_color=Color("fff1ba")
	for lamp in lamps:
		lamp.visible=night>.015
		lamp.light_energy=night*5.4

func tick(dt,driving,braking):
	timer+=dt
	if timer>=.5:
		set_hour(hour+timer/60.)
		timer=0.
	var lit=night if driving else 0.
	for beam in beams:
		beam.visible=lit>.02
		beam.light_energy=lit*18.
	head.emission_energy_multiplier=lit*.85
	rear.emission_energy_multiplier=1.1 if braking and driving else lit*.45

func time_text():
	return "%02d:%02d"%[int(hour),int(hour*60.)%60]
