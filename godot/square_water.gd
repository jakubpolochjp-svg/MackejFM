extends RefCounted

# Measured perimeter of the original props.fm water disk. The lip is
# irregular, so the inset follows all eight corners instead of a circle.
const CENTER=Vector2(21.93625,.1775)
const CORNERS=[
	Vector2(19.42,.911),Vector2(20.546,2.484),Vector2(22.567,2.889),
	Vector2(24.27,1.409),Vector2(24.33,-.629),Vector2(23.264,-2.108),
	Vector2(21.363,-2.34),Vector2(19.729,-1.196)]
var surfaces=[]

func basin(origin,impacts):
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://basin.gdshader")
	mat.set_shader_parameter("origin",origin)
	mat.set_shader_parameter("impacts",impacts)
	surfaces.append(mat)
	return mat

func install(game):
	preload("res://florian_statue.gd").new().install(game,CENTER)
	for entry in game.mistek_square.furnishings:
		if entry.source.kind=="fountain":
			entry.mesh.set_surface_override_material(1,basin(Vector2.ZERO,Vector2(1.436,.435)))
	var disk=SurfaceTool.new()
	disk.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in CORNERS.size():
		for q in [CENTER,CORNERS[i],CORNERS[(i+1)%CORNERS.size()]]:
			var pos=CENTER.lerp(q,.993)
			disk.set_normal(Vector3.UP)
			disk.add_vertex(Vector3(pos.x,2.108,pos.y))
	var pool=MeshInstance3D.new()
	pool.name="FlorianWater"
	pool.mesh=disk.commit()
	pool.material_override=basin(CENTER,Vector2(.36,1.6))
	pool.visibility_range_end=65.
	pool.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	game.add_child(pool)
	var jets=SurfaceTool.new()
	jets.begin(Mesh.PRIMITIVE_TRIANGLES)
	for offset in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
		var direction=Vector3(0,0,offset.y)
		var start=Vector3(CENTER.x+.36*offset.x,3.324,CENTER.y)+direction*.65
		# Ballistic stream terminating at the spout axis on the pool.
		for k in 16:
			var a=k/16.
			var b=(k+1)/16.
			var p=start+direction*(.95*a)+Vector3.UP*(.27*a-1.49*a*a)
			var q=start+direction*(.95*b)+Vector3.UP*(.27*b-1.49*b*b)
			var axis=(q-p).normalized()
			var side=direction.cross(Vector3.UP)
			var tube=CylinderMesh.new()
			tube.height=p.distance_to(q)
			tube.radial_segments=6
			tube.rings=0
			tube.cap_top=false
			tube.cap_bottom=false
			tube.bottom_radius=.027-.012*a
			tube.top_radius=.027-.012*b
			jets.append_from(tube,0,Transform3D(Basis(side,axis,side.cross(axis)),(p+q)*.5))
	var stream=MeshInstance3D.new()
	stream.name="FlorianStreams"
	stream.mesh=jets.commit()
	var material=StandardMaterial3D.new()
	material.albedo_color=Color(.68,.87,.94,.68)
	material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	material.roughness=.15
	stream.material_override=material
	stream.visibility_range_end=38.
	stream.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	game.add_child(stream)
