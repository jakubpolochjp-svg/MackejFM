extends RefCounted
# Game-only contextual driving hint; does not drive, reposition or remove
# either the player or NPCs and does not claim to resolve a traffic jam.
var waited=0.
func reset():waited=0.
func observe(dt:float,driving:bool,throttle:float,braking:bool,speed:float,near_vehicle:bool)->bool:
	if not is_finite(dt) or dt<=0.:return false
	if driving and throttle>.35 and not braking and is_finite(speed) and absf(speed)<.8 and near_vehicle:
		waited=minf(4.,waited+dt)
	else:waited=0.
	return waited>=2.5
