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
var south_available=false
var page=0
var houses=[]
var atlas:Texture2D
var patch_atlas:Texture2D
var actor:Vector3
var yaw:float
var behind_wheel:bool
var rail=PackedVector2Array()
var train=Vector3.ZERO

func project(point):
	return Vector2(16+(point.x+1070)*.07,62+(point.z+1808)*.07)

func _draw():
	draw_rect(Rect2(0,0,480,565),Color("0c1a21ee"))
	draw_texture_rect(atlas,Rect2(16,62,448,269),false,Color("d4d8cf"))
	if patch_atlas!=null:
		var patch_rect=Rect2(project(Vector3(4050,0,2032)),Vector2(1024,768)*.07)
		draw_texture_rect(patch_atlas,patch_rect,false,Color("d4d8cf"))
		draw_rect(patch_rect,Color("d9efa5"),false,1.)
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
	draw_string(font,Vector2(16,45),"FRÝDEK-MÍSTEK    /    DOBRÁ" if page==0 else "FRÝDEK    /    DALŠÍ ULICE",-1,-1,22,Color("d9efa5"))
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
	draw_string(font,Vector2(16,400),"9  Regionova    •    0  Frýda Drift"+("    •    P  Jih" if south_available else ""), -1,-1,16,Color("ffce59"))
	draw_string(font,Vector2(16,420),"FRÝDEK-MÍSTEK   •     sever nahoře     •     M zavřít",-1,-1,15)
	draw_string(font,Vector2(16,470),"TAB    •    další ulice     1/2" if page==0 else "TAB    •    zpět na hlavní mapu     2/2",-1,-1,16,Color("d9efa5"))
	draw_string(font,Vector2(16,440),"Číslem 1–8 se přesuň na vybrané místo.",-1,-1,13)
	draw_line(Vector2(390,438),Vector2(460,438),Color.WHITE,2)
	draw_string(font,Vector2(404,455),"1 km",-1,-1,13)
