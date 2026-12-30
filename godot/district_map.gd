extends Control

const STOPS=[
	["Zámecké nám.",2.,13.,0.],
	["Nádražní",499.70,863.195,-2.7022],
	["Riegrova",-517.755,605.115,1.5992],
	["Hlavní třída",-32.51,700.225,-.85],
	["Sadová",924.645,357.395,1.2375]
]
var houses=[]
var atlas:Texture2D
var actor:Vector3
var yaw:float
var behind_wheel:bool

func project(point):
	return Vector2(16+(point.x+1070)*.21875,16+(point.z+1040)*.21875)

func _draw():
	draw_rect(Rect2(0,0,480,565),Color("0c1a21ee"))
	draw_texture_rect(atlas,Rect2(16,16,448,441),false,Color("d4d8cf"))
	for row in houses:
		var spot=project(Vector3(row[2],0,row[4]))
		draw_rect(Rect2(spot-Vector2(3,3),Vector2(6,6)),Color("674739"))
	var font=ThemeDB.fallback_font
	for i in STOPS.size():
		var s=STOPS[i]
		var at=project(Vector3(s[1],0,s[2]))
		draw_circle(at,10,Color("193141"))
		draw_string(font,at+Vector2(-4,5),str(i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("ffe4a3"))
		draw_string(font,Vector2(16+(i%3)*149,521+floori(i/3.)*21),str(i+1)+"  "+s[0],HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("ffe4a3"))
	var p=project(actor)
	var dir=Vector2(-sin(yaw),-cos(yaw))
	var side=dir.orthogonal()
	draw_circle(p,10,Color("112125"))
	draw_colored_polygon(PackedVector2Array([p+dir*9,p-dir*5+side*6,p-dir*3,p-dir*5-side*6]),Color("eeff8d"))
	draw_string(font,Vector2(16,480),"FRÝDEK-MÍSTEK   •     sever nahoře     •     M zavřít",-1,-1,15)
	draw_string(font,Vector2(16,500),"Číslem 1–5 se přesuň na vybrané místo.",-1,-1,13)
	draw_line(Vector2(416,473),Vector2(460,473),Color.WHITE,2)
	draw_string(font,Vector2(414,493),"200 m",-1,-1,13)
