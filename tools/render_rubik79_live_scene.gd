extends SceneTree
# Current controlled stage78 runtime, staged camera fixtures only.
# NPCs spawn and move through actual Rubikova local life and signal logic;
# no NPC teleport, no artificially inserted traffic, no composited image.
var report=[]
func _init():call_deferred("run")
func floor_at(g,p,up=.8,down=.8):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*up,p-Vector3.UP*down,5,[g.player.get_rid(),g.car.get_rid()]);q.hit_back_faces=true
	return g.get_world_3d().direct_space_state.intersect_ray(q)
func visible(g,p,max_distance):
	if g.camera.position.distance_to(p)>max_distance or not g.camera.is_position_in_frustum(p):return false
	var q=PhysicsRayQueryParameters3D.create(g.camera.position,p,1,[g.player.get_rid(),g.car.get_rid()])
	return g.get_world_3d().direct_space_state.intersect_ray(q).is_empty()
func stats(g,max_distance,min_distance=0.):
	var out={"movingUpper":0,"waitingUpper":0,"movingLower":0,"localWalkers":0,"committedPedestrians":0,"allVisibleCars":0}
	for a in g.life.vehicles:
		if not a.open_route or g.camera.position.distance_to(a.root.position+Vector3.UP*.8)<min_distance or not visible(g,a.root.position+Vector3.UP*.8,max_distance):continue
		out.allVisibleCars+=1
		if a.root.position.y<-20.:
			if a.speed>.5:out.movingLower+=1
		elif a.speed>.5:out.movingUpper+=1
		elif a.speed<.2:out.waitingUpper+=1
	for a in g.life.walkers:
		if a.walk_local and visible(g,a.root.position+Vector3.UP*.9,max_distance):
			out.localWalkers+=1
			if a.walk_crossing!="":out.committedPedestrians+=1
	return out
func set_camera(g,eye,target,ortho=false,size=90.):
	g.camera.projection=Camera3D.PROJECTION_ORTHOGONAL if ortho else Camera3D.PROJECTION_PERSPECTIVE
	if ortho:g.camera.size=size
	else:g.camera.fov=75.
	g.camera.position=eye;g.camera.look_at(target,Vector3(0,0,-1) if ortho else Vector3.UP)
func capture(g,folder,name,tick,counts,eye_established=true):
	var state={"name":name,"simSeconds":tick/60.,"eye":[g.camera.position.x,g.camera.position.y,g.camera.position.z],"supportedEye":eye_established,"signalGroup":g.life.rubik_signal_group,"signalState":g.life.rubik_signal_state,"visibleCounts":counts,"localVehicleTotal":g.life.vehicles.size(),"localPedestrianTotal":g.life.walkers.size(),"signalViolations":g.life.rubik_signal_violations,"pedestrianViolations":g.life.rubik_walk_violations}
	report.append(state)
	print("ACTUAL LIVE CAMERA ",state)
	if DisplayServer.get_name()!="headless":
		for j in 3:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image();assert(not img.is_empty() and img.get_width()>=1000)
		assert(img.save_jpg(folder+"/"+name+".jpg",.94)==OK)
func run():
	root.size=Vector2i(1280,720)
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.reset();await physics_frame
	var focus=Vector3(528,-16.5,299)
	g.prepare_still(focus);g.prioritize(focus);await physics_frame;await physics_frame
	var base=floor_at(g,focus,2.,2.);assert(not base.is_empty())
	g.player.position=base.position+Vector3.UP*.04;g.car.position=Vector3(0,0,0)
	g.driving=false;g.train.riding=false
	g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide();g.district.hide()
	g.life.rubik_open_enabled=true;g.life.rubik_signal_enabled=true;g.life.set_population_enabled(true)
	g.cycle.set_hour(14.)
	var north=Vector3(525.5,-16.5,271.0)
	var n=floor_at(g,north,1.5,1.5);assert(not n.is_empty())
	var north_eye=n.position+Vector3.UP*1.65
	var lower_data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik72_lower_edges.json"))
	var lr=lower_data.rows.filter(func(r):return is_equal_approx(float(r.s),-45.7) and int(r.side)==1)[0]
	var normal=Vector3(lower_data.normal[0],0,lower_data.normal[1])
	var e=Vector3(lr.edgeXZ[0],lr.baseY,lr.edgeXZ[1])
	var lf=floor_at(g,e-normal*float(lr.startDistanceM));assert(not lf.is_empty())
	var lower_eye=lf.position+Vector3.UP*1.65-normal*.3
	var axis=Vector3(.9318169159622531,0.,-.36292869151748697)
	var folder=OS.get_environment("FM_VISUAL_QA")
	var got={}
	for tick in range(60*360):
		g.train.tick(1./60.);g.local_life(1./60.)
		if tick%30!=0:continue
		await physics_frame
		if tick>=60*5 and not got.has("overview"):
			set_camera(g,Vector3(538.,40.,295.),Vector3(538.,-17.,295.),true,90.)
			var c=stats(g,110.)
			if c.movingUpper+c.waitingUpper>=3 and c.localWalkers>=2:
				await capture(g,folder,"01-live-overview",tick,c,false);got.overview=true
		if not got.has("street"):
			set_camera(g,north_eye,Vector3(537.,-16.5,295.))
			var c=stats(g,90.)
			if c.movingUpper>=1 and c.waitingUpper>=1:
				await capture(g,folder,"02-live-upper-traffic",tick,c);got.street=true
		if not got.has("crossing") and g.life.rubik_walk_green():
			for a in g.life.walkers:
				if not a.walk_local or a.walk_crossing=="":continue
				var p:Vector3=a.root.position
				var eye=Vector3.INF
				for shift in [Vector3(4.,0.,3.5),Vector3(-4.,0.,3.5),Vector3(4.,0.,-3.5),Vector3(-4.,0.,-3.5)]:
					var f=floor_at(g,p+shift,1.2,1.2)
					if f.is_empty() or absf(f.position.y-p.y)>.8:continue
					var candidate=f.position+Vector3.UP*1.65
					set_camera(g,candidate,p+Vector3.UP*.9)
					if visible(g,p+Vector3.UP*.9,20.):eye=candidate;break
				if eye==Vector3.INF:continue
				var c=stats(g,60.)
				if c.committedPedestrians>=1:
					await capture(g,folder,"03-live-pedestrian-green",tick,c);got.crossing=true;break
		if not got.has("lower"):
			set_camera(g,lower_eye,lower_eye+axis*14.+normal*3.-Vector3.UP*.8)
			var c=stats(g,50.,8.)
			var near_car=false
			for a in g.life.vehicles:
				if a.root.position.distance_to(g.camera.position)<7.:near_car=true
			if c.movingLower>=1 and not near_car:
				await capture(g,folder,"04-live-lower-traffic",tick,c);got.lower=true
		if got.size()==4:break
	var ok=got.size()==4 and g.life.rubik_signal_violations==0 and g.life.rubik_walk_violations==0
	print("ACTUAL LIVE VISUAL MATRIX ",DisplayServer.get_name()," views ",got.keys()," signal violations ",g.life.rubik_signal_violations," pedestrian violations ",g.life.rubik_walk_violations," result ",ok)
	if not folder.is_empty():
		var out=FileAccess.open(folder+"/live-view-evidence.json",FileAccess.WRITE);out.store_string(JSON.stringify({"views":report,"success":ok},"\t"))
	g.queue_free();await process_frame
	quit(0 if ok else 1)
