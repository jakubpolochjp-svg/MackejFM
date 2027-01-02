extends Node3D
const TYPES=["octestate","brok","prach","mlada"]
const COLORS=["315b71","ae3225","dad9d1","797d76","27313b","ced9dc","865136","4c6756","852e46","9c986b"]
const STEP=64.
var civilians=preload("res://civilians.gd").new()
var vehicles=[]
var walkers=[]
var lanes=[]
var paths=[]
var south_rect=Rect2()
var south_lane_start=-1
var south_path_start=-1
var population_zones={}
var car_zones={}
var person_zones={}
var base_lane_count=0
var base_path_count=0
var cars_at={}
var people_at={}
var fleet=[]
var focus=Vector3.INF
var anchor=Vector3.INF
var elapsed=0.
var counter=0
var refresh=0.
var economy=false
var day=-1.
var rng=RandomNumberGenerator.new()
var pool=[]
var nodes=[]
var crossing_limits={}
var crossing_refresh=0.
var external_bus=null
var population_enabled=true
var sparse_traffic=false
# Rubikova uses surveyed and physically driven finite routes. No endpoint
# wrap or surface-height shortcut. Existing closed city routes stay unchanged.
var rubik_route_begin=-1
var rubik_route_end=-1
var rubik_open_enabled=true # Scoped validated local routes; city continuation handoff remains separate.
var rubik_spawn_visits={}
var rubik_handoffs={}
var rubik_handoff_count=0
# Four protected approach groups are a GAME simulation. The public design
# locates markings but does not publish an actual current phase program.
var rubik_signal_enabled=true
var rubik_signal_rows={}
var rubik_signal_visual=null
var rubik_signal_group=0
var rubik_signal_state=0 # green, yellow, all red
var rubik_signal_elapsed=0.
var rubik_signal_wait_ticks=0
var rubik_signal_phase_changes=0
var rubik_signal_violations=0
var rubik_signal_entries=[0,0,0,0]
var rubik_signal_clearance_ticks=0
# Local pedestrian network is separate from the legacy roadside routes.
# All vehicle approaches are red during the game's on-demand pedestrian phase.
var rubik_walk_enabled=true
var rubik_walk_rows={}
var rubik_walk_entries={}
var rubik_walk_exits={}
var rubik_walk_wait_ticks=0
var rubik_walk_phase_count=0
var rubik_walk_violations=0
# Measured overlap of legacy loop 177's left turn with the verified
# northbound exit (Rubikova extended S/W/E→N). Never spawn in this turn.
const NORTH_TURN_ROUTE=177
const NORTH_TURN_STOP=318.
const NORTH_TURN_COMMIT=318.18
const NORTH_TURN_CLEAR=333.
var north_turn_yields=0
const RUBIK_WALK_GROUP=4
const RUBIK_WALK_ADMISSION=18.
const RUBIK_WALK_CLEARANCE=3.
const RUBIK_CENTER=Vector2(538.,295.)
const CROSS_STEP=2.
const CROSS_SAMPLES=10
var loader=preload("res://assets.gd").new()

class Agent:
	var root:Node3D
	var view:MeshInstance3D
	var route:PackedVector3Array
	var at:=0.
	var variant:=0
	var speed:=0.
	var cruise:=0.
	var direction:=1
	var wait:=0.
	var phase:=0.
	var next_pose:=0.
	var near:=false
	var brake:=false
	var order:=0
	var route_index:=-1
	var forward:=Vector3.FORWARD
	var open_route:=false
	var finished:=false
	var step_m:=1.
	var walk_local:=false
	var walk_crossing:=""
	var walk_waiting:=false
	func sample(d:float)->Vector3:
		var s:=clampf(d,0.,route.size()-1.) if open_route else fposmod(d,route.size())
		var end_index:=mini(int(s)+1,route.size()-1) if open_route else (int(s)+1)%route.size()
		return route[int(s)].lerp(route[end_index],s-int(s))

func cell(p):
	return Vector2i(floori(p.x/STEP),floori(p.z/STEP))

func append_route(points:PackedVector3Array,routes,index,interval):
	var length=points.size()
	for i in range(5,length-4,interval):
		var key=cell(points[i])
		if not index.has(key):index[key]=[]
		index[key].append(Vector2i(routes.size(),i))
	routes.append(points)

func read_paths(file,routes,index,interval):
	var stream=FileAccess.open("res://world/"+file+".fm",FileAccess.READ)
	while stream.get_position()<stream.get_length():
		var length=stream.get_32()
		var points=stream.get_buffer(length*12).to_vector3_array()
		append_route(points,routes,index,interval)

func extend_population(data,key="south"):
	if not data.ready or population_zones.has(key):return
	var b=data.manifest.rect
	var rect=Rect2(Vector2(b[0]-1110,b[1]-1070),Vector2(b[2]-b[0],b[3]-b[1]))
	var start_car=lanes.size()
	var start_person=paths.size()
	for route in data.vehicle_routes:
		car_zones[lanes.size()]=key
		append_route(route,lanes,cars_at,32)
	for route in data.pedestrian_routes:
		person_zones[paths.size()]=key
		append_route(route,paths,people_at,17)
	var cap=mini(8,data.vehicle_routes.size()*2)
	var people_cap=mini(9,data.pedestrian_routes.size()*3)
	var traffic_rect=rect
	if data.manifest.has("trafficRect"):
		var r=data.manifest.trafficRect
		traffic_rect=Rect2(Vector2(r[0]-1110,r[1]-1070),Vector2(r[2]-r[0],r[3]-r[1]))
	population_zones[key]={"rect":rect,"traffic_rect":traffic_rect,"car_begin":start_car,"car_end":lanes.size(),"person_begin":start_person,"person_end":paths.size(),"cars":cap,"cars_low":mini(4,ceili(cap*.5)),"people":people_cap,"people_low":mini(5,ceili(people_cap*.6))}
	if key=="south":
		south_lane_start=start_car
		south_path_start=start_person
		south_rect=rect

func disable_population(key:String):
	if not population_zones.has(key):return
	var zone=population_zones[key]
	for i in range(vehicles.size()-1,-1,-1):
		var a=vehicles[i]
		if a.route_index>=zone.car_begin and a.route_index<zone.car_end:
			vehicles.remove_at(i)
			remove_child(a.root)
			crossing_limits.erase(a)
			pool.append(a)
	for i in range(walkers.size()-1,-1,-1):
		var a=walkers[i]
		if a.route_index>=zone.person_begin and a.route_index<zone.person_end:
			walkers.remove_at(i)
			a.root.queue_free()
	for id in cars_at.keys():
		var keep=[]
		for ref in cars_at[id]:
			if ref.x<zone.car_begin or ref.x>=zone.car_end:keep.append(ref)
		if keep.is_empty():cars_at.erase(id)
		else:cars_at[id]=keep
	for id in people_at.keys():
		var keep=[]
		for ref in people_at[id]:
			if ref.x<zone.person_begin or ref.x>=zone.person_end:keep.append(ref)
		if keep.is_empty():people_at.erase(id)
		else:people_at[id]=keep
	for i in range(zone.car_begin,zone.car_end):
		car_zones.erase(i)
		lanes[i]=PackedVector3Array()
	for i in range(zone.person_begin,zone.person_end):
		person_zones.erase(i)
		paths[i]=PackedVector3Array()
	population_zones.erase(key)
	# Keep all remaining absolute route indices stable. Drop only unused
	# trailing slots; a disabled middle zone cannot shift another zone.
	while lanes.size()>base_lane_count and lanes.back().is_empty():lanes.pop_back()
	while paths.size()>base_path_count and paths.back().is_empty():paths.pop_back()
	if key=="south":
		south_lane_start=-1
		south_path_start=-1
		south_rect=Rect2()

func disable_south_population():
	disable_population("south")

func initialize():
	rng.seed=417390
	read_paths("traffic",lanes,cars_at,32)
	read_paths("footpaths",paths,people_at,17)
	rubik_route_begin=lanes.size()
	if FileAccess.file_exists("res://world/rubik59_traffic.fm") or FileAccess.file_exists("res://world/rubik55_traffic.fm"):
		var stage="59" if FileAccess.file_exists("res://world/rubik59_traffic.fm") else "55"
		# Same route count, X/Z, stop indices and all 14 legacy handoff
		# samples; only 111 existing north approach y samples follow the
		# independently measured underlying road after obsolete ribbon removal.
		var road_source="rubik81_traffic" if stage=="59" and FileAccess.file_exists("res://world/rubik81_traffic.fm") else "rubik"+stage+"_traffic"
		if road_source=="rubik81_traffic":
			var repair=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_north_ground_repair_qa.json"))
			assert(FileAccess.get_sha256("res://world/"+repair.assets.traffic.source)==repair.assets.traffic.sourceSHA256)
			assert(FileAccess.get_sha256("res://world/"+repair.assets.traffic.output)==repair.assets.traffic.outputSHA256)
		read_paths(road_source,lanes,cars_at,32)
		var handoff_data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik"+stage+"_handoff_candidates.json"))
		if typeof(handoff_data)==TYPE_DICTIONARY:
			for r in handoff_data.routes:
				if r.handoff==null:continue
				var h=r.handoff;var idx=rubik_route_begin+int(h.routeIndex);var legacy=int(h.legacyRoute)
				if idx>=lanes.size() or legacy<0 or legacy>=rubik_route_begin:continue
				var valid=true
				for k in range(-1,3):
					if lanes[idx][int(h.openAt)+k].distance_to(lanes[legacy][(int(h.legacyAt)+k)%lanes[legacy].size()])>.0001:valid=false
				if valid:rubik_handoffs[idx]=h
	elif FileAccess.file_exists("res://world/rubik54_traffic.fm"):
		read_paths("rubik54_traffic",lanes,cars_at,32)
	elif FileAccess.file_exists("res://world/rubik53_traffic.fm"):
		read_paths("rubik53_traffic",lanes,cars_at,32)
	rubik_route_end=lanes.size()
	if FileAccess.file_exists("res://world/rubik56_signal_stops.fm"):
		var plan=JSON.parse_string(FileAccess.get_file_as_string("res://world/rubik56_signal_stops.fm"))
		if typeof(plan)==TYPE_DICTIONARY:
			for r in plan.routes:
				var idx=rubik_route_begin+int(r.routeIndex)
				if idx>=rubik_route_end:continue
				if r.controlled and (r.stopAt<0. or r.exitAt>lanes[idx].size()-2):continue
				rubik_signal_rows[idx]=r
	if rubik_walk_enabled and FileAccess.file_exists("res://world/rubik57_walk_lanes.fm"):
		var walk_plan=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik57_walk_candidate.json"))
		if typeof(walk_plan)==TYPE_DICTIONARY:
			var begin=paths.size()
			read_paths("rubik57_walk_lanes",paths,people_at,10)
			for i in walk_plan.routes.size():
				var r=walk_plan.routes[i];var idx=begin+i
				if idx>=paths.size() or paths[idx].size()!=int(r.points) or float(r.metersPerStep)<=0.:continue
				rubik_walk_rows[idx]=r
	base_lane_count=lanes.size()
	base_path_count=paths.size()
	civilians.initialize(loader)
	for key in TYPES:
		var prefix="fleet_"+key
		if key=="octestate" and FileAccess.file_exists("res://tools/rubik82_octestate_liner_repair.json"):
			var report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik82_octestate_liner_repair.json"))
			for model in report.models.values():
				assert(FileAccess.get_sha256("res://world/"+model.source)==model.sourceSHA256)
				assert(FileAccess.get_sha256("res://world/"+model.output)==model.outputSHA256)
			prefix="rubik82_fleet_"+key
		fleet.append([loader.mesh(prefix),loader.mesh(prefix+"_near")])

func make_car():
	var agent=Agent.new()
	agent.root=AnimatableBody3D.new()
	agent.root.sync_to_physics=false
	agent.root.collision_layer=2
	agent.root.collision_mask=0
	var box=BoxShape3D.new()
	box.size=Vector3(1.81,1.34,4.2)
	var collider=CollisionShape3D.new()
	collider.shape=box
	collider.position.y=.69
	agent.root.add_child(collider)
	agent.view=MeshInstance3D.new()
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://traffic.gdshader")
	agent.view.material_override=mat
	agent.root.add_child(agent.view)
	return agent

func spawn_car(path,offset,route_index=-1):
	var a=pool.pop_back() if not pool.is_empty() else make_car()
	crossing_limits.erase(a)
	a.order=counter
	a.variant=counter%4
	counter+=1
	a.route=path
	a.route_index=route_index
	a.open_route=is_rubik_route(route_index)
	if a.open_route:rubik_spawn_visits[route_index]=int(rubik_spawn_visits.get(route_index,0))+1
	a.finished=false
	a.at=offset
	a.cruise=rng.randf_range(7.6,11.8)
	a.speed=a.cruise*.6
	a.near=false
	a.brake=false
	a.view.mesh=fleet[a.variant][0]
	a.view.material_override.set_shader_parameter("paint",Color(COLORS[rng.randi_range(0,COLORS.size()-1)]))
	a.view.material_override.set_shader_parameter("lamps",day)
	a.view.material_override.set_shader_parameter("brakes",0.)
	a.root.position=path[offset]
	a.forward=(a.sample(offset+1.4)-a.sample(offset-1.4)).normalized()
	a.root.basis=Basis.looking_at(a.forward)
	add_child(a.root)
	vehicles.append(a)

func spawn_person(path,offset,route_index=-1):
	var a=Agent.new()
	a.route=path
	a.route_index=route_index
	a.at=offset
	a.order=counter
	a.variant=counter%24
	counter+=1
	a.cruise=rng.randf_range(1.08,1.62)
	a.direction=1 if counter%2 else -1
	a.walk_local=rubik_walk_rows.has(route_index)
	if a.walk_local:
		var r=rubik_walk_rows[route_index]
		a.step_m=float(r.metersPerStep)
		a.direction=1 if offset<float(r.crossings[0].stopForward) else -1
	a.phase=rng.randf()
	a.root=civilians.create(a.variant)
	a.root.position=path[offset]
	a.root.rotation.y=atan2(path[offset+1].x-path[offset-1].x,path[offset+1].z-path[offset-1].z)+(PI if a.direction<0 else 0.)
	add_child(a.root)
	walkers.append(a)

func is_rubik_route(index:int)->bool:
	return rubik_route_begin>=0 and index>=rubik_route_begin and index<rubik_route_end

func populate(people,jump,actor,parked):
	var list=walkers if people else vehicles
	var max_count=(6 if economy else 13) if people else (7 if economy else 14)
	# Three short, partly shared suburban loops must not fill to the
	# downtown budget. Retain the original caps outside this rectangle.
	# The cross-seam route owns its verified union even when the adjoining
	# local zone previously had no vehicle loop. Pedestrian budgets remain local.
	var limit=-1
	var at=Vector2(focus.x,focus.z)
	var rubik_active=not people and rubik_open_enabled and at.distance_to(RUBIK_CENTER)<90.
	var walk_active=people and rubik_walk_enabled and rubik_signal_enabled and at.distance_to(RUBIK_CENTER)<95. and focus.y>-21.
	for zone in population_zones.values():
		var bounds=zone.rect if people else zone.traffic_rect
		if bounds.has_point(at):
			var cap=(zone.people_low if economy else zone.people) if people else (zone.cars_low if economy else zone.cars)
			limit=maxi(limit,cap)
	if limit>=0:max_count=mini(max_count,limit)
	if sparse_traffic:max_count=ceili(max_count*.5)
	var radius=(55. if economy else 84.) if people else (112. if economy else 168.)
	for i in range(list.size()-1,-1,-1):
		var a=list[i]
		# Do not despawn a committed crossing user on a moving focus.
		if people and a.walk_local and a.walk_crossing!="":continue
		if list.size()>max_count or a.root.position.distance_squared_to(focus)>(radius+30.)*(radius+30.):
			list.remove_at(i)
			if people:a.root.queue_free()
			else:
				remove_child(a.root)
				crossing_limits.erase(a)
				pool.append(a)
	if list.size()>=max_count:return
	var index=people_at if people else cars_at
	var routes=paths if people else lanes
	var lo=cell(focus-Vector3(radius,0,radius))
	var hi=cell(focus+Vector3(radius,0,radius))
	var options=[]
	for x in range(lo.x,hi.x+1):
		for z in range(lo.y,hi.y+1):
			for ref in index.get(Vector2i(x,z),[]):
				var candidate_route=routes[ref.x]
				if not people and ref.x==NORTH_TURN_ROUTE and ref.y>=NORTH_TURN_STOP-2. and ref.y<=NORTH_TURN_CLEAR+2.:continue
				var p=candidate_route[ref.y]
				if people and rubik_walk_rows.has(ref.x):
					if not walk_active:continue
					var r=rubik_walk_rows[ref.x]
					# Only spawn outside the first/last crossing approach.
					if ref.y>=float(r.crossings[0].stopForward)-2. and ref.y<=float(r.crossings[-1].stopReverse)+2.:continue
				if not people and is_rubik_route(ref.x):
					# Only populate a directed segment near Rubikova, with its
					# far endpoint currently beyond the normal removal radius.
					if not rubik_active or ref.y>=candidate_route.size()-36:continue
					# Never create a new vehicle already in or beyond the
					# intersection's controlled section.
					if rubik_signal_enabled and rubik_signal_rows.has(ref.x) and ref.y>float(rubik_signal_rows[ref.x].spawnBefore):continue
					if candidate_route[-1].distance_squared_to(focus)<(radius+30.)*(radius+30.):continue
				var d=p.distance_squared_to(focus)
				if d>radius*radius or d<(36. if jump else radius*radius*.55):continue
				options.append(Vector3(ref.x,ref.y,d))
	if options.is_empty():return
	if walk_active:
		options.sort_custom(func(a,b):
			var x=rubik_walk_rows.has(int(a.x));var y=rubik_walk_rows.has(int(b.x))
			if x!=y:return x
			return a.z<b.z)
	elif rubik_active:
		options.sort_custom(func(a,b):
			var x=is_rubik_route(int(a.x));var y=is_rubik_route(int(b.x))
			if x!=y:return x
			if x:
				var nx=int(rubik_spawn_visits.get(int(a.x),0));var ny=int(rubik_spawn_visits.get(int(b.x),0))
				if nx!=ny:return nx<ny
			return a.z<b.z)
	elif jump:options.sort_custom(func(a,b):return a.z<b.z)
	var budget=max_count if jump else 2
	for candidate in options:
		var route_index=int(candidate.x)
		if people and rubik_walk_rows.has(route_index):
			var same=false;var local_count=0
			for a in walkers:
				if a.walk_local:local_count+=1
				if a.route_index==route_index:same=true
			if same or local_count>=(3 if economy else 4):continue
		if not people and (car_zones.has(route_index) or is_rubik_route(route_index)):
			var same=0
			for a in vehicles:
				if a.route_index==route_index:same+=1
			if same>=2:continue
		if not people and is_rubik_route(route_index):
			var local_count=0
			for a in vehicles:
				if a.open_route:local_count+=1
			if local_count>=(4 if economy else 8):continue
		var route=routes[route_index]
		var offset=int(candidate.y)
		var spot=route[offset]
		if spot.distance_to(actor)<8 or spot.distance_to(parked)<6:continue
		var clear=true
		if external_bus!=null:
			if people and bus_contains(external_bus.pose,spot):clear=false
			elif not people:
				var forward=(route[mini(route.size()-1,offset+1)]-route[maxi(0,offset-1)]).normalized()
				if forward.length_squared()>.8 and bus_overlap(Transform3D(Basis.looking_at(forward),spot),external_bus.pose):clear=false
		for a in list:
			if a.root.position.distance_squared_to(spot)<(55 if people else 900):
				clear=false
				break
		if not clear:continue
		if people:spawn_person(route,offset,route_index)
		else:spawn_car(route,offset,route_index)
		budget-=1
		if list.size()>=max_count or budget<=0:break

# Conservative oriented footprints include the bumpers even on tight bends.
func overlaps(candidate:Transform3D,other:Transform3D)->bool:
	var d:=other.origin-candidate.origin
	if absf(d.y)>1.85 or d.length_squared()>36.:return false
	for axis in [candidate.basis.x,candidate.basis.z,other.basis.x,other.basis.z]:
		var radius=1.02*(absf(axis.dot(candidate.basis.x))+absf(axis.dot(other.basis.x)))
		radius+=2.49*(absf(axis.dot(candidate.basis.z))+absf(axis.dot(other.basis.z)))
		if absf(axis.dot(d))>=radius:return false
	return true

# Advisory only; conservative current vehicle footprints near the player's
# next straight metres. It intentionally does not adjust simulation.
func vehicle_ahead(pose:Transform3D)->bool:
	for a in vehicles:
		if a.root.position.distance_squared_to(pose.origin)>13.*13.:continue
		for offset in [2.,4.,6.]:
			var probe=pose;probe.origin-=pose.basis.z*offset
			if overlaps(probe,a.root.transform):return true
	if external_bus!=null:
		for offset in [2.,4.,6.]:
			var probe=pose;probe.origin-=pose.basis.z*offset
			if bus_overlap(probe,external_bus.pose):return true
	return false

# Use the actual oriented vehicle footprint, not a 5.2m circular
# exclusion zone which blocks both lanes even at safe lateral separation.
func route_pose(a,offset):
	var at=minf(a.at+offset,a.route.size()-2.) if a.open_route else a.at+offset
	var head=a.sample(at+1.34)
	var rear=a.sample(at-1.34)
	var direction=(head-rear).normalized()
	if direction.length_squared()<.8:direction=a.forward
	return Transform3D(Basis.looking_at(direction),(head+rear)*.5)

func car_obstacle_limit(a,pose):
	if a.root.position.distance_squared_to(pose.origin)>27.*27.:return INF
	for distance in range(0,23,2):
		if overlaps(route_pose(a,float(distance)),pose):
			return maxf(0.,(distance-2.)*1.1)
	return INF

# Predict oriented swept footprints along the actual routed bends. Sample
# the approach, not the current straight-line heading. Yield before entering
# an occupied crossing; the final overlap test remains authoritative.
func forecast(a):
	var path:Array[Transform3D]=[]
	var cap=INF
	if a.open_route and rubik_signal_enabled and rubik_signal_rows.has(a.route_index):
		var r=rubik_signal_rows[a.route_index]
		if r.controlled and not rubik_green(int(r.group)) and a.at<=float(r.commitAt):
			cap=maxf(0.,float(r.stopAt)-a.at)
	for i in CROSS_SAMPLES:
		# A vehicle held at a red cannot reserve fictitious future
		# positions through an occupied intersection.
		path.append(route_pose(a,minf(i*CROSS_STEP,cap)))
	return path

func predict_crossings():
	crossing_limits.clear()
	var forecasts={}
	for ai in vehicles.size():
		var a=vehicles[ai]
		for bi in range(ai+1,vehicles.size()):
			var b=vehicles[bi]
			if a.root.position.distance_squared_to(b.root.position)>32.*32. or absf(a.root.position.y-b.root.position.y)>2.6:continue
			if a.forward.dot(b.forward)>=.84:continue
			if not forecasts.has(a):forecasts[a]=forecast(a)
			if not forecasts.has(b):forecasts[b]=forecast(b)
			var pa:Array=forecasts[a]
			var pb:Array=forecasts[b]
			var first_a=CROSS_SAMPLES
			var first_b=CROSS_SAMPLES
			for i in CROSS_SAMPLES:
				for j in CROSS_SAMPLES:
					if overlaps(pa[i],pb[j]):
						first_a=mini(first_a,i)
						first_b=mini(first_b,j)
			if first_a==CROSS_SAMPLES:continue
			# Closest to the shared conflict gets priority. The unique
			# spawn order is a deterministic tie breaker, not a road law.
			var a_wins=first_a<first_b or (first_a==first_b and a.order<b.order)
			var yielding=b if a_wins else a
			var remaining=(first_b if a_wins else first_a)*CROSS_STEP
			var limit=maxf(0.,(remaining-2.5)*.8)
			crossing_limits[yielding]=minf(crossing_limits.get(yielding,INF),limit)

# Include an approaching *driven* player in the junction reservation.
# Current-pose collision checks remain authoritative; this anticipates
# an intersecting approach while the other vehicle still has room to brake.
# The time-window rule is a conservative game rule, not traffic law.
func predict_player_crossings(pose:Transform3D,player_speed:float,height_at:Callable=Callable()):
	if not is_finite(player_speed) or absf(player_speed)<1.6:return
	var speed_abs=absf(player_speed)
	var direction=-pose.basis.z*signf(player_speed)
	direction.y=0.;direction=direction.normalized()
	var player=[]
	var base_y=float(height_at.call(pose.origin)) if height_at.is_valid() else pose.origin.y
	var offset_y=pose.origin.y-base_y
	for j in CROSS_SAMPLES+1:
		var future=pose
		future.origin+=direction*j*CROSS_STEP
		if height_at.is_valid():
			var h=float(height_at.call(future.origin))
			if is_finite(h):future.origin.y=h+offset_y
		player.append(future)
	for a in vehicles:
		if Vector2(a.root.position.x-pose.origin.x,a.root.position.z-pose.origin.z).length_squared()>36.*36.:continue
		if a.forward.dot(direction)>.84:continue
		var path=forecast(a)
		var earliest=CROSS_SAMPLES
		for i in CROSS_SAMPLES:
			var npc_time=i*CROSS_STEP/maxf(3.,a.speed)
			for j in player.size():
				var player_time=j*CROSS_STEP/speed_abs
				if player_time>npc_time+.25 or npc_time-player_time>1.8:continue
				if overlaps(path[i],player[j]):earliest=mini(earliest,i)
		if earliest<CROSS_SAMPLES:
			var remaining=earliest*CROSS_STEP
			var limit=maxf(0.,(remaining-2.5)*.8)
			crossing_limits[a]=minf(crossing_limits.get(a,INF),limit)

# Exact game collision dimensions plus a 6 cm horizontal margin. Used
# only for very slow, flat-ground passing of a stationary player. Normal
# moving traffic still uses the conservative forecast envelopes above.
func precise_player_overlap(npc:Transform3D,player:Transform3D):
	var d=player.origin-npc.origin
	if absf(d.y)>1.85:return false
	var ax=Vector3(npc.basis.x.x,0,npc.basis.x.z).normalized()
	var az=Vector3(npc.basis.z.x,0,npc.basis.z.z).normalized()
	var bx=Vector3(player.basis.x.x,0,player.basis.x.z).normalized()
	var bz=Vector3(player.basis.z.x,0,player.basis.z.z).normalized()
	for axis in [ax,az,bx,bz]:
		var radius=.965*absf(axis.dot(ax))+2.16*absf(axis.dot(az))+.97*absf(axis.dot(bx))+2.32*absf(axis.dot(bz))
		if absf(axis.dot(d))>=radius:return false
	return true

func can_creep_past(a,pose:Transform3D):
	if a.speed>1.6 or absf(a.forward.y)>.06 or absf(pose.basis.z.y)>.06:return false
	if a.root.position.distance_squared_to(pose.origin)>12.*12.:return false
	# Require the complete next eight metres to be clear at half-metre
	# samples. The exact final pose is checked again on every physics step.
	# Never creep toward a truly occupied lane or around a steep hill.
	var requires_creep=false
	for j in 17:
		var p=route_pose(a,j*.5)
		if absf(p.basis.z.y)>.06 or precise_player_overlap(p,pose):return false
		if overlaps(p,pose):requires_creep=true
	return requires_creep

# 12m bus uses its own oriented dimensions; never treat it as a 4m car.
func bus_overlap(car:Transform3D,bus:Transform3D):
	var d=bus.origin-car.origin
	if absf(d.y)>3. or d.length_squared()>110.:return false
	for axis in [car.basis.x,car.basis.z,bus.basis.x,bus.basis.z]:
		var radius=1.02*absf(axis.dot(car.basis.x))+2.49*absf(axis.dot(car.basis.z))+1.41*absf(axis.dot(bus.basis.x))+6.22*absf(axis.dot(bus.basis.z))
		if absf(axis.dot(d))>=radius:return false
	return true

func bus_contains(pose:Transform3D,p:Vector3):
	var local=pose.affine_inverse()*p
	return absf(local.y)<3. and absf(local.x)<1.9 and absf(local.z)<6.65

func bus_obstacle_limit(a,bus:Transform3D):
	var d=a.root.position-bus.origin
	if Vector2(d.x,d.z).length_squared()>37.*37.:return INF
	for distance in range(0,27,2):
		if bus_overlap(route_pose(a,float(distance)),bus):return maxf(0.,(distance-3.)*.8)
	return INF

func bus_pose_occupied(pose:Transform3D,parked:Transform3D):
	if bus_overlap(parked,pose):return true
	for a in vehicles:
		if bus_overlap(a.root.transform,pose):return true
	for a in walkers:
		if bus_contains(pose,a.root.position):return true
	return false

# Bus uses current and upcoming oriented road-user poses. A stopped car
# physically in the projected sweep is always respected.
func bus_priority_limit(bus_path:Array,speed:float,parked:Transform3D):
	if bus_path.is_empty():return INF
	var limit=INF
	for j in bus_path.size():
		if bus_overlap(parked,bus_path[j]):limit=minf(limit,maxf(0.,(j*2.-3.)*.8))
		for a in walkers:
			if bus_contains(bus_path[j],a.root.position):limit=minf(limit,maxf(0.,(j*2.-3.)*.8))
	for a in vehicles:
		var d=a.root.position-bus_path[0].origin
		if Vector2(d.x,d.z).length_squared()>38.*38.:continue
		var npc=forecast(a) if a.speed>.5 else []
		for j in bus_path.size():
			if bus_overlap(a.root.transform,bus_path[j]):limit=minf(limit,maxf(0.,(j*2.-3.)*.8))
			for i in range(1,npc.size()):
				var nt=i*CROSS_STEP/maxf(2.,a.speed);var bt=j*2./maxf(3.,speed)
				if nt<=bt+.25 and bt-nt<=2.0 and bus_overlap(npc[i],bus_path[j]):limit=minf(limit,maxf(0.,(j*2.-3.)*.8))
	return limit

func predict_bus_crossings():
	if external_bus==null or external_bus.speed<1.2:return
	var path=external_bus.future
	for a in vehicles:
		var d=a.root.position-external_bus.pose.origin
		if Vector2(d.x,d.z).length_squared()>38.*38. or a.forward.dot(-external_bus.pose.basis.z)>.84:continue
		var npc=forecast(a)
		for i in npc.size():
			var nt=i*CROSS_STEP/maxf(3.,a.speed)
			for j in path.size():
				var bt=j*2./maxf(2.,external_bus.speed)
				if bt<=nt+.25 and nt-bt<=2.0 and bus_overlap(npc[i],path[j]):
					crossing_limits[a]=minf(crossing_limits.get(a,INF),maxf(0.,(i*CROSS_STEP-3.)*.8))

func rubik_green(group:int)->bool:
	return not rubik_signal_enabled or (rubik_signal_state==0 and rubik_signal_group==group)

func rubik_walk_green()->bool:
	return rubik_signal_enabled and rubik_signal_group==RUBIK_WALK_GROUP and rubik_signal_state==0

func rubik_walk_demand()->bool:
	for a in walkers:
		if a.walk_local and (a.walk_waiting or a.walk_crossing!=""):return true
	return false

func rubik_walk_clear()->bool:
	for a in walkers:
		if a.walk_local and a.walk_crossing!="":return false
	return true

func rubik_clear()->bool:
	for a in vehicles:
		if not a.open_route or not rubik_signal_rows.has(a.route_index):continue
		var r=rubik_signal_rows[a.route_index]
		if r.controlled and a.at>float(r.commitAt) and a.at<float(r.exitAt):return false
	return true

func rubik_player_crossing_clear(pose)->bool:
	if pose==null or Vector2(pose.origin.x,pose.origin.z).distance_to(RUBIK_CENTER)>60. or pose.origin.y<-20.:return true
	# A stationary or moving player actually occupying a zebra prevents
	# admitting a new pedestrian phase. Do not treat a nearby refuge as road.
	for idx in rubik_walk_rows:
		var r=rubik_walk_rows[idx]
		for c in r.crossings:
			for i in range(ceili(c.enter),floori(c.exit)+1):
				if car_person_overlap(pose,paths[idx][i]):return false
	return true

func update_rubik_signal(dt:float,player_pose=null):
	if rubik_signal_rows.is_empty() or not rubik_signal_enabled:return
	rubik_signal_elapsed+=dt
	if rubik_signal_group==RUBIK_WALK_GROUP:
		# No admission during clearance; walkers already committed retain
		# their protected exit. Lower tunnel routes are never signal gated.
		if rubik_signal_state==0 and rubik_signal_elapsed>=RUBIK_WALK_ADMISSION:
			rubik_signal_state=2;rubik_signal_elapsed=0.
		elif rubik_signal_state==2 and rubik_signal_elapsed>=RUBIK_WALK_CLEARANCE:
			if rubik_walk_clear() and rubik_clear():
				rubik_signal_group=0;rubik_signal_state=0;rubik_signal_elapsed=0.;rubik_signal_phase_changes+=1
			else:rubik_signal_clearance_ticks+=1
	elif rubik_signal_state==0 and rubik_signal_elapsed>=18.:
		rubik_signal_state=1;rubik_signal_elapsed=0.
	elif rubik_signal_state==1 and rubik_signal_elapsed>=3.:
		rubik_signal_state=2;rubik_signal_elapsed=0.
	elif rubik_signal_state==2 and rubik_signal_elapsed>=3.:
		if rubik_clear() and rubik_walk_clear():
			if rubik_signal_group==3 and rubik_walk_enabled and rubik_walk_demand():
				if not rubik_player_crossing_clear(player_pose):
					rubik_signal_clearance_ticks+=1
					return
				rubik_signal_group=RUBIK_WALK_GROUP;rubik_walk_phase_count+=1
			else:rubik_signal_group=(rubik_signal_group+1)%4
			rubik_signal_phase_changes+=1
			rubik_signal_state=0;rubik_signal_elapsed=0.
		else:rubik_signal_clearance_ticks+=1
	if is_instance_valid(rubik_signal_visual):rubik_signal_visual.set_game_state(rubik_signal_group,rubik_signal_state)

# The documented legacy turn crosses the northbound approach. Check
# real same-level outgoing poses in the approach corridor before a new
# turn commits; once committed permit the turn to clear normally.
func north_outbound_approaching(pose:Transform3D)->bool:
	var p=pose.origin
	if absf(p.y+13.5)>3.5:return false
	var d=Vector2(p.x-507.,p.z-212.)
	var forward=Vector2(-pose.basis.z.x,-pose.basis.z.z).normalized()
	var exit_dir=Vector2(-.43,-.902)
	return forward.dot(exit_dir)>.55 and d.dot(exit_dir)>-38. and d.dot(exit_dir)<7. and absf(d.dot(Vector2(exit_dir.y,-exit_dir.x)))<5.5

func north_turn_should_yield(a,player_pose)->bool:
	if a.route_index!=NORTH_TURN_ROUTE or a.at<NORTH_TURN_STOP-25. or a.at>NORTH_TURN_COMMIT:return false
	if player_pose!=null and north_outbound_approaching(player_pose):return true
	for b in vehicles:
		if b!=a and north_outbound_approaching(b.root.transform):return true
	return false

# Read node positions once per physics step. Cars advance in order, so
# publish each committed position immediately to the next driver.
var car_positions:=PackedVector3Array()
var pedestrian_positions:=PackedVector3Array()
var crossing_positions:=PackedVector3Array()
func snapshot_positions():
	car_positions.resize(vehicles.size())
	for i in vehicles.size():
		var car:Agent=vehicles[i]
		car_positions[i]=car.root.position
	pedestrian_positions.resize(walkers.size())
	crossing_positions.clear()
	for i in walkers.size():
		var walker:Agent=walkers[i]
		pedestrian_positions[i]=walker.root.position
		if walker.walk_local:crossing_positions.append(pedestrian_positions[i])

func move_car(a:Agent,dt:float,actor:Vector3,parked:Vector3,train:Vector3,parked_pose=null,player_speed=0.,slot:int=-1):
	# Exact overlapping legacy samples permit a continuous route-index
	# handoff; transform and velocity stay unchanged on the switching tick.
	if a.open_route and rubik_handoffs.has(a.route_index):
		var h=rubik_handoffs[a.route_index]
		if a.at>=float(h.openAt):
			a.route_index=int(h.legacyRoute);a.route=lanes[a.route_index]
			a.at=float(h.legacyAt)+a.at-float(h.openAt)
			a.open_route=false;a.finished=false;rubik_handoff_count+=1
	if slot<0:snapshot_positions() # isolated updates outside tick()
	var pos:=a.root.position
	var dir:=a.forward
	var limit=minf(a.cruise,crossing_limits.get(a,INF))
	var signal_stop=INF;var signal_row=null
	if north_turn_should_yield(a,parked_pose):
		signal_stop=NORTH_TURN_STOP
		limit=minf(limit,maxf(0.,(signal_stop-a.at)*.85))
		north_turn_yields+=1
	if a.open_route and rubik_signal_enabled and rubik_signal_rows.has(a.route_index):
		signal_row=rubik_signal_rows[a.route_index]
		if signal_row.controlled and not rubik_green(int(signal_row.group)) and a.at<=float(signal_row.commitAt):
			signal_stop=float(signal_row.stopAt)
			limit=minf(limit,maxf(0.,(signal_stop-a.at)*.85))
			if signal_stop-a.at<1. and a.speed<.5:rubik_signal_wait_ticks+=1
	if a.open_route:
		# Endpoints never wrap. If followed all the way to an endpoint,
		# the car stops and remains until the normal distance pool removes it.
		var remainder=maxf(0.,a.route.size()-2.-a.at)
		limit=minf(limit,remainder*.85)
		if remainder<.12:
			a.speed=0.;a.finished=true;return
	var bend=(a.sample(a.at+8.)-a.sample(a.at+3.)).normalized()
	limit*=lerpf(.34,1.,smoothstep(.42,.996,dir.dot(bend)))
	var player_in_car=parked_pose!=null and actor.distance_squared_to(parked)<.04
	var creep=false
	if parked_pose!=null:
		var player_limit=car_obstacle_limit(a,parked_pose)
		if absf(player_speed)<.4 and can_creep_past(a,parked_pose):
			creep=true
			player_limit=1.2
		limit=minf(limit,player_limit)
	if external_bus!=null:limit=minf(limit,bus_obstacle_limit(a,external_bus.pose))
	var points=[train]
	if parked_pose==null:points.append(parked)
	if not player_in_car:points.append(actor)
	for point in points:
		var delta=point-pos
		if absf(delta.y)>2.6:continue
		var along=delta.dot(dir)
		if along>0 and along<23 and absf(delta.dot(a.root.basis.x))<2.32:
			limit=minf(limit,maxf(0,(along-5.7)*1.12))
	for i in car_positions.size():
		var delta:=car_positions[i]-pos
		if delta.length_squared()>484:continue
		var b:Agent=vehicles[i]
		if b==a:continue
		var along:=dir.dot(delta)
		if along<0:continue
		var cross=absf(delta.dot(a.root.basis.x))
		# Following is only for traffic moving in the same direction.
		# Opposing turning traffic uses actual swept conflict reservation,
		# not mutual "follow the stopped oncoming car" limits.
		if b.forward.dot(dir)>=.84 and cross<2.14:
			limit=minf(limit,maxf(0,(along-5.25)*1.24))
	for walker_pos:Vector3 in pedestrian_positions:
		var delta:=walker_pos-pos
		if delta.length_squared()<144 and delta.dot(dir)>0 and absf(delta.dot(a.root.basis.x))<1.38:
			limit=minf(limit,maxf(0,(delta.dot(dir)-3.4)*1.1))
	var slowing=limit<a.speed-.3 or limit<.6
	if slowing!=a.brake:
		a.brake=slowing
		a.view.material_override.set_shader_parameter("brakes",1. if slowing else 0.)
	a.speed=move_toward(a.speed,limit,dt*(7.6 if slowing else 2.45))
	var next=minf(a.at+dt*a.speed,a.route.size()-2.) if a.open_route else fposmod(a.at+dt*a.speed,a.route.size())
	# Stop the center before the actual painted bar. A vehicle committed
	# during a green remains free to leave the conflict area.
	if is_finite(signal_stop):
		next=minf(next,maxf(a.at,signal_stop))
		if next>=signal_stop-.01:a.speed=0.
	var signal_crossing=signal_row!=null and signal_row.controlled and a.at<=float(signal_row.commitAt) and next>float(signal_row.commitAt)
	var head=a.sample(next+1.34)
	var rear=a.sample(next-1.34)
	var heading=(head-rear).normalized()
	var target:=Transform3D(Basis.looking_at(heading),(head+rear)*.5)
	var stop=(precise_player_overlap(target,parked_pose) if creep else overlaps(target,parked_pose)) if parked_pose!=null else target.origin.distance_squared_to(parked)<27.
	if not player_in_car and target.origin.distance_squared_to(actor)<8.:stop=true
	if external_bus!=null and bus_overlap(target,external_bus.pose):stop=true
	for crossing_pos:Vector3 in crossing_positions:
		if target.origin.distance_squared_to(crossing_pos)<18. and car_person_overlap(target,crossing_pos):stop=true
	for i in car_positions.size():
		if target.origin.distance_squared_to(car_positions[i])>=36.:continue
		var b:Agent=vehicles[i]
		if b!=a and overlaps(target,b.root.transform):
			stop=true
			break
	if stop:
		a.speed=0.
		a.brake=true
		a.view.material_override.set_shader_parameter("brakes",1.)
	else:
		if signal_crossing:
			if rubik_green(int(signal_row.group)):rubik_signal_entries[int(signal_row.group)]+=1
			else:rubik_signal_violations+=1
		a.forward=heading
		a.at=next
		a.root.transform=target
		if slot>=0:car_positions[slot]=target.origin
	var near=pos.distance_squared_to(focus)<(32.*32. if a.near else 24.*24.)
	if near!=a.near:
		a.near=near
		a.view.mesh=fleet[a.variant][int(near)]

# Conservative physical footprint of a vehicle and a local pedestrian
# capsule, on the same road level. A crossing phase alone is not permission
# to walk through a parked or non-compliant vehicle.
func car_person_overlap(pose:Transform3D,p:Vector3)->bool:
	var local=pose.affine_inverse()*p
	return absf(local.y)<1.65 and absf(local.x)<1.20 and absf(local.z)<2.48

func walk_blocked(a,p:Vector3,actor:Vector3,parked:Vector3,parked_pose)->bool:
	if p.distance_squared_to(actor)<.65: return true
	if parked_pose!=null:
		if car_person_overlap(parked_pose,p):return true
	elif p.distance_squared_to(parked)<2.5:return true
	if external_bus!=null and bus_contains(external_bus.pose,p):return true
	for car in vehicles:
		if p.distance_squared_to(car.root.position)<18. and car_person_overlap(car.root.transform,p):return true
	return false

# Advance a metric distance along the actual shifted polyline, even
# through bends where the individual interval is not exactly 0.5 m.
func walk_distance_index(a,distance:float)->float:
	var at:float=a.at
	while distance>.000001:
		var vertex=mini(floori(at)+1,a.route.size()-1) if a.direction>0 else maxi(ceili(at)-1,0)
		if absf(at-vertex)<.000001:return float(vertex)
		var gap=a.sample(at).distance_to(a.route[vertex])
		if gap>distance:return lerpf(at,float(vertex),distance/gap)
		at=float(vertex);distance-=gap
	return at

func advance_rubik_walk(a,dt,actor,parked,parked_pose)->bool:
	var old:float=a.at
	var next=walk_distance_index(a,a.cruise*dt)
	var row=rubik_walk_rows[a.route_index]
	var entering="";var exiting=false
	a.walk_waiting=false
	for c in row.crossings:
		var start=float(c.stopForward) if a.direction>0 else float(c.stopReverse)
		var end=float(c.stopReverse) if a.direction>0 else float(c.stopForward)
		if a.walk_crossing==String(c.id):
			if (next-end)*a.direction>=0.:exiting=true
			break
		if (old-start)*a.direction<=.00001 and (next-start)*a.direction>0.:
			if not rubik_walk_green():
				next=start;a.walk_waiting=true;rubik_walk_wait_ticks+=1
			else:entering=String(c.id)
			break
	if a.wait>0.:
		a.wait-=dt
		return false
	# On a crossing yield to an actual vehicle footprint; do not make a
	# committed walker wait merely because the player walks alongside it.
	if walk_blocked(a,a.sample(next),actor if a.walk_crossing=="" else Vector3.INF,parked,parked_pose):return false
	if entering!="":
		if not rubik_walk_green():rubik_walk_violations+=1
		a.walk_crossing=entering
		rubik_walk_entries[entering]=int(rubik_walk_entries.get(entering,0))+1
	if exiting:
		rubik_walk_exits[a.walk_crossing]=int(rubik_walk_exits.get(a.walk_crossing,0))+1
		a.walk_crossing=""
	a.at=next
	if a.at<=0. or a.at>=a.route.size()-1.:
		a.direction*=-1;a.wait=rng.randf_range(.8,2.4)
	return absf(a.at-old)>.0001

func move_person(a:Agent,dt:float,actor:Vector3,parked:Vector3,parked_pose=null):
	var p=a.root.position
	var blocked=p.distance_squared_to(actor)<1.9 or p.distance_squared_to(parked)<6.6
	if external_bus!=null and bus_contains(external_bus.pose,a.sample(clampf(a.at+a.direction*a.cruise*dt,0.,a.route.size()-1.))):blocked=true
	var local_moving=false
	if a.walk_local:
		local_moving=advance_rubik_walk(a,dt,actor,parked,parked_pose)
	elif a.wait>0:a.wait-=dt
	elif not blocked:
		a.at+=a.direction*a.cruise*dt
		if a.at<=0 or a.at>=a.route.size()-1:
			a.at=clampf(a.at,0,a.route.size()-1.)
			a.direction*= -1
			a.wait=rng.randf_range(.8,2.4)
	var destination:=a.sample(a.at)
	var dir:=a.sample(clampf(a.at+a.direction*.85/a.step_m,0,a.route.size()-1.))-destination
	if dir.length_squared()>.01:a.root.rotation.y=lerp_angle(a.root.rotation.y,atan2(dir.x,dir.z),minf(1,dt*6.))
	a.root.position=destination
	var moving=local_moving if a.walk_local else (not blocked and a.wait<=0)
	a.phase+=dt*(a.cruise/1.53 if moving else .4)
	if elapsed>=a.next_pose:
		civilians.pose(a.root,a.variant,a.phase,moving)
		a.next_pose=elapsed+(.032 if p.distance_squared_to(focus)<400 else .083)

# Opt-in test drive without NPC cars/walkers. The player's car, train
# and pilot bus are separate actual systems and are not disabled.
func set_sparse_traffic(value:bool):
	if sparse_traffic==value:return
	sparse_traffic=value
	refresh=0.
	crossing_refresh=0.

func set_population_enabled(value:bool):
	if population_enabled==value:return
	population_enabled=value
	if not value:
		for a in vehicles:
			if is_instance_valid(a.root):
				remove_child(a.root);pool.append(a)
		for a in walkers:
			if is_instance_valid(a.root):a.root.queue_free()
		vehicles.clear();walkers.clear();crossing_limits.clear()
	else:
		anchor=Vector3.INF;refresh=0.;crossing_refresh=0.

func tick(dt,point,actor,parked,train,night,low,parked_pose=null,player_speed=0.,height_at:Callable=Callable(),bus_data=null):
	focus=point
	external_bus=bus_data
	update_rubik_signal(dt,parked_pose)
	if not population_enabled:return
	elapsed+=dt
	var jump=anchor.distance_squared_to(focus)>65*65
	refresh-=dt
	if jump or refresh<=0 or low!=economy:
		economy=low
		anchor=focus
		refresh=.47
		populate(false,jump,actor,parked)
		populate(true,jump,actor,parked)
	if absf(day-night)>.01:
		day=night
		for a in vehicles:a.view.material_override.set_shader_parameter("lamps",night)
	crossing_refresh-=dt
	if crossing_refresh<=0 or jump:
		crossing_refresh=.12
		predict_crossings()
		if parked_pose!=null:predict_player_crossings(parked_pose,player_speed,height_at)
		predict_bus_crossings()
	snapshot_positions()
	for i in vehicles.size():move_car(vehicles[i],dt,actor,parked,train,parked_pose,player_speed,i)
	for a in walkers:move_person(a,dt,actor,parked,parked_pose)

func _exit_tree():
	for a in pool:a.root.free()
	pool.clear()
