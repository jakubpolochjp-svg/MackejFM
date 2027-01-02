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
var high_heads={}
var high_lamp=StandardMaterial3D.new()
var rubik_design_count=0
var rubik_design_placements=[]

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

# SO401 exterior design: galvanized tapered tube, symmetrical V arms,
# 12m head height and 2.5m projection. No electrical/internal detail.
func rubik_fixture():
	var mesh=ArrayMesh.new()
	var zinc=StandardMaterial3D.new()
	zinc.albedo_color=Color("858b8e")
	zinc.roughness=.56
	zinc.metallic=.55
	high_lamp.albedo_color=Color("eaece6")
	high_lamp.emission_enabled=true
	high_lamp.emission=Color("edf1e8")
	for part in 2:
		var s=SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		if part==0:
			var mast=CylinderMesh.new()
			mast.height=11.58
			mast.top_radius=.042
			mast.bottom_radius=.119
			mast.radial_segments=12
			s.append_from(mast,0,Transform3D(Basis.IDENTITY,Vector3(0,5.79,0)))
			var flange=CylinderMesh.new()
			flange.height=.065
			flange.top_radius=.14
			flange.bottom_radius=.14
			flange.radial_segments=12
			s.append_from(flange,0,Transform3D(Basis.IDENTITY,Vector3(0,.0325,0)))
			for side in [-1,1]:
				var arm=CylinderMesh.new()
				var delta=Vector3(side*2.15,.42,0)
				arm.height=delta.length()
				arm.top_radius=.032
				arm.bottom_radius=.047
				arm.radial_segments=8
				var basis=Basis(Quaternion(Vector3.UP,delta.normalized()))
				s.append_from(arm,0,Transform3D(basis,Vector3(side*1.075,11.79,0)))
				var lid=BoxMesh.new()
				lid.size=Vector3(.74,.12,.30)
				s.append_from(lid,0,Transform3D(Basis.IDENTITY,Vector3(side*2.5,12.05,0)))
		else:
			for side in [-1,1]:
				var panel=BoxMesh.new()
				panel.size=Vector3(.66,.035,.25)
				s.append_from(panel,0,Transform3D(Basis.IDENTITY,Vector3(side*2.5,11.98,0)))
		s.set_material(high_lamp if part else zinc)
		s.commit(mesh)
	return mesh

# Attach only to exact visible coping already represented by source triangles.
# The additional small collision patches are identical to the existing rendered
# surface and only under the supported mast feet. No reset of road collision.
func install_rubik_design(data):
	var support=FileAccess.get_file_as_bytes("res://world/rubik60_lamp_support.fm")
	assert(FileAccess.get_sha256("res://world/rubik60_lamp_support.fm")==data.supportSHA256)
	var body=StaticBody3D.new()
	body.name="RubikSO401SupportedMasts"
	body.collision_layer=5
	add_child(body)
	var concave=ConcavePolygonShape3D.new();concave.set_faces(support.to_vector3_array());concave.backface_collision=true
	var patch=CollisionShape3D.new();patch.shape=concave;body.add_child(patch)
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.mesh=rubik_fixture()
	mm.instance_count=data.records.size()
	for i in data.records.size():
		var r=data.records[i]
		var p=Vector3(r.position[0],r.position[1],r.position[2])
		var heading=Vector3(r.heading[0],0,r.heading[1]).normalized()
		mm.set_instance_transform(i,Transform3D(Basis(heading,Vector3.UP,heading.cross(Vector3.UP)),p))
		rubik_design_placements.append({"id":int(r.id),"position":p,"heading":heading})
		# The exact tapered shaft from the visible fixture, not a wider
		# invisible cylinder. Arm/head geometry is outside accessible height.
		var shaft_mesh=CylinderMesh.new()
		shaft_mesh.height=11.58;shaft_mesh.top_radius=.042;shaft_mesh.bottom_radius=.119;shaft_mesh.radial_segments=12
		var col=CollisionShape3D.new();col.shape=shaft_mesh.create_convex_shape();body.add_child(col);col.position=p+Vector3.UP*5.79
		for side in [-1,1]:
			var head=p+heading*side*2.5+Vector3.UP*11.96
			var key=cell(head)
			if not cells.has(key):cells[key]=[]
			cells[key].append(head)
			high_heads[head]=true
		rubik_design_count+=1
	var node=MultiMeshInstance3D.new()
	node.name="RubikSO401VisibleMasts"
	node.multimesh=mm
	node.visibility_range_end=420.
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)

func cell(p):
	return Vector2i(floori(p.x/GRID),floori(p.z/GRID))

func initialize(city):
	var placements=FileAccess.get_file_as_bytes("res://world/rubik50_lights.fm").to_float32_array()
	var clusters={}
	var renew={}
	var design=null
	if FileAccess.file_exists("res://tools/rubik60_lighting_support.json"):
		design=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik60_lighting_support.json"))
		if FileAccess.file_exists("res://tools/rubik63_lighting_end_extensions.json") and city.has_node("RubikWestEndTransitions"):
			var west=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_lighting_end_extensions.json"))
			# The two new roots rest on the actual newly modeled western walls;
			# the original 58 small cap patches remain exactly unchanged.
			design.records.append_array(west.records)
			design.removedOldGeneric.append_array(west.removedOldGeneric)
		if FileAccess.file_exists("res://tools/rubik65_lighting_coping_extension.json") and city.has_node("RubikSO401Coping59"):
			var cap59=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik65_lighting_coping_extension.json"))
			design.records.append_array(cap59.records)
		for row in design.removedOldGeneric:renew[int(row.index)]=true
	for i in range(0,placements.size(),4):
		if renew.has(int(i/4)):continue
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
	if design!=null:install_rubik_design(design)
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
	high_lamp.emission_energy_multiplier=night*2.7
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
			var high=high_heads.has(selected[i])
			light.light_color=Color("edf1e8") if high else Color("ffd19a")
			light.spot_range=28. if high else 16.
			light.light_energy=night*(17.0 if high else 8.6)*(1.-smoothstep(36,69,point.distance_to(light.position)))
	sync_halos(point,night)


# Reuse the same bounded night-light pool for the four historical plaza lamps.
func register_heritage(point:Vector3):
	var key=cell(point)
	if not cells.has(key):cells[key]=[]
	cells[key].append(point)

# One draw for the nearby lamp lenses, reusing the existing light selection.
var halos:MultiMeshInstance3D
var historic_points:PackedVector3Array

func setup_halos(lanterns):
	for lamp_node in lanterns:historic_points.append(lamp_node.position+Vector3.UP*.06)
	var quad=QuadMesh.new()
	quad.size=Vector2(2.2,2.2)
	var effect=ShaderMaterial.new()
	effect.shader=preload("res://lamp_haze.gdshader")
	quad.material=effect
	var batch=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.use_colors=true
	batch.mesh=quad
	batch.instance_count=units.size()+historic_points.size()
	batch.visible_instance_count=0
	halos=MultiMeshInstance3D.new()
	halos.multimesh=batch
	halos.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	halos.extra_cull_margin=1.5
	add_child(halos)

func sync_halos(point,night):
	if halos==null:return
	var batch=halos.multimesh
	var used=0
	if night>.01:
		for pos in historic_points:
			if point.distance_squared_to(pos)>64.*64.:continue
			batch.set_instance_transform(used,Transform3D(Basis.IDENTITY,pos))
			batch.set_instance_color(used,Color(1.,.69,.32,night))
			used+=1
		for i in selected.size():
			var source=units[i]
			var color=source.light_color
			color.a=night*(1.-smoothstep(36.,69.,point.distance_to(source.position)))
			batch.set_instance_transform(used,Transform3D(Basis.IDENTITY,source.position))
			batch.set_instance_color(used,color)
			used+=1
	batch.visible_instance_count=used
	halos.visible=used>0
