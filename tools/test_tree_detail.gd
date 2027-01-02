extends SceneTree

func _init():call_deferred("run")
func run():
	var loader=preload("res://assets.gd").new()
	var detail=preload("res://tree_detail.gd")
	var base=loader.mesh("tree")
	var model=detail.create(loader)
	var a=base.surface_get_arrays(0)
	var b=model.surface_get_arrays(0)
	for i in a.size():assert(a[i]==b[i])
	assert(base.surface_get_material(0)==model.surface_get_material(0))
	var vertices:PackedVector3Array=b[Mesh.ARRAY_VERTEX]
	var ix=detail.reduced_indices()
	assert(ix.size()==732*3)
	var offset=0
	for k in 15:
		var count=5 if k==0 else (0 if k==14 else 2)
		offset+=count*14
		var shared={}
		for i in range(0,ix.size(),3):
			if ix[i]<offset or ix[i]>=offset+54:continue
			for j in 3:
				var p=ix[i+j]
				var q=ix[i+(j+1)%3]
				assert(p>=offset and p<offset+54 and p!=q)
				assert(not shared.has(Vector2i(p,q)))
				shared[Vector2i(p,q)]=true
		assert(shared.size()==108)
		for edge in shared:assert(shared.has(Vector2i(edge.y,edge.x)))
		offset+=54
	assert(offset==vertices.size())
	print("PASS tree high mesh exact, 15 closed distant crowns, 732 triangles")
	if DisplayServer.get_name()=="headless":
		quit()
		return
	var camera=Camera3D.new()
	root.add_child(camera)
	var batch=MultiMeshInstance3D.new()
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.instance_count=1
	mm.set_instance_transform(0,Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*10.),Vector3.ZERO))
	batch.multimesh=mm
	root.add_child(batch)
	for distance in [9.,35.,70.,120.,180.,210.]:
		camera.position=Vector3(0,5,distance)
		for mesh in [base,model]:
			mm.mesh=mesh
			for i in 4:await RenderingServer.frame_post_draw
			var n=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
			print("TREE ",distance," original ",mesh==base," primitives ",n)
			if distance==9. or mesh==base:assert(n==1784)
	# Compatibility can count an entire MultiMesh with LOD as one instance.
	# Check the actual image instead of inferring how many trees were drawn.
	mm.instance_count=10
	for j in 10:
		var pos=Vector3((j-4.5)*4.,0,0)
		mm.set_instance_transform(j,Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*10.),pos))
	var folder=OS.get_environment("FM_VISUAL_QA")
	for distance in [45.,180.]:
		camera.position=Vector3(0,5,distance)
		var before:Image
		for mesh in [base,model]:
			mm.mesh=mesh
			for i in 4:await RenderingServer.frame_post_draw
			var img=root.get_texture().get_image()
			if not folder.is_empty():assert(img.save_png(folder+"/trees-%d-%d.png"%[distance,112 if mesh==base else 113])==OK)
			if mesh==base:before=img
			elif distance==45.:assert(before.get_data()==img.get_data())
			else:assert(before.get_data()!=img.get_data())
	print("PASS ten trees, unchanged near view and active far LOD")
	quit()
