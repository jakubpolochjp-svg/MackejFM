extends Control

const STOPS=[
	["Zámecké nám.",2.,13.,0.],
	["Nádražní",499.70,863.195,-2.7022],
	["Riegrova",-517.755,605.115,1.5992],
	["Hlavní třída",-32.51,700.225,-.85],
	["Sadová",924.645,357.395,1.2375],
	["Dobrá",4825.,1695.,.036],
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
const SOUTH_START=Vector3(4244.5458,0,2471.9716)
const SOUTH_YAW=.258583663
# Source Vojtěcha Martínka centerline sample west of the existing seam.
const WEST_START=Vector3(-1150,0,1921.1)
const WEST_YAW=-1.843
const BASE_RECT=Rect2(-1070,-1808,6400,3840)
var extensions={}
var map_rect=BASE_RECT
var map_scale=.07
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
	map_scale=minf(.07,minf(448./map_rect.size.x,322./map_rect.size.y))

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

func _draw():
	draw_rect(Rect2(0,0,480,565),Color("0c1a21ee"))
	draw_texture_rect(atlas,map_image_rect(BASE_RECT),false,Color("d4d8cf"))
	for entry in extensions.values():
		var r=map_image_rect(entry.rect)
		draw_texture_rect(entry.texture,r,false,Color("d4d8cf"))
		draw_rect(r,Color("d9efa5"),false,1.)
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
	for row in houses:
		var spot=project(Vector3(row[2],0,row[4]))
		draw_rect(Rect2(spot-Vector2(1,1),Vector2(2,2)),Color("674739"))
	var font=ThemeDB.fallback_font
	if south_available:
		var at=project(SOUTH_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"P",-1,-1,14,Color("d9efa5"))
	if west_available:
		var at=project(WEST_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"Z",-1,-1,14,Color("d9efa5"))
	if westnorth_available:
		var at=project(WESTNORTH_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"X",-1,-1,14,Color("d9efa5"))
	if riviera_available:
		var at=project(RIVIERA_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"C",-1,-1,14,Color("d9efa5"))
	draw_string(font,Vector2(16,45),"FRÝDEK-MÍSTEK    /    DOBRÁ" if page==0 else "FRÝDEK    /    DALŠÍ ULICE",-1,-1,22,Color("d9efa5"))
	if reast_available:
		var at=project(REAST_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"V",-1,-1,14,Color("d9efa5"))
	if scentral_available:
		var at=project(SCENTRAL_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"B",-1,-1,14,Color("d9efa5"))
	if southgap_available:
		var at=project(SOUTHGAP_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"N",-1,-1,14,Color("d9efa5"))
	if wupper_available:
		var at=project(WUPPER_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"J",-1,-1,14,Color("d9efa5"))
	if whigh_available:
		var at=project(WHIGH_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"L",-1,-1,14,Color("d9efa5"))
	if wtop_available:
		var at=project(WTOP_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"K",-1,-1,14,Color("d9efa5"))
	if dobraeast_available:
		var at=project(DOBRAEAST_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"O",-1,-1,14,Color("d9efa5"))
	if dobranorth_available:
		var at=project(DOBRANORTH_START)
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),"I",-1,-1,14,Color("d9efa5"))
	for i in 8:
		var s=STOPS[i+page*8]
		var at=project(Vector3(s[1],0,s[2]))
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),str(i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("ffe4a3"))
		draw_string(font,Vector2(16+(i%3)*149,490+floori(i/3.)*21),str(i+1)+"  "+s[0],HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("ffe4a3"))
	var race=project(Vector3(86,0,600))
	draw_circle(race,8,Color("102c33"))
	draw_string(font,race+Vector2(-4,4),"0",-1,-1,12,Color("6bfbf2"))
	var p=project(actor)
	var dir=Vector2(-sin(yaw),-cos(yaw))
	var side=dir.orthogonal()
	draw_circle(p,10,Color("112125"))
	draw_colored_polygon(PackedVector2Array([p+dir*9,p-dir*5+side*6,p-dir*3,p-dir*5-side*6]),Color("eeff8d"))
	if not rail_studies.is_empty():draw_string(font,Vector2(16,380),"Šedá trať: koleje bez provozu",-1,-1,12,Color("9fa8ad"))
	if dobranorth_available:draw_string(font,Vector2(300,328),"I Vrchy sever",-1,-1,13,Color("d9efa5"))
	if dobraeast_available:draw_string(font,Vector2(300,345),"O Dobrá-Vrchy",-1,-1,13,Color("d9efa5"))
	if wtop_available:draw_string(font,Vector2(165,345),"K Křižíkova",-1,-1,13,Color("d9efa5"))
	if whigh_available:draw_string(font,Vector2(16,345),"L J. Šlosara",-1,-1,13,Color("d9efa5"))
	if wupper_available:draw_string(font,Vector2(165,362),"J Selská",-1,-1,13,Color("d9efa5"))
	if southgap_available:draw_string(font,Vector2(16,362),"N Jižní spoj",-1,-1,13,Color("d9efa5"))
	if scentral_available:draw_string(font,Vector2(300,362),"B Jihovýchod",-1,-1,13,Color("d9efa5"))
	if reast_available:draw_string(font,Vector2(300,380),"V Nová Skotňa",-1,-1,13,Color("d9efa5"))
	draw_string(font,Vector2(16,400),"9 Vlak  •  0 Drift"+("  •  P Jih" if south_available else "")+("  •  Z Západ" if west_available else "")+("  •  X SZ" if westnorth_available else "")+("  •  C Riviéra" if riviera_available else ""), -1,-1,14,Color("ffce59"))
	draw_string(font,Vector2(16,420),"FRÝDEK-MÍSTEK   •     sever nahoře     •     M zavřít",-1,-1,15)
	draw_string(font,Vector2(16,470),"TAB    •    další ulice     1/2" if page==0 else "TAB    •    zpět na hlavní mapu     2/2",-1,-1,16,Color("d9efa5"))
	draw_string(font,Vector2(16,440),"Číslem 1–8 se přesuň na vybrané místo.",-1,-1,13)
	draw_line(Vector2(460-1000*map_scale,438),Vector2(460,438),Color.WHITE,2)
	draw_string(font,Vector2(404,455),"1 km",-1,-1,13)
