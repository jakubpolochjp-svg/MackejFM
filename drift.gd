extends Node3D
# Local axes of the viaduct, matching the original challenge.
const COURSE=[[7,-10.9,4.6,0],[24.5,-8.7,3.55,0],[42,-9.6,3.55,0],
	[52,0,4.9,1],[39,4.4,5.4,2],[26,.6,3.55,2],[10,6.6,4.1,2],
	[-10,6.1,4,2],[-20,-2,4.6,3],[-11.8,-10.5,4.6,0]]
const RECORD="user://fryda.cfg"
var gates=[]
var markers=[]
var active=false
var started=false
var result=""
var score=0
var best=0
var chain=0
var pending=0.
var remaining=75.
var passes=0
var hit=0.
var grace=0.
var flash=0.
var award=0
var slip=0.
var persist=true
var coupe:MeshInstance3D
var glow:OmniLight3D
var parked=Node3D.new()
var record_path=RECORD
var origin=Vector3.ZERO
var start_yaw=-atan2(.75,.66144)

func point(u,v):
	return Vector3(97.07+.75*u+.66144*v,0,605.03-.66144*u+.75*v)

func _init():
	# Own the empty display node even in logic-only tests or early exits.
	add_child(parked)
	for row in COURSE:
		var yaw=start_yaw-row[3]*PI/2
		gates.append([point(row[0],row[1]),Vector3.FORWARD.rotated(Vector3.UP,yaw),row[2]])

func add_bar(parent,size,p,color):
	var box=BoxMesh.new()
	box.size=size
	var m=StandardMaterial3D.new()
	m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color=color
	box.material=m
	var bar=MeshInstance3D.new()
	bar.mesh=box
	bar.position=p
	bar.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(bar)
	return bar

func initialize(city):
	persist=not (city.test or city.shots)
	var config=ConfigFile.new()
	if persist and config.load(record_path)==OK:best=maxi(0,config.get_value("drift","best",0))
	origin=city.on_floor(point(-5,-10.7))-Vector3.UP*.096
	coupe=city.display_mesh("coupe",city.car,Vector3.ZERO)
	for i in 2:
		var material=city.assets.solid.duplicate()
		material.roughness=.21
		material.metallic=.46 if i==0 else .19
		coupe.set_surface_override_material(i,material)
	var paint=ShaderMaterial.new()
	paint.shader=preload("res://coupe.gdshader")
	coupe.set_surface_override_material(0,paint)
	glow=OmniLight3D.new()
	glow.light_color=Color("00ddff")
	glow.omni_range=3.1
	glow.light_energy=2.9
	glow.position.y=.19
	coupe.add_child(glow)
	for side in [-1,1]:
		add_bar(coupe,Vector3(.048,.038,2.24),Vector3(side*.85,.197,.025),Color("16f2fc"))
		add_bar(coupe,Vector3(.44,.108,.073),Vector3(side*.6,.642,2.42),Color("fa3225"))
	add_bar(coupe,Vector3(1.81,.062,.28),Vector3(0,1.016,2.1),Color("213341"))
	for side in [-1,1]:
		add_bar(coupe,Vector3(.06,.21,.17),Vector3(.61*side,.91,2.1),Color("23313a"))
	parked.position=origin
	parked.rotation.y=start_yaw
	var display=coupe.duplicate()
	parked.add_child(display)
	for wheel in city.wheels:parked.add_child(wheel.duplicate())
	var sign=Label3D.new()
	sign.text="G   /   FRÝDA DRIFT"
	sign.modulate=Color("69f9ef")
	sign.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	sign.font_size=42
	sign.pixel_size=.007
	sign.position.y=2.28
	parked.add_child(sign)
	coupe.hide()
	for rank in 2:
		var holder=Node3D.new()
		add_child(holder)
		var tag=Label3D.new()
		tag.billboard=BaseMaterial3D.BILLBOARD_ENABLED
		tag.pixel_size=.007
		tag.font_size=50
		tag.outline_size=10
		tag.modulate=Color("6bfbf2") if rank==0 else Color("efbc59")
		holder.add_child(tag)
		for side in [-1,1]:
			add_bar(holder,Vector3(.18,1.82,.18),Vector3.ZERO,tag.modulate)
		markers.append(holder)
		holder.hide()

func refresh():
	parked.visible=not active
	for rank in markers.size():
		var marker=markers[rank]
		marker.visible=active and result.is_empty()
		if not marker.visible:continue
		var number=(passes+rank)%gates.size()
		var gate=gates[number]
		var side=gate[1].cross(Vector3.UP)
		var city=get_parent()
		var p=gate[0]
		marker.get_child(0).text=("▼  " if not rank else "")+str(number+1)
		marker.get_child(0).position=city.on_floor(p)+Vector3.UP*2.35
		for i in 2:
			marker.get_child(i+1).position=city.on_floor(p+side*gate[2]*(2*i-1))+Vector3.UP*.79

func begin():
	active=true
	started=false
	remaining=75.
	passes=0
	score=0
	chain=0
	slip=0.
	pending=0.
	hit=0.
	grace=0.
	flash=0.
	result=""
	refresh()

func finish(valid):
	result="Čas vypršel" if valid else "Mimo trať"
	if valid and score>best:
		best=score
		result="Nový rekord!"
		if persist:
			var config=ConfigFile.new()
			config.set_value("drift","best",score)
			if config.save(record_path)!=OK:result="Rekord se nepodařilo uložit"
	refresh()

func advance(before,after,speed,collision,dt):
	if not result.is_empty():return
	if not started and absf(speed)<.6:return
	started=true
	var t=minf(dt,remaining)
	remaining-=t
	hit=maxf(0,hit-t)
	flash=maxf(0,flash-t)
	if collision:
		chain=0
		pending=0.
		flash=0.
		hit=.85
	var g=gates[passes%gates.size()]
	before.y=0
	after.y=0
	var motion=after-before
	var dist=motion.length()
	if dist>maxf(3.,dt*55.) or after.distance_to(g[0])>55.:
		finish(false)
		return
	var a=(before-g[0]).dot(g[1])
	var b=(after-g[0]).dot(g[1])
	var crossing=a<0 and b>=0 and speed>1.
	if hit<=0 and absf(slip)>=.17 and speed>=4. and (motion.dot(g[0]-after)>0 or crossing) and dist>0:
		pending=minf(600,pending+minf(dist,t*22.)*minf(1.,absf(slip)/.78)*32.)
		grace=1.35
	else:
		grace-=t
		if grace<=0:pending=0.
	if crossing and before.lerp(after,-a/(b-a)).distance_to(g[0])<=g[2]:
		passes+=1
		chain=mini(5,chain+1) if pending>=6 else 0
		award=roundi((100+pending)*chain)
		score+=award
		pending=0.
		grace=0.
		flash=1.3
		refresh()
	if remaining<=0:finish(true)

func status(p,yaw):
	if not result.is_empty():return "%s    •    %d bodů    /    rekord %d    •    G znovu     R návrat"%[result,score,best]
	var g=gates[passes%gates.size()]
	var delta=g[0]-Vector3(p.x,0,p.z)
	var bearing=wrapf(atan2(-delta.x,-delta.z)-yaw,-PI,PI)
	var arrow="↑" if absf(bearing)<.29 else ("←" if bearing>0 else "→")
	var feedback="Náraz" if hit>0 else ("+%d"%award if flash>0 else "Smyk %d"%int(pending))
	return "FRÝDA DRIFT    /    %02d s     •     %d bodů    ×%d    •    %s    /    rekord %d\n%s    Brána %d / 10     •     %d m"%[ceili(remaining),score,maxi(chain,1),feedback,best,arrow,passes%10+1,roundi(delta.length())]
