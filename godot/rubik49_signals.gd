extends Node3D
# Reference-based exterior signal models. Two shared cosmetic phases; not an NPC
# traffic-rule controller. No additional colliders are put in driving lanes.
var time=0.
var lens_materials=[]
var phase=-1
func _ready():
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik49_qa.json"))
	var metal=StandardMaterial3D.new();metal.albedo_color=Color("858b8e");metal.metallic=.55;metal.roughness=.65
	var black=StandardMaterial3D.new();black.albedo_color=Color("292b2e");black.roughness=.72
	var mast=CylinderMesh.new();mast.top_radius=.065;mast.bottom_radius=.085;mast.height=3.55;mast.radial_segments=10;mast.material=metal
	var case=BoxMesh.new();case.size=Vector3(.34,.96,.25);case.material=black
	var ring=CylinderMesh.new();ring.top_radius=.12;ring.bottom_radius=.12;ring.height=.09;ring.radial_segments=12;ring.material=black
	var colors=[Color("e32a23"),Color("e3b132"),Color("34c86a")]
	var lens_meshes=[]
	for group in 2:
		var list=[]
		for j in 3:
			var mat=StandardMaterial3D.new();mat.albedo_color=colors[j].darkened(.7);mat.emission_enabled=true;mat.emission=colors[j];mat.emission_energy_multiplier=0.
			lens_materials.append(mat)
			var bulb=CylinderMesh.new();bulb.top_radius=.087;bulb.bottom_radius=.087;bulb.height=.035;bulb.radial_segments=12;bulb.material=mat;list.append(bulb)
		lens_meshes.append(list)
	for s in data.signals:
		# User confirmed neither pedestrian island needs a pole in its middle.
		if s.id in ["westRamp","eastRamp"]:continue
		var stand=Node3D.new();stand.name=s.id;add_child(stand)
		stand.position=Vector3(s.position[0],s.position[1],s.position[2])
		var facing=Vector3(s.facing[0],0.,s.facing[1]);stand.look_at(stand.position+facing,Vector3.UP)
		part(stand,mast,Vector3(0,1.775,0))
		part(stand,case,Vector3(0,3.05,-.10))
		for j in 3:
			var y=3.35-float(j)*.30
			var rim=part(stand,ring,Vector3(0,y,-.245));rim.rotation.x=PI*.5
			var lamp=part(stand,lens_meshes[int(s.group)][j],Vector3(0,y,-.303));lamp.rotation.x=PI*.5
			lamp.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	update_phase(0)
func part(parent:Node3D,mesh:Mesh,offset:Vector3)->MeshInstance3D:
	var m=MeshInstance3D.new();m.mesh=mesh;parent.add_child(m);m.position=offset;return m
func _process(dt):
	time=fmod(time+dt,56.)
	var state=0 if time<24. else 1 if time<27. else 2 if time<28. else 3 if time<52. else 4 if time<55. else 2
	if state!=phase:update_phase(state)
func update_phase(state:int):
	phase=state
	var active=[2,0] if phase==0 else [1,0] if phase==1 else [0,2] if phase==3 else [0,1] if phase==4 else [0,0]
	var colors=[Color("e32a23"),Color("e3b132"),Color("34c86a")]
	for group in 2:
		for j in 3:
			var mat=lens_materials[group*3+j] as StandardMaterial3D
			var on=active[group]==j;mat.albedo_color=colors[j] if on else colors[j].darkened(.75);mat.emission_energy_multiplier=1.65 if on else 0.
