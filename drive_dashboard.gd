extends Control
# Lightweight native UI: presentation only, no change to vehicle physics.
const PANEL=Vector2(268,112)
var shown_speed=0.
var gear="N"
var brake=false
var transmission=""
func update_state(velocity:float,braking:bool,step=0,electric=false):
	if not is_finite(velocity):velocity=0.
	var next_speed=absf(velocity)*3.6
	var next_gear="D" if velocity>.3 else ("R" if velocity<-.3 else "N")
	var label=next_gear
	if next_gear=="D" and step>0:label="EV" if electric else "D%d"%step
	var changed=label!=transmission or roundi(next_speed*2.)!=roundi(shown_speed*2.) or next_gear!=gear or braking!=brake
	transmission=label;shown_speed=next_speed;gear=next_gear;brake=braking
	if changed:queue_redraw()
func _draw():
	var font=ThemeDB.fallback_font
	var dark=Color("0c1a21dd");var accent=Color("d9efa5");var bright=Color("effad3")
	draw_rect(Rect2(Vector2.ZERO,PANEL),dark)
	draw_rect(Rect2(Vector2.ZERO,Vector2(3,PANEL.y)),accent)
	draw_string(font,Vector2(15,25),"JÍZDA",HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color("a5bdc0"))
	draw_string(font,Vector2(14,74),str(roundi(shown_speed)),HORIZONTAL_ALIGNMENT_LEFT,-1,44,bright)
	draw_string(font,Vector2(91,74),"km/h",HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("a5bdc0"))
	var status="BRZDA" if brake else ("VPŘED" if gear=="D" else ("ZPÁTEČKA" if gear=="R" else "STOJÍ"))
	draw_string(font,Vector2(166,33),transmission,HORIZONTAL_ALIGNMENT_LEFT,-1,24,accent)
	draw_string(font,Vector2(166,60),status,HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color("f8d78a") if brake else bright)
	var meter=Rect2(Vector2(15,88),Vector2(PANEL.x-30,9))
	draw_rect(meter,Color("36505a"))
	draw_rect(Rect2(meter.position,Vector2(meter.size.x*clampf(shown_speed/80.,0.,1.),meter.size.y)),Color("f8d78a") if brake else Color("79f2e7"))
