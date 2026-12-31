extends SceneTree
# Exact incremental stage88 A/B; only three added roof orientation corrections differ;
# original stage86 front paint/door, all placements and collision remain.
func _init():call_deferred("run")
func shot(folder:String,name:String):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("ROOF BATCH ACTUAL ",name," ",img.get_size())
func run():
	assert(DisplayServer.get_name()!="headless")
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	var registry=["BU.29274917","BU.29274918","BU.29274924"]
	var views=[
		["01-all-row",Vector3(14.,87.,52.),Vector3(14.,0.,52.),true,79.],
		["02-central-roofs",Vector3(14.,46.,52.),Vector3(14.,0.,52.),true,32.],
		["03-west-end-roof",Vector3(-48.,46.,37.),Vector3(-48.,0.,37.),true,36.],
		["04-roof-oblique",Vector3(34.,38.,20.),Vector3(12.,8.,52.),false,0.],
		["05-street",Vector3(7.280342,0.,26.86779),Vector3(5.75,4.571113,36.75),false,0.]]
	var seen={}
	for v in views:
		var eye=v[1];assert(await g.settle(Vector3(eye.x,0.,eye.z)));await physics_frame
		g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide()
		if v[0]=="05-street":g.player.position=g.on_floor(eye);eye=g.player.position+Vector3.UP*2.05
		else:g.player.position=eye
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if v[3] else Camera3D.PROJECTION_PERSPECTIVE
		if v[3]:g.camera.size=v[4]
		else:g.camera.fov=65.
		g.camera.position=eye;g.camera.look_at(v[2],Vector3(0,0,-1) if v[3] else Vector3.UP)
		var originals={};var corrected={}
		for id in registry:
			if not g.resident.has(id) or not g.model_visible(id):continue
			var body=g.resident[id];var inst:MeshInstance3D=body.get_child(0)
			var parts=g.assets.decode(id)
			if id=="BU.29274919":parts=preload("res://zamecke_1257_door.gd").visual_parts(parts)
			originals[id]=g.assets.upload(parts);corrected[id]=inst.mesh;seen[id]=true
		print("ROOF BATCH ",v[0]," actual models ",originals.keys())
		for state in ["before","after"]:
			for id in originals:
				g.resident[id].get_child(0).mesh=corrected[id] if state=="after" else originals[id]
			await shot(folder,v[0]+"-"+state)
	assert(seen.size()==3)
	print("ROOF BATCH actual PASS 3 incremental models ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
