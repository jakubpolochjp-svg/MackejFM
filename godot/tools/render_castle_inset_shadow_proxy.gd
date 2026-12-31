extends SceneTree
# Diagnostic only. No gameplay file changes. Source visual mesh / collision unchanged;
# test source-based local shadow-only mesh inset to avoid near-coplanar self-shadow.
func _init():call_deferred("run")
func shot(folder:String,name:String):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("CASTLE INSET DIAG ",name," ",img.get_size())
func proxy(source:ArrayMesh,offset:float)->ArrayMesh:
	var mesh=ArrayMesh.new()
	for i in source.get_surface_count():
		var a=source.surface_get_arrays(i)
		var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
		var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		assert(pos.size()==n.size())
		for j in pos.size():
			# Source vertex normals supply direction. No change to source array.
			pos[j]-=n[j].normalized()*offset
		a[Mesh.ARRAY_VERTEX]=pos
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		mesh.surface_set_material(i,source.surface_get_material(i))
	return mesh
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var id="BU.29274925"
	var eye=Vector3(-102.,33.,72.)
	assert(await g.settle(Vector3(eye.x,0.,eye.z)));await physics_frame
	g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
	g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide()
	g.player.position=eye;g.camera.projection=Camera3D.PROJECTION_PERSPECTIVE;g.camera.fov=65.
	g.camera.position=eye;g.camera.look_at(Vector3(-101.,9.,-3.))
	assert(g.resident.has(id) and g.model_visible(id))
	var inst:MeshInstance3D=g.resident[id].get_child(0)
	var src:ArrayMesh=inst.mesh
	var base_cast=inst.cast_shadow
	await shot(folder,"01-south-baseline")
	inst.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var caster=MeshInstance3D.new();caster.name="CastleInsetShadowDiagnostic";caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	g.resident[id].add_child(caster)
	for delta in [.15,.35,.65]:
		caster.mesh=proxy(src,delta)
		await shot(folder,"02-south-inset-"+str(delta).replace(".","-"))
	# Fixed square-facing view; cast shadow on grass/nearby actual geometry remains measurable.
	eye=Vector3(-28.,14.,-16.)
	g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
	g.player.position=eye;g.camera.position=eye;g.camera.look_at(Vector3(-107.,8.,-3.))
	caster.visible=false;inst.cast_shadow=base_cast
	await shot(folder,"03-east-baseline")
	inst.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;caster.visible=true
	for delta in [.15,.35,.65]:
		caster.mesh=proxy(src,delta)
		await shot(folder,"04-east-inset-"+str(delta).replace(".","-"))
	caster.queue_free();inst.cast_shadow=base_cast
	print("CASTLE INSET DIAG PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
