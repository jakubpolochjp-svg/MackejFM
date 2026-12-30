extends Node3D
# Position is measured along the track centreline in metres.
var route=FileAccess.get_file_as_bytes("res://world/service.fm").to_vector3_array()
var stations=JSON.parse_string(FileAccess.get_file_as_string("res://world/stops.fm"))
var names=["Frýdek-Místek","Dobrá"]
var coaches=[]
var distance=0.
var destination=1
var dwell=0.
var speed=0.
var riding=false
var limits=PackedFloat32Array()
var dobra_access={}
var dobra_access_body:StaticBody3D

func point(s):
	var u=clampf(s,0.,route.size()-1.001)
	return route[int(u)].lerp(route[int(u)+1],u-int(u))

func initialize(lib,game=null):
	for kind in ["814","914"]:
		var car=MeshInstance3D.new()
		car.mesh=lib.mesh("unit"+kind)
		car.visibility_range_end=300
		add_child(car)
		coaches.append(car)
	limits.resize(route.size())
	for i in route.size():
		var a=point(i-12)
		var b=point(i)
		var c=point(i+12)
		var angle=Vector2(b.x-a.x,b.z-a.z).angle_to(Vector2(c.x-b.x,c.z-b.z))
		var limit=11.11 if i<stations[0]+300 or i>stations[1]-300 else 22.22
		limits[i]=minf(limit,1.25*sqrt(12./maxf(.001,absf(angle))))
	# Pre-brake for speed restrictions in either direction.
	for i in range(1,limits.size()):
		limits[i]=minf(limits[i],sqrt(limits[i-1]*limits[i-1]+1.1))
	for i in range(limits.size()-2,-1,-1):
		limits[i]=minf(limits[i],sqrt(limits[i+1]*limits[i+1]+1.1))
	build_platform(0,game)
	build_platform(1,game)
	depart_from(0,40.)

func depart_from(index,wait):
	distance=stations[index]
	destination=1-index
	speed=0.
	dwell=wait
	place()

func place():
	for i in 2:
		var s=distance+(7.11 if i==0 else -7.11)
		var a=point(s-4.25)
		var b=point(s+4.25)
		var dir=(b-a).normalized()*(1 if i==0 else -1)
		coaches[i].transform=Transform3D(Basis.looking_at(dir,Vector3.UP,true),(a+b)*.5)

func tick(dt):
	if dwell>0:
		dwell=maxf(0,dwell-dt)
		return
	var remaining=absf(stations[destination]-distance)
	var target=minf(limits[int(distance)],sqrt(1.1*remaining))
	speed=move_toward(speed,target,dt*(.45 if target>speed else .58))
	distance=move_toward(distance,stations[destination],speed*dt)
	if absf(distance-stations[destination])<.015:
		depart_from(destination,25.)
	else:place()

func can_board(p):
	return dwell>0 and point(distance).distance_to(p)<19

func platform():
	var right=coaches[0].basis.x
	var side=Vector3(479,0,859) if destination==1 else Vector3(4834,0,1667)
	return point(distance)+right*signf((side-point(distance)).dot(right))*3.6

func platform_part(parent,size,offset,color,solid=false):
	var mesh=BoxMesh.new()
	mesh.size=size
	var mat=StandardMaterial3D.new()
	mat.albedo_color=Color(color)
	mat.roughness=.83
	mesh.material=mat
	var block=MeshInstance3D.new()
	block.mesh=mesh
	block.position=offset
	parent.add_child(block)
	if solid:
		var shape=CollisionShape3D.new()
		shape.shape=BoxShape3D.new()
		shape.shape.size=size
		shape.position=offset
		parent.add_child(shape)
	return block

func build_platform(index,game=null):
	var s=stations[index]
	var along=(point(s+12)-point(s-12)).normalized()
	var facing=Basis.looking_at(along,Vector3.UP,true)
	var sign_to_building=-1.
	var stop=StaticBody3D.new()
	stop.transform=Transform3D(facing,point(s)+facing.x*sign_to_building*3.46)
	add_child(stop)
	platform_part(stop,Vector3(3.24,1.45,39),Vector3(0,-.335,0),"a9a69d",true)
	platform_part(stop,Vector3(.17,.015,39),Vector3(-1.22*sign_to_building,.395,0),"f4c142")
	platform_part(stop,Vector3(.22,.022,39),Vector3(-1.51*sign_to_building,.395,0),"ddd9cf")
	if index==1 and game!=null:build_dobra_access(game,stop)
	for end in [-1,1]:
		var ramp=StaticBody3D.new()
		ramp.rotation.x=end*.19
		ramp.position=Vector3(0,-.48,end*22.2)
		stop.add_child(ramp)
		platform_part(ramp,Vector3(3.24,.7,5.75),Vector3.ZERO,"a9a69d",true)
		var center=Vector3(sign_to_building*1.1,3.54,end*12.)
		for offset in [-1.52,1.52]:
			platform_part(stop,Vector3(.09,3.18,.09),center+Vector3(0,-1.59,offset),"384958")
		platform_part(stop,Vector3(.12,.77,4.4),center,"104574")
		for side in [-1,1]:
			var label=Label3D.new()
			label.text=names[index]
			label.font_size=64
			label.pixel_size=.0076
			label.outline_size=0
			label.rotation.y=side*PI/2.
			label.position=center+Vector3(.068*side,0,0)
			stop.add_child(label)


func build_dobra_access(game,stop:StaticBody3D):
	# Gameplay accessibility repair, not surveyed ramp geometry: source
	# footway 436173770 intersects the stylized platform's outer edge.
	# Keep the real footway alignment, use a small neutral sloped connector,
	# and do not extend into the tracks or alter the train's service route.
	var a=stop.to_local(Vector3(4817.6,stop.position.y,1680.97))
	var b=stop.to_local(Vector3(4824.76,stop.position.y,1653.95))
	var t=(-1.62-a.x)/(b.x-a.x)
	if not is_finite(t) or t<0. or t>1.:return
	var z=lerpf(a.z,b.z,t)
	if absf(z)>17.8:return
	var vertices=PackedVector3Array()
	var normals=PackedVector3Array()
	var indices=PackedInt32Array()
	# A short flat landing beyond the vertical platform edge avoids a
	# centimeter-scale lip in CharacterBody3D's continuous motion.
	for x in [-5.62,-1.92,-1.42]:
		for zz in [z-.92,z+.92]:
			var p=stop.to_global(Vector3(x,.40,zz))
			if x< -5.:p.y=game.surface_height(p)+.015
			vertices.append(p)
			normals.append(Vector3.UP)
	for i in [0,2]:indices.append_array(PackedInt32Array([i,i+1,i+2,i+1,i+3,i+2]))
	var arrays=[];arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_INDEX]=indices
	var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var surface=MeshInstance3D.new();surface.mesh=mesh
	var material=StandardMaterial3D.new();material.albedo_color=Color("a9a69d");material.roughness=.83;material.cull_mode=BaseMaterial3D.CULL_DISABLED
	surface.material_override=material
	dobra_access_body=StaticBody3D.new();dobra_access_body.name="DobraFootwayAccess"
	var collider=CollisionShape3D.new();var shape=mesh.create_trimesh_shape();shape.backface_collision=true;collider.shape=shape
	dobra_access_body.add_child(collider);dobra_access_body.add_child(surface);add_child(dobra_access_body)
	dobra_access={"lower":(vertices[0]+vertices[1])*.5,"landing":(vertices[4]+vertices[5])*.5,"points":vertices,"source":"436173770"}
