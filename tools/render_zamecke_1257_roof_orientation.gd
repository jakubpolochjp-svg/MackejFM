extends SceneTree
# Diagnostic only. Existing 1257's source verified standing-seam roof has
# alternating upper/lower source normals. Correct *both* backwards
# winding and normals on upward roof planes; preserve geometry, UV, color,
# material, every other surface and collision.
func _init():call_deferred("run")
func flip_indices(ix:PackedInt32Array,no:PackedVector3Array,p:PackedVector3Array)->int:
	var count=0
	for k in range(0,ix.size(),3):
		var a=ix[k];var b=ix[k+1];var c=ix[k+2]
		if no[a].y<-.8 and no[b].y<-.8 and no[c].y<-.8 and minf(p[a].y,minf(p[b].y,p[c].y))>9.:
			var cp=(p[b]-p[a]).cross(p[c]-p[a])
			if cp.length_squared()>1e-12 and cp.normalized().y>.8:
				ix[k+1]=c;ix[k+2]=b;count+=1
	return count
func oriented(parts:Array)->Array:
	var out=parts.duplicate(false);var entry=out[1].duplicate(false);var arrays=entry[0].duplicate(false)
	var p:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var src_n:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var n=src_n.duplicate();var src_i:PackedInt32Array=arrays[Mesh.ARRAY_INDEX];var ix=src_i.duplicate()
	assert(p.size()==6570 and ix.size()==2192*3)
	var count=flip_indices(ix,src_n,p);assert(count==1106)
	var changed={};var protected={}
	for k in range(0,ix.size(),3):
		var target=changed if src_i[k+1]!=ix[k+1] else protected
		for j in 3:target[ix[k+j]]=true
	assert(changed.size()==3314)
	for j in changed:
		assert(not protected.has(j));n[j]=-n[j]
	var lod=entry[1].duplicate(false)
	for key in lod:
		var old:PackedInt32Array=lod[key];var new=old.duplicate();var flips=flip_indices(new,src_n,p);lod[key]=new
		print("ORIENT roof LOD ",key," reversed ",flips," / ",old.size()/3)
	arrays[Mesh.ARRAY_NORMAL]=n;arrays[Mesh.ARRAY_INDEX]=ix;entry[0]=arrays;entry[1]=lod;out[1]=entry
	print("ORIENT roof exact source triangles ",count," vertices ",changed.size()," all other data unchanged")
	return out
func shot(folder:String,name:String):
	for j in 4:await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
	print("ORIENT actual ",name," ",img.get_size())
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	var front=Vector3(5.75,2.171113,36.75);var outward=Vector3(.153,0.,-.988).normalized()
	assert(await g.settle(front+outward*12.));await physics_frame
	var body=g.resident["BU.29274919"];var inst:MeshInstance3D=body.get_child(0)
	var original=inst.mesh
	var source=preload("res://zamecke_1257_door.gd").visual_parts(g.assets.decode("BU.29274919"))
	var corrected=g.assets.upload(oriented(source))
	assert(corrected.get_surface_count()==2 and corrected.get_aabb().is_equal_approx(original.get_aabb()))
	if DisplayServer.get_name()=="headless":
		print("ORIENT headless exact source data PASS")
		g.queue_free();await process_frame;quit();return
	var folder=OS.get_environment("FM_VISUAL_QA")
	var views=[
		["01-roof-top",Vector3(3.9,40.,51.08),Vector3(3.9,2.17,51.08),true,45.],
		["02-roof-oblique",Vector3(31.,32.,29.),Vector3(3.9,12.,51.08),false,0.],
		["03-street",front+outward*10.,front+Vector3.UP*2.4,false,0.]]
	for v in views:
		var eye=v[1];g.prepare_still(eye);g.prioritize(eye);await physics_frame;await physics_frame
		g.cycle.set_hour(14.);g.streetlights.update_lights(eye,false,false);g.player.hide()
		if v[0]=="03-street":
			g.player.position=g.on_floor(eye);eye=g.player.position+Vector3.UP*2.05
		else:g.player.position=eye
		g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if v[3] else Camera3D.PROJECTION_PERSPECTIVE
		if v[3]:g.camera.size=v[4]
		else:g.camera.fov=65.
		g.camera.position=eye;g.camera.look_at(v[2],Vector3(0,0,-1) if v[3] else Vector3.UP)
		for state in ["before","after"]:
			inst.mesh=corrected if state=="after" else original
			await shot(folder,v[0]+"-"+state)
	print("ORIENT actual PASS ",RenderingServer.get_video_adapter_name())
	g.queue_free();await process_frame;quit()
