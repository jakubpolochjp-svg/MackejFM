extends SceneTree
# Confirm exact existing ground, existing shader image and unchanged old masks.
func _init():call_deferred("run")
func run():
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik83_north_transition_qa.json"))
	var old=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik80_north_road_mask_qa.json"))
	var before=Image.new();assert(before.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/rubik80_north_road_mask.fm"))==OK)
	var tile=g.region.tiles.values()[0];var mat:ShaderMaterial=tile.material_override
	var after:Image=mat.get_shader_parameter("rubik_north_road_mask").get_image()
	assert(after.get_size()==Vector2i(data.pixels[0],data.pixels[1]))
	assert(mat.get_shader_parameter("rubik_north_road_origin")==Vector2(data.originXZ[0],data.originXZ[1]))
	var delta=Vector2i(int((old.originXZ[0]-data.originXZ[0])*8.),int((old.originXZ[1]-data.originXZ[1])*8.))
	var fails=[];var checked=0;var prior=0;var max_delta=0.;var min_y=INF;var max_y=-INF;var unchanged=0;var max_step=0.;var previous=[]
	for y in before.get_height():
		for x in before.get_width():
			var p=before.get_pixel(x,y).r;var q=after.get_pixel(x+delta.x,y+delta.y).r
			if q+0.00001<p:fails.append(["old reduced",x,y])
			if old.originXZ[1]+(y+.5)/8.>=235:
				if absf(p-q)>.00001:fails.append(["old altered south",x,y])
				else:unchanged+=1
			prior+=1
	for i in range(0,data.bounds.size(),8):
		var row=data.bounds[i];var z=float(row[0]);var xmid=lerpf(row[1],row[2],.5)
		g.prioritize(Vector3(xmid,0.,z));await physics_frame;await physics_frame
		var heights=[]
		for f in [.08,.25,.5,.75,.92]:
			var x=lerpf(row[1],row[2],f);var expected=g.ground(x,z);var p=Vector3(x,expected,z)
			var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.8,p-Vector3.UP*.8,5,[g.player.get_rid(),g.car.get_rid()]);ray.hit_back_faces=true
			var h=g.get_world_3d().direct_space_state.intersect_ray(ray)
			if h.is_empty():fails.append([x,z,"floor miss"]);continue
			var height=h.position.y;var error=absf(height-expected)
			max_delta=maxf(max_delta,error);min_y=minf(min_y,height);max_y=maxf(max_y,height)
			if error>.25 or height<=-17.5 or height>=-13.:fails.append([x,z,"support/height",height,error])
			heights.append(height);checked+=1
		if heights.size()==previous.size():
			for j in heights.size():max_step=maxf(max_step,absf(heights[j]-previous[j]))
		previous=heights
	print("NORTH TRANSITION SUPPORT ",checked," rays; max ground delta ",max_delta," height range ",min_y," to ",max_y," max longitudinal step ",max_step,"; old coverage comparisons ",prior," exact south pixels ",unchanged," failures ",fails)
	g.queue_free();await process_frame
	quit(0 if checked==95 and prior==55680 and unchanged>0 and fails.is_empty() else 1)
