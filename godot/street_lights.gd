extends Node3D
const GRID=112.
var units=[]
var cells={}
var lamp=StandardMaterial3D.new()
var pole=StandardMaterial3D.new()
var last=Vector3.INF
var previous=-1.
var low=false
var selected=[]
var count=0

func fixture():
	var mesh=ArrayMesh.new()
	pole.albedo_color=Color("4a535b")
	pole.metallic=.55
	pole.roughness=.45
	lamp.albedo_color=Color("eae2ca")
	lamp.emission_enabled=true
	lamp.emission=Color("ffdb9a")
	for part in 2:
		var s=SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		if part==0:
			var mast=CylinderMesh.new()
			mast.height=6.9
			mast.top_radius=.046
			mast.bottom_radius=.104
			mast.radial_segments=7
			s.append_from(mast,0,Transform3D(Basis.IDENTITY,Vector3(0,3.32,0)))
			var arm=BoxMesh.new()
			arm.size=Vector3(1.95,.104,.11)
			s.append_from(arm,0,Transform3D(Basis(Vector3.BACK,.145),Vector3(.92,6.83,0)))
			var lid=BoxMesh.new()
			lid.size=Vector3(1.03,.16,.41)
			s.append_from(lid,0,Transform3D(Basis.IDENTITY,Vector3(1.93,6.99,0)))
		else:
			var panel=BoxMesh.new()
			panel.size=Vector3(.94,.08,.36)
			s.append_from(panel,0,Transform3D(Basis.IDENTITY,Vector3(1.93,6.88,0)))
		s.set_material(lamp if part else pole)
		s.commit(mesh)
	return mesh

func cell(p):
	return Vector2i(floori(p.x/GRID),floori(p.z/GRID))

func initialize(city):
	var placements=FileAccess.get_file_as_bytes("res://world/rubik50_lights.fm").to_float32_array()
	var clusters={}
	for i in range(0,placements.size(),4):
		var p=Vector3(placements[i],0,placements[i+1])
		p.y=city.ground(p.x,p.z)
		var heading=Vector3(placements[i+2],0,placements[i+3])
		var key=cell(p)
		if not cells.has(key):
			cells[key]=[]
			clusters[key]=[]
		cells[key].append(p+heading*1.93+Vector3.UP*6.71)
		clusters[key].append(Transform3D(Basis(heading,Vector3.UP,heading.cross(Vector3.UP)),p))
		count+=1
	var mesh=fixture()
	for transforms in clusters.values():
		var node=MultiMeshInstance3D.new()
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=mesh
		mm.instance_count=transforms.size()
		for i in transforms.size():mm.set_instance_transform(i,transforms[i])
		node.multimesh=mm
		node.visibility_range_end=272
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)
	for i in 6:
		var light=SpotLight3D.new()
		light.rotation.x=-PI/2
		light.light_color=Color("ffd19a")
		light.spot_angle=65
		light.spot_angle_attenuation=1.1
		light.spot_range=16.
		light.spot_attenuation=1.25
		light.light_specular=.48
		light.visible=false
		add_child(light)
		units.append(light)

func update_lights(point,night,economy):
	if absf(previous-night)<.001 and low==economy and (night<.01 or last.distance_squared_to(point)<4.):return
	previous=night
	last=point
	low=economy
	lamp.emission_energy_multiplier=night*2.7
	selected.clear()
	if night>.01:
		var c=cell(point)
		for x in range(c.x-1,c.x+2):
			for y in range(c.y-1,c.y+2):
				for p in cells.get(Vector2i(x,y),[]):
					if p.distance_squared_to(point)<69*69:selected.append(p)
		selected.sort_custom(func(a,b):return a.distance_squared_to(point)<b.distance_squared_to(point))
		selected.resize(mini(3 if low else 6,selected.size()))
	for i in units.size():
		var light=units[i]
		light.visible=i<selected.size()
		if light.visible:
			light.position=selected[i]
			light.light_energy=night*8.6*(1.-smoothstep(36,69,point.distance_to(light.position)))


# Reuse the same bounded night-light pool for the four historical plaza lamps.
func register_heritage(point:Vector3):
	var key=cell(point)
	if not cells.has(key):cells[key]=[]
	cells[key].append(point)
