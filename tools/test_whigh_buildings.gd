extends SceneTree
# Test full city load, exact source geometry, real roof and wall raycasts,
# bounded collider streaming and release. No GPU or Windows FPS inference.
func _init():call_deferred("run")
func run():
	var game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	game.busy=true
	assert(game.whigh_ready and game.whigh_buildings_ready)
	var b=game.whigh_buildings
	assert(b.records.size()+b.held.size()==648)
	assert(b.records.size()>610 and b.views.size()<=64)
	var max_live=0
	var roof_hits=0
	var wall_hits=0
	var shared_perimeters=[]
	var max_roof_error=0.
	var errors={}
	var ids={}
	for key in b.groups:
		var list=b.groups[key]
		var point=game.whigh.rect.position+Vector2(key)*game.whigh.SIZE+game.whigh.SIZE*.5-game.whigh.SOURCE_ORIGIN
		game.prioritize(Vector3(point.x,0,point.y))
		await physics_frame
		max_live=maxi(max_live,b.resident.size())
		assert(b.resident.has(key))
		var space=game.get_world_3d().direct_space_state
		for r in list:
			assert(not ids.has(r.id));ids[r.id]=true
			var tri=r.tri
			var poly=r.poly
			# Test actual roof on guaranteed triangle interior, not potentially
			# outside concave polygon centroid.
			var p=(poly[tri[0]]+poly[tri[1]]+poly[tri[2]])/3.
			var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,r.roof+2.,p.y),Vector3(p.x,r.roof-.2,p.y),1)
			var hit=space.intersect_ray(q)
			if hit.is_empty() or hit.collider!=b.resident[key]:
				errors[r.id]="roof missing"
				continue
			roof_hits+=1
			max_roof_error=maxf(max_roof_error,absf(hit.position.y-r.roof))
			# Some legal buildings share a wall with a taller neighbour.
			# Verify at least one exposed exterior edge, not the arbitrary
			# first vertex, whose outward ray may begin in that neighbour.
			var found_wall=false
			for i in poly.size():
				var a=poly[i];var c=poly[(i+1)%poly.size()]
				var edge=c-a
				if edge.length()<.8:continue
				var mid=(a+c)*.5
				var normal=Vector2(edge.y,-edge.x).normalized()
				var y=r.roof-.35
				var start=mid+normal*.35
				var end=mid-normal*.35
				var covered=false
				for other in b.records.values():
					if other.id!=r.id and other.roof>=y and Geometry2D.is_point_in_polygon(start,other.poly):covered=true;break
				if covered:continue
				var wall=space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(start.x,y,start.y),Vector3(end.x,y,end.y),1))
				if not wall.is_empty() and wall.collider==b.resident[key]:
					found_wall=true;break
			if not found_wall:
				# A connecting volume can have all perimeter segments shared
				# with the adjacent higher masses. Prove coverage instead of
				# claiming an exterior-wall hit that cannot exist.
				var enclosed=true
				for i in poly.size():
					var a=poly[i];var c=poly[(i+1)%poly.size()]
					var edge=c-a
					if edge.length()<.05:continue
					var normal=Vector2(edge.y,-edge.x).normalized()
					for portion in [.2,.5,.8]:
						var probe=a.lerp(c,portion)+normal*.045
						var covered=false
						for other in b.records.values():
							if other.id!=r.id and other.roof>=r.roof-.4 and Geometry2D.is_point_in_polygon(probe,other.poly):
								covered=true;break
						if not covered:
							enclosed=false
							print("uncovered perimeter ",r.id," ",probe)
				if enclosed:shared_perimeters.append(r.id)
				else:errors[r.id]="no exposed wall ray found"
			else:wall_hits+=1
	assert(errors.is_empty(),str(errors))
	assert(max_live<=9 and roof_hits==b.records.size() and wall_hits+shared_perimeters.size()==roof_hits and max_roof_error<.005)
	# Optional proof data from the same validated runtime records.
	if OS.get_environment("WHIGH_BUILDING_TRACE")!="":
		var rows=[]
		for r in b.records.values():
			var points=[]
			for p in r.poly:points.append([p.x,p.y])
			rows.append({"id":r.id,"points":points,"height":r.height,"low":r.low,"roof":r.roof,"grade":r.grade})
		var out=FileAccess.open(OS.get_environment("WHIGH_BUILDING_TRACE"),FileAccess.WRITE)
		out.store_string(JSON.stringify({"rows":rows,"held":b.held,"triangles":b.total_triangles,"roofHits":roof_hits,"wallHits":wall_hits,"sharedPerimeters":shared_perimeters}));out.close()
	game.reset()
	assert(b.resident.is_empty())
	# M -> L uses the same actual map event as a player. Destination is
	# a sample on the public mapped residential row 164311570.
	game.busy=false
	game.district.show()
	var event=InputEventKey.new()
	event.physical_keycode=KEY_L
	event.pressed=true
	game._unhandled_input(event)
	game.busy=true
	assert(game.driving and not game.district.visible)
	var start=game.car.position
	for i in 90:
		game.stream(game.car.position)
		game.motion(1./60.,1.,0.,false,false)
		await physics_frame
	assert(game.car.position.distance_to(start)>2. and game.car.is_on_floor())
	# Walk into a genuine exterior wall. Pick a clear, level outside point
	# using only current map geometry; check the actor never enters.
	var chosen={}
	var outside=Vector2.ZERO
	var toward=Vector2.ZERO
	for r in b.records.values():
		if not chosen.is_empty():break
		for i in r.poly.size():
			var a=r.poly[i]
			var c=r.poly[(i+1)%r.poly.size()]
			if a.distance_to(c)<5.:continue
			var edge=c-a
			var normal=Vector2(edge.y,-edge.x).normalized()
			var mid=(a+c)*.5
			var p=mid+normal*3.
			if not game.whigh.contains(p,8.):continue
			var h=game.whigh.sample_height(p)
			var m=game.whigh.sample_height(mid)
			if absf(h-m)>.5 or game.wet_at(Vector3(p.x,h,p.y)):continue
			var occupied=false
			for q in b.records.values():
				if q.id==r.id:continue
				if Geometry2D.is_point_in_polygon(p,q.poly) or Geometry2D.is_point_in_polygon(mid+normal,q.poly):
					occupied=true;break
			if occupied:continue
			chosen=r
			outside=p
			toward=-normal
			break
	assert(not chosen.is_empty())
	game.reset()
	game.player.position=game.on_floor(Vector3(outside.x,0,outside.y))
	game.heading=atan2(-toward.x,-toward.y)
	game.prioritize(game.player.position)
	var started=game.player.position
	var wall_frames=0
	for i in 180:
		game.stream(game.player.position)
		game.motion(1./60.,1.,0.,false,false)
		await physics_frame
		assert(not Geometry2D.is_point_in_polygon(Vector2(game.player.position.x,game.player.position.z),chosen.poly))
		if game.player.is_on_wall():wall_frames+=1
	assert(wall_frames>0 and game.player.position.distance_to(started)>1.)
	print("PASS player stopped by mapped exterior wall, contact frames ",wall_frames)
	game.reset()
	# Same test with the normal car shell and real drive controls. Keep the
	# upper body collision present when the lower shell is bevelled.
	game.car.position=game.on_floor(Vector3(outside.x,0,outside.y))
	game.car.rotation.y=atan2(-toward.x,-toward.y)
	game.prioritize(game.car.position)
	game.player.position=game.car.position+game.car.basis.x*2
	game.interact()
	assert(game.driving)
	var car_start=game.car.position
	var car_wall_frames=0
	for i in 180:
		game.stream(game.car.position)
		game.motion(1./60.,1.,0.,false,false)
		await physics_frame
		assert(not Geometry2D.is_point_in_polygon(Vector2(game.car.position.x,game.car.position.z),chosen.poly))
		if game.car.is_on_wall():car_wall_frames+=1
	assert(car_wall_frames>0 and game.car.position.distance_to(car_start)>.2)
	print("PASS car blocked by mapped exterior wall, contact frames ",car_wall_frames)
	game.reset()
	assert(b.resident.is_empty())
	var inner_count=0
	for id in b.records:
		if id.begins_with("BU."):inner_count+=1
	print("PASS whigh source footprints ",b.records.size()," inner BU ",inner_count," held ",b.held," groups ",b.groups.size()," triangles ",b.total_triangles," roof rays ",roof_hits," wall rays ",wall_hits," shared perimeters ",shared_perimeters," max roof error ",max_roof_error," peak collider groups ",max_live)
	quit()
