extends Control
signal action_requested(key:int)
const PANEL_SIZE=Vector2(480,565)
var pointer=Vector2(-1,-1)
var mistek_center_available=false
var drive_route_active=false
var drive_route_world=PackedVector3Array()
var drive_next=Vector3.INF
var walk_route_active=false
var walk_route_world=PackedVector3Array()
var walk_next=Vector3.INF
var bus_pilot_available=false
var bus_pilot_start=Vector3.ZERO
var bus_pilot_route=PackedVector3Array()
var bus_return_available=false
var bus_return_start=Vector3.ZERO
var bus_return_route=PackedVector3Array()
var bus_extra_available=false
var bus_extra_start=Vector3.ZERO
var bus_extra_route=PackedVector3Array()
var bus_pilot_active=false
var bus_pilot_position=Vector3.ZERO
var mistek_square_start=Vector3.ZERO
var mistek_square_polygon=PackedVector2Array()

const STOPS=[
	["Zámecké nám.",2.,13.,0.],
	["Nádražní",499.70,863.195,-2.7022],
	["Místek Riegrova",-517.755,605.115,1.5992],
	["Hlavní třída",-32.51,700.225,-.85],
	["Sadová",924.645,357.395,1.2375],
	["Dobrá nádraží",4825.,1695.,.036],
	["Slezská",2311.,1049.64,-1.608],
	["Bezručova",-28.24,1407.42,-.68],
	["Lubojackého",-17.96,-745.29,-2.012],
	["Zátiší",665.94,-1667.9,1.801],
	["Horní",-1.13,-1119.49,-.886],
	["Okružní",1225.03,-194.74,-2.269],
	["Jiřího z Pod.",1124.68,553.11,-1.092],
	["Těšínská",233.54,91.57,-2.607],
	["M. Alše",1528.86,169.69,1.242],
	["Střelniční",815.78,-391.94,-2.375]
]
const DAISY_START=Vector3(870.815,0,728.085)
const DAISY_YAW=2.391740779460312
const SOUTH_START=Vector3(4244.5458,0,2471.9716)
const SOUTH_YAW=.258583663
# Source Vojtěcha Martínka centerline sample west of the existing seam.
const WEST_START=Vector3(-1150,0,1921.1)
const WEST_YAW=-1.843
const BASE_RECT=Rect2(-1070,-1808,6400,3840)
var extensions={}
var map_rect=BASE_RECT
var map_scale=minf(.07,minf(448./BASE_RECT.size.x,246./BASE_RECT.size.y))
var west_available=false
var westnorth_available=false
var riviera_available=false
var reast_available=false
var scentral_available=false
var southgap_available=false
var wupper_available=false
var whigh_available=false
var wtop_available=false
var dobraeast_available=false
var dobranorth_available=false
const DOBRANORTH_START=Vector3(5502.2181,0,-429.4824)
const DOBRANORTH_YAW=1.2991589316782266
const DOBRAEAST_START=Vector3(5701.7831,0,142.3475)
const DOBRAEAST_YAW=.17113279063862907
const WTOP_START=Vector3(-1312.6991,0,-1119.9913)
const WTOP_YAW=-2.6508853274766175
const WHIGH_START=Vector3(-1638.2699,0,-350.1117)
const WHIGH_YAW=2.4552791662214486
const WUPPER_START=Vector3(-1119.8121,0,45.7222)
const WUPPER_YAW=-0.871666357802867
const SOUTHGAP_START=Vector3(3989.8028,0,2208.2322)
const SOUTHGAP_YAW=1.5345868024753857
const SCENTRAL_START=Vector3(2755.2781,0,2140.8872)
const SCENTRAL_YAW=1.020772621440441
const REAST_START=Vector3(1604.5604,0,2084.7352)
const REAST_YAW=-1.430850737556499
const RIVIERA_START=Vector3(812.6174,0,2090)
const RIVIERA_YAW=-2.912496226
const WESTNORTH_START=Vector3(-1547.1135,0,1230.0000)
const WESTNORTH_YAW=0.769484388
var south_available=false
var page=0
var houses=[]
var atlas:Texture2D
var patch_atlas:Texture2D
var actor:Vector3
var yaw:float
var behind_wheel:bool
var rail_world=PackedVector3Array()
var rail_studies=[]
var train=Vector3.ZERO

func rebuild_bounds():
	map_rect=BASE_RECT
	for entry in extensions.values():map_rect=map_rect.merge(entry.rect)
	map_scale=minf(.07,minf(448./map_rect.size.x,246./map_rect.size.y))

func set_extension(key:String,rect:Rect2,texture:Texture2D):
	extensions[key]={"rect":rect,"texture":texture}
	if key=="south":patch_atlas=texture
	rebuild_bounds()

func remove_extension(key:String):
	extensions.erase(key)
	if key=="south":patch_atlas=null
	rebuild_bounds()

func project(point):
	return Vector2(16,62)+(Vector2(point.x,point.z)-map_rect.position)*map_scale

func map_image_rect(rect:Rect2):
	return Rect2(project(Vector3(rect.position.x,0,rect.position.y)),rect.size*map_scale)

func extension_actions():
	var entries=[]
	for row in [
		[KEY_P,"P","Jih",SOUTH_START,"south_available"],
		[KEY_Z,"Z","V. Martínka",WEST_START,"west_available"],
		[KEY_X,"X","17. listopadu",WESTNORTH_START,"westnorth_available"],
		[KEY_C,"C","Stará Riviéra",RIVIERA_START,"riviera_available"],
		[KEY_V,"V","Nová Skotňa",REAST_START,"reast_available"],
		[KEY_B,"B","Jihovýchod",SCENTRAL_START,"scentral_available"],
		[KEY_N,"N","Jižní spoj",SOUTHGAP_START,"southgap_available"],
		[KEY_J,"J","Selská",WUPPER_START,"wupper_available"],
		[KEY_L,"L","J. Šlosara",WHIGH_START,"whigh_available"],
		[KEY_K,"K","Křižíkova",WTOP_START,"wtop_available"],
		[KEY_O,"O","Dobrá-Vrchy",DOBRAEAST_START,"dobraeast_available"],
		[KEY_I,"I","Vrchy sever",DOBRANORTH_START,"dobranorth_available"]]:
		if get(row[4]):entries.append({"key":row[0],"symbol":row[1],"label":row[1]+"  "+row[2],"point":project(row[3])})
	return entries

func street_actions():
	var entries=[]
	for i in 8:
		var s=STOPS[i+page*8]
		entries.append({"key":KEY_1+i,"symbol":str(i+1),"label":str(i+1)+"  "+s[0],"point":project(Vector3(s[1],0,s[2]))})
	return entries

func selected_bus_line():return "310" if page==1 and bus_return_available else "309"
func selected_bus_start():return bus_return_start if selected_bus_line()=="310" else bus_pilot_start
func selected_bus_route():return bus_return_route if selected_bus_line()=="310" else bus_pilot_route

func action_rows():
	var rows=[]
	var entries=extension_actions()
	for i in entries.size():
		var r=entries[i].duplicate()
		r.rect=Rect2(16+(i%3)*149,331+floori(i/3.)*19,145,18)
		r.color=Color("d9efa5")
		rows.append(r)
	rows.append({"key":KEY_9,"label":"9  Vlak","rect":Rect2(16,410,145,20),"color":Color("ffce59")})
	rows.append({"key":KEY_0,"label":"0  Drift","rect":Rect2(165,410,145,20),"color":Color("6bfbf2")})
	if mistek_center_available:rows.append({"key":KEY_U,"label":"U  Místek centrum","rect":Rect2(314,410,145,20),"color":Color("d9efa5")})
	rows.append({"key":KEY_TAB,"label":"TAB  Ulice  1/2" if page==0 else "TAB  Ulice  2/2","rect":Rect2(16,437,145 if bus_pilot_available else 295,23),"color":Color("d9efa5")})
	if bus_pilot_available:rows.append({"key":KEY_Y,"label":"Y  MHD "+selected_bus_line(),"rect":Rect2(165,437,145,23),"color":Color("ffce59")})
	rows.append({"key":KEY_M,"label":"M  Pokračovat","rect":Rect2(314,437,145,23),"color":Color("d9efa5")})
	entries=street_actions()
	for i in entries.size():
		var r=entries[i].duplicate()
		r.rect=Rect2(16+(i%3)*149,467+floori(i/3.)*22,145,21)
		r.color=Color("ffe4a3")
		rows.append(r)
	if bus_extra_available:rows.append({"key":KEY_H,"label":"H  MHD 310 test","rect":Rect2(314,511,145,21),"color":Color("dfb3ff")})
	return rows

func selection_at(point:Vector2):
	# List entries are nonoverlapping exact hit regions. Crowded markers
	# select the nearest center, with the list as an unambiguous alternative.
	for row in action_rows():
		if row.rect.has_point(point):return int(row.key)
	var entries=extension_actions()+street_actions()
	entries.append({"key":KEY_0,"point":project(Vector3(86,0,600))})
	if mistek_center_available:entries.append({"key":KEY_U,"point":project(mistek_square_start)})
	if bus_pilot_available:entries.append({"key":KEY_Y,"point":project(selected_bus_start())})
	if bus_extra_available:entries.append({"key":KEY_H,"point":project(bus_extra_start)})
	entries.append({"key":KEY_F,"point":project(DAISY_START)})
	var key=0
	var best=9.5
	for row in entries:
		var distance=row.point.distance_to(point)
		if distance<best:
			best=distance
			key=int(row.key)
	return key

func _gui_input(event):
	if not visible:return
	if event is InputEventMouseMotion:
		pointer=event.position
		queue_redraw()
	elif event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		var key=selection_at(event.position)
		accept_event()
		if key!=0:action_requested.emit(key)

func marker(font,entry,color:Color):
	var at=entry.point
	draw_circle(at,9,Color("193141"))
	draw_circle(at,9,color,false,1.,true)
	draw_string(font,at+Vector2(-4,4),entry.symbol,-1,-1,12,color)

func _draw():
	draw_rect(Rect2(Vector2.ZERO,PANEL_SIZE),Color("0c1a21ee"))
	if atlas:
		draw_texture_rect(atlas,map_image_rect(BASE_RECT),false,Color("d4d8cf"))
	for entry in extensions.values():
		var r=map_image_rect(entry.rect)
		draw_texture_rect(entry.texture,r,false,Color("d4d8cf"))
		draw_rect(r,Color("d9efa5"),false,1.)
	if mistek_center_available:
		var plaza=PackedVector2Array()
		for q in mistek_square_polygon:plaza.append(project(Vector3(q.x,0,q.y)))
		if plaza.size()>2:draw_colored_polygon(plaza,Color("ddc8a9"))
	for study in rail_studies:
		var line=PackedVector2Array()
		for p in study:line.append(project(p))
		if line.size()>1:draw_polyline(line,Color("9fa8ad"),1.,true)
	var rail=PackedVector2Array()
	for p in rail_world:rail.append(project(p))
	if rail.size()>1:
		draw_polyline(rail,Color("263942"),4,true)
		draw_polyline(rail,Color("ffc144"),2,true)
		draw_circle(project(train),5,Color("ffcc36"))
	if drive_route_active and drive_route_world.size()>1:
		var drive_line=PackedVector2Array()
		for q in drive_route_world:drive_line.append(project(q))
		draw_polyline(drive_line,Color("193b42"),4.,true)
		draw_polyline(drive_line,Color("79f2e7"),2.1,true)
		if drive_next.is_finite():
			var target=project(drive_next)
			draw_circle(target,7,Color("193b42"))
			draw_circle(target,5,Color("79f2e7"),false,2.,true)
	if walk_route_active and walk_route_world.size()>1:
		var walk_line=PackedVector2Array()
		for q in walk_route_world:walk_line.append(project(q))
		draw_polyline(walk_line,Color("193b42"),4.,true)
		draw_polyline(walk_line,Color("d9efa5"),2.,true)
		if walk_next.is_finite():draw_circle(project(walk_next),5,Color("d9efa5"),false,2.,true)
	if bus_pilot_available and selected_bus_route().size()>1:
		var bus_line=PackedVector2Array()
		for q in selected_bus_route():bus_line.append(project(q))
		draw_polyline(bus_line,Color("352a45"),3.,true)
		draw_polyline(bus_line,Color("dfb3ff"),1.5,true)
	if bus_extra_available and bus_extra_route.size()>1:
		var extra_line=PackedVector2Array()
		for q in bus_extra_route:extra_line.append(project(q))
		draw_polyline(extra_line,Color("352a45"),3.,true)
		draw_polyline(extra_line,Color("dfb3ff"),1.5,true)
	if bus_pilot_active:draw_circle(project(bus_pilot_position),5,Color("dfb3ff"))
	for row in houses:
		var spot=project(Vector3(row[2],0,row[4]))
		draw_rect(Rect2(spot-Vector2(1,1),Vector2(2,2)),Color("674739"))
	var font=ThemeDB.fallback_font
	for entry in extension_actions():marker(font,entry,Color("d9efa5"))
	for entry in street_actions():marker(font,entry,Color("ffe4a3"))
	marker(font,{"point":project(Vector3(86,0,600)),"symbol":"0"},Color("6bfbf2"))
	if mistek_center_available:marker(font,{"point":project(mistek_square_start),"symbol":"U"},Color("d9efa5"))
	if bus_pilot_available:marker(font,{"point":project(selected_bus_start()),"symbol":"Y"},Color("ffce59"))
	if bus_extra_available:marker(font,{"point":project(bus_extra_start),"symbol":"H"},Color("dfb3ff"))
	marker(font,{"point":project(DAISY_START),"symbol":"F"},Color("9fe4ff"))
	var p=project(actor)
	var dir=Vector2(-sin(yaw),-cos(yaw))
	var side=dir.orthogonal()
	draw_circle(p,10,Color("112125"))
	draw_colored_polygon(PackedVector2Array([p+dir*9,p-dir*5+side*6,p-dir*3,p-dir*5-side*6]),Color("eeff8d"))
	draw_string(font,Vector2(16,34),"FRÝDEK-MÍSTEK  /  DOBRÁ",-1,-1,22,Color("d9efa5"))
	draw_string(font,Vector2(16,51),"Tyrkysová trasa: úkol autem • další bod" if drive_route_active else ("Zelená trasa: pěší úkol • další bod" if walk_route_active else "Sever nahoře • klikni na značku nebo název"),-1,-1,12,Color("79f2e7") if drive_route_active else Color("bfcfd3"))
	if not rail_studies.is_empty():draw_string(font,Vector2(16,322),"Šedá trať: koleje bez provozu",-1,-1,12,Color("9fa8ad"))
	draw_line(Vector2(458-1000*map_scale,318),Vector2(458,318),Color.WHITE,2)
	draw_string(font,Vector2(380-1000*map_scale,322),"1 km",-1,-1,12)
	for row in action_rows():
		var hovered=row.rect.has_point(pointer)
		draw_rect(row.rect,Color("33515d") if hovered else Color("172a32"))
		draw_string(font,row.rect.position+Vector2(5,14),row.label,-1,-1,13,row.color)
	if not mistek_center_available:draw_string(font,Vector2(322,425),"Strana %d/2"%(page+1),-1,-1,13,Color("bfcfd3"))
	draw_string(font,Vector2(16,551),"Pauza • F nové modely • M pokračovat",-1,-1,13,Color("bfcfd3"))
