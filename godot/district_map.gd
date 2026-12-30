extends Control

var houses=[]
var atlas:Texture2D
var actor:Vector3
var yaw:float
var behind_wheel:bool

func project(point):
	return Vector2(16+(point.x+174)*.5,16+(point.z+368)*.5)

func _draw():
	draw_rect(Rect2(0,0,480,358),Color("0c1a21ee"))
	draw_texture_rect(atlas,Rect2(16,16,448,288),false,Color("d4d8cf"))
	for row in houses:
		var spot=project(Vector3(row[2],0,row[4]))
		draw_rect(Rect2(spot-Vector2(3,3),Vector2(6,6)),Color("674739"))
	var p=project(actor)
	var dir=Vector2(-sin(yaw),-cos(yaw))
	var side=dir.orthogonal()
	draw_circle(p,10,Color("112125"))
	draw_colored_polygon(PackedVector2Array([p+dir*9,p-dir*5+side*6,p-dir*3,p-dir*5-side*6]),Color("eeff8d"))
	var font=ThemeDB.fallback_font
	draw_string(font,Vector2(16,327),"FRÝDEK     •     sever nahoře     •     M zavřít",-1,-1,15)
	draw_string(font,Vector2(16,347),"Bod označuje dům    /    šipka ukazuje směr "+("jízdy" if behind_wheel else "pohledu"),-1,-1,13)
	draw_line(Vector2(410,320),Vector2(460,320),Color.WHITE,2)
	draw_string(font,Vector2(414,340),"100 m",-1,-1,13)
