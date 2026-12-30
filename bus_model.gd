extends Node3D
# Port of the existing project's original HTML bus proportions and palette.
# Batched exterior/near interior; no active service or collision until route QA.
const LENGTH=12.
const WIDTH=2.55
const HEIGHT=3.
const FLOOR=.36
var parts={}
var materials={}
var mesh:MeshInstance3D
var signs=[]
var detail=false
var door_animation:Node3D

func material(id,color:Color,roughness=.83,transparent=false,emission=0.):
	var m=StandardMaterial3D.new();m.albedo_color=color;m.roughness=roughness
	if transparent:
		m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode=BaseMaterial3D.CULL_DISABLED
	if emission>0.:
		m.emission_enabled=true;m.emission=color;m.emission_energy_multiplier=emission
	materials[id]=m

func append(id:String,primitive:PrimitiveMesh,at:Vector3,basis=Basis.IDENTITY):
	if not parts.has(id):
		var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(materials[id]);parts[id]=st
	parts[id].append_from(primitive,0,Transform3D(basis,at))

func box(id:String,size:Vector3,at:Vector3):
	var b=BoxMesh.new();b.size=size;append(id,b,at)

func wheel(id:String,radius:float,width:float,at:Vector3,segments:int):
	var c=CylinderMesh.new();c.top_radius=radius;c.bottom_radius=radius;c.height=width;c.radial_segments=segments;c.rings=1
	append(id,c,at,Basis(Vector3.BACK,PI/2.))

func make_sign(text:String,at:Vector3,yaw:float,scale_px:float):
	var label=Label3D.new();label.text=text;label.font_size=42;label.pixel_size=scale_px;label.outline_size=0
	label.modulate=Color("ffcb55");label.no_depth_test=false;label.shaded=false;label.position=at;label.rotation.y=yaw
	add_child(label);signs.append(label)

func initialize(line_id:String,line_color:Color,destination:String,detailed=true):
	if mesh!=null:return false
	detail=detailed
	material("body",Color("eef0ee"),.43);material("stripe",line_color,.42)
	material("frame",Color("1c1e1f"),.75);material("rubber",Color("151515"),.91)
	material("metal",Color("b9bcbc"),.37);material("dark",Color("56595a"),.9)
	material("glass",Color(.114,.23,.25,.38 if detail else 1.),.24,detail)
	material("head",Color("fff6d8"),.25,false,.36);material("tail",Color("a51b17"),.3,false,.22)
	if detail:
		material("seat",Color("2f6f63"),.77);material("seat2",Color("284a7a"),.77);material("pole",Color("e7c21c"),.5)
	var hw=WIDTH*.5;var hl=LENGTH*.5;var top=2.62
	for sx in [-1,1]:
		var panels=[Vector2(-hl,hl)]
		# Near-detail right flank has actual openings under the moving leaves.
		if detailed and sx==1:panels=[Vector2(-hl,-5.75),Vector2(-4.55,-.4),Vector2(.8,3.15),Vector2(4.35,hl)]
		for panel in panels:
			var span=panel.y-panel.x;var z=(panel.x+panel.y)*.5
			box("body",Vector3(.06,1.,span),Vector3(sx*hw,.8,z))
			box("stripe",Vector3(.07,.34,span),Vector3(sx*(hw+.005),.47,z))
			box("glass",Vector3(.04,1.32,span),Vector3(sx*(hw-.01),1.66,z))
		box("frame",Vector3(.07,.12,LENGTH),Vector3(sx*hw,.27,0))
		box("body",Vector3(.06,.3,LENGTH),Vector3(sx*hw,top-.12,0))
		for k in range(7 if detail else 5):
			var z=lerpf(-hl+.8,hl-.4,float(k)/(6. if detail else 4.))
			var doorway=detail and sx==1 and (absf(z+5.15)<.62 or absf(z-.2)<.62 or absf(z-3.75)<.62)
			if not doorway:box("frame",Vector3(.075,1.36,.09),Vector3(sx*(hw+.01),1.66,z))
	box("body",Vector3(WIDTH,.06,LENGTH),Vector3(0,top,0))
	box("body",Vector3(WIDTH*.8,.32,5.4),Vector3(0,top+.19,.6))
	box("metal",Vector3(WIDTH*.62,.24,1.6),Vector3(0,top+.15,4.6))
	# Windshield and rear, small body panels and source green chin.
	box("frame",Vector3(WIDTH,.26,.07),Vector3(0,top-.15,-hl))
	box("glass",Vector3(WIDTH-.18,1.62,.04),Vector3(0,1.68,-hl-.01))
	box("body",Vector3(WIDTH,.5,.06),Vector3(0,.66,-hl))
	box("stripe",Vector3(WIDTH,.22,.08),Vector3(0,.42,-hl-.01))
	box("frame",Vector3(WIDTH,.14,.08),Vector3(0,.85,-hl-.01))
	box("body",Vector3(WIDTH,1.,.06),Vector3(0,.86,hl))
	box("glass",Vector3(WIDTH-.3,1.2,.04),Vector3(0,1.78,hl))
	box("frame",Vector3(WIDTH,.3,.07),Vector3(0,top-.15,hl))
	for sx in [-1,1]:
		box("head",Vector3(.42,.14,.05),Vector3(sx*.88,.72,-hl-.03))
		box("tail",Vector3(.16,.5,.05),Vector3(sx*1.08,1.0,hl+.03))
		for z in [-3.55,2.45]:
			wheel("rubber",.5,.30,Vector3(sx*(hw-.18),.5,z),18 if detail else 10)
			wheel("metal",.27,.32,Vector3(sx*(hw-.18),.5,z),12 if detail else 8)
	# Far LOD keeps closed door graphics batched; near LOD uses shared leaves.
	if not detail:
		for z in [-5.15,.2,3.75]:
			for dz in [-.59,0.,.59]:box("frame",Vector3(.065,2.2,.06),Vector3(hw+.045,FLOOR+1.1,z+dz))
			for y in [FLOOR+.06,FLOOR+1.,FLOOR+2.16]:box("frame",Vector3(.07,.075,1.2),Vector3(hw+.045,y,z))
			box("glass",Vector3(.035,2.02,1.06),Vector3(hw+.035,FLOOR+1.1,z))
	box("dark",Vector3(WIDTH-.10,.05,LENGTH-.10),Vector3(0,FLOOR,0))
	if detail:
		for k in 10:
			var z=-2.2+k*.82
			for sx in [-1,1]:
				if sx>0 and absf(z-.2)<1.1:continue
				var m="seat" if k%2==0 else "seat2"
				for x in [.78,.32]:
					box(m,Vector3(.44,.12,.44),Vector3(sx*x,FLOOR+.46,z))
					box(m,Vector3(.44,.56,.10),Vector3(sx*x,FLOOR+.80,z+.20))
		for p in [Vector2(.6,-4.2),Vector2(-.6,-1.2),Vector2(.6,1.6),Vector2(-.6,3.4),Vector2(.6,-2.6)]:
			box("pole",Vector3(.05,top-FLOOR,.05),Vector3(p.x,(top+FLOOR)*.5,p.y))
		box("frame",Vector3(1.,.35,.4),Vector3(-.65,1.05,-5.6))
	var combined=ArrayMesh.new()
	for id in parts:parts[id].commit(combined)
	mesh=MeshInstance3D.new();mesh.mesh=combined;add_child(mesh)
	if detail:
		door_animation=preload("res://bus_door_leaves.gd").new();add_child(door_animation)
		door_animation.initialize(materials.frame,materials.glass,hw,FLOOR)
	make_sign(line_id+"  "+destination,Vector3(0,top-.15,-hl-.075),PI,.0032)
	make_sign(line_id,Vector3(0,top-.15,hl+.075),0.,.0048)
	if detail:make_sign(line_id+"  "+destination,Vector3(hw+.085,2.32,-3.2),PI/2.,.0028)
	parts.clear();return true

func set_doors(open:float):
	if is_instance_valid(door_animation):door_animation.set_fraction(open)
