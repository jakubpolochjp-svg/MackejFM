extends RefCounted
# Used only by the automated test driver. The player's steering/brake
# controls in the actual game remain unchanged.
func crossing_limit(life,route:PackedVector3Array,progress:int,car:Transform3D,speed:float,height_at:Callable):
	if route.size()<progress+3:return INF
	var near=[]
	for a in life.vehicles:
		var d=a.root.position-car.origin
		if Vector2(d.x,d.z).length_squared()>38.*38.:continue
		if a.forward.dot(-car.basis.z)>.84:continue
		near.append(a)
	if near.is_empty():return INF
	var base=height_at.call(car.origin)
	var offset=car.origin.y-base
	var player=[car]
	for j in range(1,13):
		var at=mini(progress+j*2,route.size()-1)
		var p=route[at]
		var v=route[mini(at+2,route.size()-1)]-route[maxi(0,at-2)]
		if v.length_squared()<.01:break
		p.y=height_at.call(p)+offset
		player.append(Transform3D(Basis.looking_at(v.normalized()),p))
	var limit=INF
	for a in near:
		var first=player.size()
		for j in player.size():
			if life.overlaps(player[j],a.root.transform):first=mini(first,j)
		var npc=life.forecast(a)
		for j in player.size():
			var t_player=j*2./maxf(4.,speed)
			for i in range(1,npc.size()):
				var t_npc=i*life.CROSS_STEP/maxf(2.,a.speed)
				# Compare the arrival windows; the actual current vehicle
				# pose was already checked even if it is stationary.
				if t_npc>t_player+.25 or t_player-t_npc>2.2:continue
				if life.overlaps(player[j],npc[i]):first=mini(first,j)
		if first<player.size():
			# Brake well before the shared space, leaving the other vehicle
			# room to finish its turn. The test driver still uses real motion.
			var room=maxf(0.,first*2.-3.2)
			limit=minf(limit,minf(sqrt(2.*4.5*room),1.3*room))
	return limit
