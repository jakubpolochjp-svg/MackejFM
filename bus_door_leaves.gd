extends Node3D
# Hinged/sliding appearance ported from the user project's existing bus.
# Identical shared mesh for six leaves, animate positions rather than geometry.
var leaves=[]
var open_fraction=0.
func append_box(st,size:Vector3,at:Vector3):
	var b=BoxMesh.new();b.size=size;st.append_from(b,0,Transform3D(Basis.IDENTITY,at))
func initialize(frame:Material,glass:Material,half_width:float,floor_height:float):
	var combined=ArrayMesh.new()
	var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(frame)
	for z in [-.27,.27]:append_box(st,Vector3(.06,2.2,.06),Vector3(0,floor_height+1.1,z))
	for y in [.06,1.,2.16]:append_box(st,Vector3(.06,.08,.6),Vector3(0,floor_height+y,0))
	st.commit(combined)
	st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES);st.set_material(glass)
	append_box(st,Vector3(.04,2.1,.5),Vector3(0,floor_height+1.1,0));st.commit(combined)
	for z in [-5.15,.2,3.75]:
		for side in [-1,1]:
			var leaf=MeshInstance3D.new();leaf.mesh=combined
			var home=Vector3(half_width+.03,0,z+side*.3)
			leaf.position=home;add_child(leaf);leaves.append({"node":leaf,"home":home,"side":side})
func set_fraction(value:float):
	open_fraction=clampf(value,0.,1.)
	for leaf in leaves:
		leaf.node.position=leaf.home+Vector3(.12*open_fraction,0,leaf.side*.42*open_fraction)
