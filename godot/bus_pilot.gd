extends Node3D
# Deliberately limited passenger pilots, not full archived lines.
const EXPECTED_SHA="0296cf24ef3163ad0aa107f6eeea21fe9b3e96d2bbe2b1b6fbd135ac0b5698b3"
const EXTRA_KEY="310_anenska"
const EXTRA_SHA="768b7a2b99d023243bb5a9bde89a4461ba39c2ffa53f31c303b8d3f067cbf73f"
const RETURN_SHA="9b02b5c1d363c29dd418858fab4dfdafc743d979e732f04f9b115be86ce05d38"
const FIRST=7400
const LAST=7899
const LINE="309"
const START_NAME="Frýdlantská"
const END_NAME="Ostravská"
var valid=false
var active=false
var riding=false
var arrived=false
var distance=0.
var speed=0.
var dwell=0.
var blocked=false
var route=PackedVector3Array()
var route_options={}
var current_line=LINE
var current_from=START_NAME
var current_to=END_NAME
var active_first=FIRST
var active_last=LAST
var model_line=""
var body:AnimatableBody3D
var model:Node3D
var envelope:BoxShape3D
var upper:BoxShape3D
var elapsed=0.
var last_obstacle=""
var limit_refresh=0.
var cached_limit=INF
var door_open=0.
var door_closing=false
var inside_view=false

func load_leg(game,key:String,expected_sha:String,first:int,last:int,from:String,to:String):
	var doc=JSON.parse_string(FileAccess.get_file_as_string("res://world/bus"+key+"_pilot.json"))
	var bytes=FileAccess.get_file_as_bytes("res://world/bus"+key+"_pilot.fm")
	if not doc is Dictionary or doc.schema!=1 or game.south.digest(bytes)!=expected_sha or doc.pilotSHA256!=expected_sha or doc.line!=key or doc.first!=first or doc.last!=last or doc.buffer!=3:return {}
	var file=FileAccess.open("res://world/bus"+key+"_pilot.fm",FileAccess.READ)
	var n=file.get_32()
	if n!=last-first+7 or n!=int(doc.samples):return {}
	var coords=file.get_buffer(n*8).to_float32_array();var points=PackedVector3Array()
	for i in n:
		var p=Vector3(coords[i*2],0,coords[i*2+1]);p.y=game.surface_height(p)
		if not p.is_finite() or not game.playable(p):return {}
		points.append(p)
	return {"points":points,"first":first,"last":last,"from":from,"to":to}

func initialize(game):
	if valid:return true
	var outbound=load_leg(game,LINE,EXPECTED_SHA,FIRST,LAST,START_NAME,END_NAME)
	if outbound.is_empty():return false
	route_options[LINE]=outbound
	var inbound=load_leg(game,"310",RETURN_SHA,501,1001,"Ostravská","Frýdlantská")
	if not inbound.is_empty():route_options["310"]=inbound
	var extra=load_leg(game,EXTRA_KEY,EXTRA_SHA,7602,8139,"Krytý bazén","Anenská")
	if not extra.is_empty():route_options[EXTRA_KEY]=extra
	route=outbound.points
	envelope=BoxShape3D.new();envelope.size=Vector3(2.55,2.5,12.)
	upper=BoxShape3D.new();upper.size=Vector3(2.70,2.50,12.13)
	valid=true;return true

func line_number()->String:return "310" if current_line==EXTRA_KEY else current_line

func route_length():return active_last-active_first

func preview_points(key:String):
	var result=PackedVector3Array()
	if not route_options.has(key):return result
	var points=route_options[key].points
	for i in range(3,points.size()-3,4):result.append(points[i])
	result.append(points[points.size()-4]);return result

func point(s:float):
	var at=clampf(s+3.,0.,route.size()-1.001)
	return route[int(at)].lerp(route[int(at)+1],fposmod(at,1.))

func pose_at(s:float):
	var p=point(s);var forward=(point(s+3.)-point(s-3.)).normalized()
	return Transform3D(Basis.looking_at(forward),p)

func activate(game,key=LINE):
	if not valid or active or not route_options.has(key):return false
	var choice=route_options[key]
	current_line=key;current_from=choice.from;current_to=choice.to;active_first=choice.first;active_last=choice.last;route=choice.points
	if body==null:
		body=AnimatableBody3D.new();body.name="PilotBus";body.sync_to_physics=false;body.collision_mask=0;body.collision_layer=0
		var shape=CollisionShape3D.new();shape.shape=envelope;shape.position.y=1.58;body.add_child(shape)
		add_child(body)
	if not is_instance_valid(model) or model_line!=key:
		if is_instance_valid(model):body.remove_child(model);model.queue_free()
		model=preload("res://bus_model.gd").new();body.add_child(model);model.initialize(line_number(),Color("3a9a46"),current_to,true);model_line=key
	var initial=pose_at(0.)
	game.prioritize(initial.origin)
	if shape_blocked(game,initial) or (game.life.has_method("bus_pose_occupied") and game.life.bus_pose_occupied(initial,game.car.transform)):
		body.hide();body.collision_layer=0;last_obstacle="nástupní místo obsazeno";return false
	active=true;riding=true;arrived=false;distance=0.;speed=0.;dwell=4.;elapsed=0.;blocked=false;last_obstacle="";limit_refresh=0.;cached_limit=INF;door_open=1.;door_closing=false;inside_view=false
	model.set_doors(1.)
	body.show();body.collision_layer=2;body.transform=pose_at(0.)
	game.prioritize(body.position)
	return true

func deactivate():
	active=false;riding=false;arrived=false;distance=0.;speed=0.;dwell=0.;blocked=false;door_open=0.;inside_view=false
	if is_instance_valid(model):model.set_doors(0.)
	if is_instance_valid(body):body.hide();body.collision_layer=0

func future():
	var out=[]
	if not active:return out
	for i in 10:out.append(pose_at(minf(route_length(),distance+i*2.)))
	return out

func traffic_data():
	if not active:return null
	return {"pose":body.transform,"future":future(),"speed":speed}

func can_leave():return riding and (arrived or dwell>0.) and speed<.1 and door_open>.9

func can_board(p:Vector3):
	if not active or riding or arrived or dwell<=0. or speed>.1 or door_open<.9:return false
	var local=body.to_local(p)
	if absf(local.y)>1.5 or local.x<1.4 or local.x>4.:return false
	for z in [-5.15,.2,3.75]:
		if absf(local.z-z)<1.8:return true
	return false

func shape_blocked(game,pose:Transform3D):
	var query=PhysicsShapeQueryParameters3D.new();query.shape=upper;query.transform=pose.translated_local(Vector3(0,1.58,0));query.collision_mask=1
	var hits=game.get_world_3d().direct_space_state.intersect_shape(query,4)
	if not hits.is_empty():last_obstacle=str(hits[0].collider.name);return true
	return false

# Actual movement along the previously verified source leg, no teleport.
func tick(game,dt:float):
	if not active:return
	elapsed+=dt
	if not riding and game.player.position.distance_to(body.position)>100.:deactivate();return
	if arrived:
		speed=0.
		door_open=move_toward(door_open,1.,dt/0.65);model.set_doors(door_open)
		if not riding and game.player.position.distance_to(body.position)>100.:deactivate()
		return
	if dwell>0.:
		dwell=maxf(0.,dwell-dt);speed=0.
		if dwell<=.65:
			if not door_closing:
				door_closing=true
				game.city_sound.effect("bus_door","bus_fx",body.position,.30)
			door_open=clampf(dwell/.65,0.,1.);model.set_doors(door_open)
		return
	var remaining=float(route_length())-distance
	var target=minf(9.5,sqrt(maxf(0.,2.8*remaining)))
	var a=pose_at(distance)
	var b=pose_at(minf(route_length(),distance+10.))
	target*=lerpf(.48,1.,smoothstep(.72,.995,a.basis.z.dot(b.basis.z)))
	# Service buses do not force passage through other road users.
	if game.life.has_method("bus_priority_limit"):
		limit_refresh-=dt
		if limit_refresh<=0.:
			limit_refresh=.12
			cached_limit=game.life.bus_priority_limit(future(),speed,game.car.transform)
		target=minf(target,cached_limit)
	var next_speed=move_toward(speed,target,dt*(3.8 if target<speed else .85))
	var next=minf(route_length(),distance+next_speed*dt)
	var next_pose=pose_at(next)
	blocked=shape_blocked(game,next_pose)
	if game.life.has_method("bus_pose_occupied") and game.life.bus_pose_occupied(next_pose,game.car.transform):blocked=true;last_obstacle="provoz"
	if blocked:
		speed=0.;return
	distance=next;speed=next_speed;body.transform=next_pose;last_obstacle=""
	if remaining<.035 or distance>=route_length()-.025:
		distance=route_length();body.transform=pose_at(distance);speed=0.;arrived=true;dwell=25.

func release_point(game):
	if not can_leave():return null
	for z in [-3.6,.2,3.75]:
		for x in [2.4,2.9,3.4]:
			var p=body.to_global(Vector3(x,0,z))
			if not game.playable(p):continue
			p=game.on_floor(p)
			var q=PhysicsShapeQueryParameters3D.new();q.shape=game.player.get_child(0).shape;q.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*.89);q.collision_mask=3
			if game.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():return p
	return null
