extends RefCounted

var rig=JSON.parse_string(FileAccess.get_file_as_string("res://world/rig.fm"))
var clips={}
var tracks=PackedInt32Array(rig.tracks)
var skins={}
var models={}
var library

func initialize(loader):
	library=loader
	for body in ["male","female"]:
		var bank={}
		for key in ["idle","walk"]:
			var frames=[]
			for row in rig[body][key]:
				# Frame zero channel is root translation. Cache the remaining
				# channels once with the same float32 conversion as the source.
				var poses:Array[Quaternion]=[]
				for i in row.size():
					var q=row[i]
					var value=Quaternion(q[0],q[1],q[2],q[3])
					poses.append(value.normalized() if i else value)
				frames.append(poses)
			bank[key]=frames
		clips[body]=bank
		var skin=Skin.new()
		for i in rig.names.size():
			var m=rig[body].inv[i]
			var basis=Basis(Vector3(m[0],m[1],m[2]),Vector3(m[4],m[5],m[6]),Vector3(m[8],m[9],m[10]))
			skin.add_bind(i,Transform3D(basis,Vector3(m[12],m[13],m[14])))
		skins[body]=skin

func model(id):
	if models.has(id):return models[id]
	var base=library.mesh(id)
	var arrays=base.surface_get_arrays(0)
	var bytes=FileAccess.get_file_as_bytes("res://world/"+id+"_skin.fm")
	var joints=PackedInt32Array()
	var weights=PackedFloat32Array()
	var n=arrays[Mesh.ARRAY_VERTEX].size()*4
	joints.resize(n)
	weights.resize(n)
	for i in range(0,n,4):
		var total=0.
		for j in 4:total+=bytes[n+i+j]
		for j in 4:
			joints[i+j]=bytes[i+j]
			weights[i+j]=bytes[n+i+j]/maxf(total,1.)
	arrays[Mesh.ARRAY_BONES]=joints
	arrays[Mesh.ARRAY_WEIGHTS]=weights
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.surface_set_material(0,base.surface_get_material(0))
	models[id]=mesh
	return mesh

func create(index):
	var variant=rig.cast[index%rig.cast.size()]
	var body=variant[1]
	var skeleton=Skeleton3D.new()
	for i in rig.names.size():
		skeleton.add_bone(rig.names[i])
		skeleton.set_bone_parent(i,int(rig.parent[i]))
		var rest=rig[body].rest[i]
		var q=Quaternion(rest[3],rest[4],rest[5],rest[6]).normalized()
		skeleton.set_bone_rest(i,Transform3D(Basis(q),Vector3(rest[0],rest[1],rest[2])))
	skeleton.reset_bone_poses()
	var view=MeshInstance3D.new()
	view.mesh=model(variant[0])
	view.skin=skins[body]
	view.skeleton=NodePath("..")
	view.custom_aabb=AABB(Vector3(-.72,-.12,-.78),Vector3(1.44,2.4,1.56))
	skeleton.add_child(view)
	return skeleton

func pose(skeleton:Skeleton3D,index:int,phase:float,moving:bool):
	var body=rig.cast[index%rig.cast.size()][1]
	var frames:Array=clips[body]["walk" if moving else "idle"]
	var offset:=fposmod(phase,1.)*(frames.size()-1)
	var a:Array[Quaternion]=frames[int(offset)]
	var b:Array[Quaternion]=frames[int(offset)+1]
	var t:=offset-int(offset)
	var p:=Vector3(a[0].x,a[0].y,a[0].z).lerp(Vector3(b[0].x,b[0].y,b[0].z),t)
	skeleton.set_bone_pose_position(1,p)
	for i in tracks.size():
		skeleton.set_bone_pose_rotation(tracks[i],a[i+1].slerp(b[i+1],t))
