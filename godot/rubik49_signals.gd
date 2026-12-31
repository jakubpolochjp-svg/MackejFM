extends Node3D
# Reference-based exterior signal models, driven by conservative game approach phases.
# Current real-world adaptive program is not reproduced; two checked mast colliders outside routes.
var lens_materials=[]
var ped_lens_materials=[]
var pedestrian_audio_positions=PackedVector3Array()
var phase=-1
var approach=-1
func _ready():
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik49_qa.json"))
	var anchors={}
	if FileAccess.file_exists("res://tools/rubik57_signal_anchors.json"):
		var plan=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik57_signal_anchors.json"))
		for a in plan.anchors:anchors[a.id]=a.position
	# Existing photo-referenced masts: preserve X/Z and ground to the actual
	# supported floor. CAD alternatives with route conflicts are not installed.
	if FileAccess.file_exists("res://tools/rubik77_mast_anchors.json"):
		var floor_plan=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik77_mast_anchors.json"))
		for a in floor_plan.anchors:anchors[a.id]=a.position
	var metal=StandardMaterial3D.new();metal.albedo_color=Color("858b8e");metal.metallic=.55;metal.roughness=.65
	var black=StandardMaterial3D.new();black.albedo_color=Color("292b2e");black.roughness=.72
	var mast=CylinderMesh.new();mast.top_radius=.065;mast.bottom_radius=.085;mast.height=3.55;mast.radial_segments=10;mast.material=metal
	var case=BoxMesh.new();case.size=Vector3(.34,.96,.25);case.material=black
	var ring=CylinderMesh.new();ring.top_radius=.12;ring.bottom_radius=.12;ring.height=.09;ring.radial_segments=12;ring.material=black
	var colors=[Color("e32a23"),Color("e3b132"),Color("34c86a")]
	var lens_meshes=[]
	for group in 4:
		var list=[]
		for j in 3:
			var mat=StandardMaterial3D.new();mat.albedo_color=colors[j].darkened(.7);mat.emission_enabled=true;mat.emission=colors[j];mat.emission_energy_multiplier=0.
			lens_materials.append(mat)
			var bulb=CylinderMesh.new();bulb.top_radius=.087;bulb.bottom_radius=.087;bulb.height=.035;bulb.radial_segments=12;bulb.material=mat;list.append(bulb)
		lens_meshes.append(list)
	for c in [Color("e32a23"),Color("34c86a")]:
		var mat=StandardMaterial3D.new();mat.albedo_color=c.darkened(.75);mat.emission_enabled=true;mat.emission=c;mat.emission_energy_multiplier=0.
		ped_lens_materials.append(mat)
	for s in data.signals:
		# User confirmed neither pedestrian island needs a pole in its middle.
		if s.id in ["westRamp","eastRamp"]:continue
		var stand=Node3D.new();stand.name=s.id;add_child(stand)
		var pos=anchors.get(s.id,s.position)
		stand.position=Vector3(pos[0],pos[1],pos[2])
		# Two relocated CAD-supported masts and four grounded existing masts.
		# No new pole in the refuge center or vehicle lane.
		if anchors.has(s.id):
			var body=StaticBody3D.new();body.name="RubikMast_"+String(s.id);body.collision_layer=1;body.collision_mask=0;stand.add_child(body)
			var solid=CollisionShape3D.new();var cylinder=CylinderShape3D.new();cylinder.radius=.085;cylinder.height=3.55;solid.shape=cylinder;solid.position.y=1.775;body.add_child(solid)
		var facing=Vector3(s.facing[0],0.,s.facing[1]);stand.look_at(stand.position+facing,Vector3.UP)
		part(stand,mast,Vector3(0,1.775,0))
		part(stand,case,Vector3(0,3.05,-.10))
		for j in 3:
			var y=3.35-float(j)*.30
			var rim=part(stand,ring,Vector3(0,y,-.245));rim.rotation.x=PI*.5
			var group=0 if String(s.id).begins_with("north") else 1 if String(s.id).begins_with("south") else 2 if String(s.id).begins_with("west") else 3
			var lamp=part(stand,lens_meshes[group][j],Vector3(0,y,-.303));lamp.rotation.x=PI*.5
			lamp.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# C401.02 shows pedestrian heads PB1 and PA1 at the two
		# checked design mast anchors. Use the existing mast only.
		if s.id=="southOpp":pedestrian_head(stand,metal,black,Vector3(541.95,stand.position.y,309.79))
		if s.id=="eastUpperRamp":pedestrian_head(stand,metal,black,Vector3(541.45,stand.position.y,272.6))
	set_game_state(0,0)
func part(parent:Node3D,mesh:Mesh,offset:Vector3)->MeshInstance3D:
	var m=MeshInstance3D.new();m.mesh=mesh;parent.add_child(m);m.position=offset;return m
func ped_segment(parent:Node3D,a:Vector2,b:Vector2,material:Material):
	var mesh=BoxMesh.new();mesh.size=Vector3(.028,a.distance_to(b),.016);mesh.material=material
	var m=part(parent,mesh,Vector3((a.x+b.x)*.5,(a.y+b.y)*.5,-.116))
	m.rotation.z=atan2(-(b-a).x,(b-a).y);m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func pedestrian_head(stand:Node3D,metal:Material,black:Material,toward:Vector3):
	var pivot=Node3D.new();pivot.name="PesSignal";stand.add_child(pivot)
	pivot.position=Vector3(0,2.38,0)
	pivot.look_at(Vector3(toward.x,pivot.global_position.y,toward.z),Vector3.UP)
	pedestrian_audio_positions.append(pivot.global_position)
	var case=BoxMesh.new();case.size=Vector3(.27,.57,.17);case.material=black
	part(pivot,case,Vector3(0,0,-.045))
	for j in 2:
		var frame=CylinderMesh.new();frame.top_radius=.112;frame.bottom_radius=.112;frame.height=.023;frame.radial_segments=12;frame.material=metal
		var rim=part(pivot,frame,Vector3(0,.134-j*.268,-.135));rim.rotation.x=PI*.5
		var lens=CylinderMesh.new();lens.top_radius=.097;lens.bottom_radius=.097;lens.height=.032;lens.radial_segments=12;lens.material=black
		var disk=part(pivot,lens,Vector3(0,.134-j*.268,-.149));disk.rotation.x=PI*.5
		var icon=Node3D.new();pivot.add_child(icon);icon.position=Vector3(0,.134-j*.268,-.054)
		var material=ped_lens_materials[j]
		var head=SphereMesh.new();head.radius=.026;head.height=.052;head.radial_segments=8;head.rings=4;head.material=material
		var cap=part(icon,head,Vector3(0,.056,-.116));cap.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ped_segment(icon,Vector2(0,.025),Vector2(0,-.029),material)
		if j==0:
			ped_segment(icon,Vector2(-.035,.007),Vector2(.035,.007),material)
			ped_segment(icon,Vector2(-.012,-.025),Vector2(-.018,-.073),material)
			ped_segment(icon,Vector2(.012,-.025),Vector2(.018,-.073),material)
		else:
			ped_segment(icon,Vector2(-.038,-.012),Vector2(.038,.018),material)
			ped_segment(icon,Vector2(0,-.025),Vector2(-.04,-.071),material)
			ped_segment(icon,Vector2(0,-.025),Vector2(.042,-.067),material)

func set_game_state(group:int,state:int):
	if approach==group and phase==state:return
	approach=group;phase=state
	var colors=[Color("e32a23"),Color("e3b132"),Color("34c86a")]
	for i in 4:
		var active=2 if approach==i and phase==0 else 1 if approach==i and phase==1 else 0
		for j in 3:
			var mat=lens_materials[i*3+j] as StandardMaterial3D
			var on=active==j;mat.albedo_color=colors[j] if on else colors[j].darkened(.75);mat.emission_energy_multiplier=1.65 if on else 0.

	var pedestrian_green=approach==4 and phase==0
	for j in ped_lens_materials.size():
		var on=(j==1)==pedestrian_green
		var mat=ped_lens_materials[j] as StandardMaterial3D
		var c=colors[0] if j==0 else colors[2]
		mat.albedo_color=c if on else c.darkened(.75);mat.emission_energy_multiplier=1.65 if on else 0.
