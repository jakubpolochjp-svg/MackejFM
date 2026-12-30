extends Control
# Fictional, isolated arcade target mode. No world hit detection, NPC targets,
# real weapon specifications or ballistics. The city is paused while active.
const NAMES=["IMPULS","ZÁBLESK"]
const CAPACITY=[6,3]
const DELAYS=[.24,.55]
const RECHARGE=[.65,.85]
const ROUND_SECONDS=45.
const RECORD_PATH="user://neon_arcade_best_v1.cfg"
const SEEDS=[Vector2(.23,.36),Vector2(.42,.27),Vector2(.65,.39),Vector2(.78,.28),Vector2(.50,.54)]
var active=false
var selected=0
var charges=[6,3]
var elapsed=0.
var cooldown=0.
var recharge_left=0.
var recharging=-1
var hits=0
var attempts=0
var score=0
var flash=0.
var hit_index=-1
var impact_left=0.
var aim=Vector2.ZERO
var previous_mouse=Input.MOUSE_MODE_CAPTURED
var sound
var challenge=false
var round_done=false
var new_record=false
var remaining=0.
var best=0
var record_path=""
var record_save_ok=true
var record_configured=false

func configure_record(path:String):
	record_configured=true;record_path=path;best=0;record_save_ok=true
	if path.is_empty():return
	if FileAccess.file_exists(path) or FileAccess.file_exists(path+".bak"):
		var value=read_record(path)
		if value<0:value=read_record(path+".bak")
		if value>=0:best=value
		else:record_save_ok=false

func read_record(path:String)->int:
	var cfg=ConfigFile.new()
	if cfg.load(path)!=OK or cfg.get_value("neon","version",0)!=1:return -1
	var v=cfg.get_value("neon","best",null)
	return int(v) if v is int and v>=0 and v<=20000 else -1

func save_record()->bool:
	if record_path.is_empty():return true
	var cfg=ConfigFile.new();cfg.set_value("neon","version",1);cfg.set_value("neon","best",best)
	if cfg.save(record_path+".tmp")!=OK:return false
	var dst=ProjectSettings.globalize_path(record_path);var tmp=dst+".tmp";var bak=dst+".bak"
	if FileAccess.file_exists(record_path):
		if read_record(record_path)>=0:
			if FileAccess.file_exists(record_path+".bak") and DirAccess.remove_absolute(bak)!=OK:return false
			if DirAccess.rename_absolute(dst,bak)!=OK:return false
		elif DirAccess.remove_absolute(dst)!=OK:return false
	if DirAccess.rename_absolute(tmp,dst)!=OK:
		if FileAccess.file_exists(record_path+".bak") and not FileAccess.file_exists(record_path):DirAccess.copy_absolute(bak,dst)
		return false
	return true

func begin(mixer=null):
	sound=mixer
	if not record_configured:configure_record("" if DisplayServer.get_name()=="headless" else RECORD_PATH)
	previous_mouse=Input.mouse_mode
	active=true
	reset_round(false)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	show()
	queue_redraw()

func reset_round(timed:bool):
	challenge=timed;round_done=false;new_record=false;remaining=ROUND_SECONDS if timed else 0.
	selected=0
	charges=CAPACITY.duplicate()
	elapsed=0.
	cooldown=0.
	recharge_left=0.
	recharging=-1
	hits=0
	attempts=0
	score=0
	flash=0.
	impact_left=0.
	hit_index=-1
	queue_redraw()

func finish():
	if not active:return
	active=false
	hide()
	Input.mouse_mode=previous_mouse

func select(index:int):
	if not active or round_done or index<0 or index>=NAMES.size() or recharging>=0:return false
	selected=index
	if sound!=null:sound.effect("ui","ui",Vector3.ZERO,.21)
	queue_redraw()
	return true

func target_position(index:int,viewport:Vector2):
	var p=SEEDS[index]
	p.x+=.048*sin(elapsed*(.7+index*.17)+index*1.35)
	p.y+=.028*sin(elapsed*(1.1+index*.13)+index*.8)
	return p*viewport

func target_radius(viewport:Vector2):
	return maxf(18.,minf(viewport.x,viewport.y)*.035)

# An arcade screen-space target test only: no world raycasts or NPC interaction.
func fire(point:Vector2,viewport:Vector2):
	if not active or round_done or cooldown>0 or recharging>=0 or charges[selected]<=0:return false
	charges[selected]-=1
	attempts+=1
	cooldown=DELAYS[selected]
	flash=.16
	hit_index=-1
	aim=point
	if sound!=null:sound.effect("pulse","ui",Vector3.ZERO,.29)
	var radius=target_radius(viewport)*(1. if selected==0 else 1.65)
	for i in SEEDS.size():
		if target_position(i,viewport).distance_to(point)<=radius:
			hit_index=i
			hits+=1
			score+=100 if selected==0 else 70
			impact_left=.35
			if sound!=null:sound.effect("confirm","ui",Vector3.ZERO,.20)
			break
	queue_redraw()
	return hit_index>=0

func recharge():
	if not active or round_done or recharging>=0 or charges[selected]>=CAPACITY[selected]:return false
	recharging=selected
	recharge_left=RECHARGE[selected]
	if sound!=null:sound.effect("ui","ui",Vector3.ZERO,.21)
	return true

func tick(dt:float):
	if not active or not is_finite(dt) or dt<=0.:return
	if challenge and not round_done:
		remaining=maxf(0.,remaining-dt)
		if remaining<=0.:
			round_done=true
			flash=0.;impact_left=0.;recharging=-1
			if score>best:new_record=true;best=score;record_save_ok=save_record()
			elif score==best and score>0 and not record_save_ok:record_save_ok=save_record()
			if sound!=null:sound.effect("confirm","ui",Vector3.ZERO,.25)
			queue_redraw();return
	if round_done:return
	elapsed+=dt
	cooldown=maxf(0.,cooldown-dt)
	flash=maxf(0.,flash-dt)
	impact_left=maxf(0.,impact_left-dt)
	if recharging>=0:
		recharge_left-=dt
		if recharge_left<=0:
			charges[recharging]=CAPACITY[recharging]
			recharging=-1
	queue_redraw()

func handle_input(e):
	if not active:return
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_Q,KEY_ESCAPE:finish()
			KEY_1:select(0)
			KEY_2:select(1)
			KEY_F:recharge()
			KEY_T:reset_round(true)
			KEY_R:reset_round(false)
	if e is InputEventMouseMotion:aim=e.position
	if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
		fire(e.position,get_viewport_rect().size)

func _draw():
	if not active:return
	var v=get_viewport_rect().size
	var font=ThemeDB.fallback_font
	draw_rect(Rect2(Vector2.ZERO,v),Color("101c26ef"))
	draw_rect(Rect2(Vector2(v.x*.08,v.y*.17),Vector2(v.x*.84,v.y*.48)),Color("182d38"))
	for j in 9:
		var y=v.y*(.18+j*.058)
		draw_line(Vector2(v.x*.08,y),Vector2(v.x*.92,y),Color("36505a"),1.)
	for i in SEEDS.size():
		var p=target_position(i,v)
		var r=target_radius(v)
		var glow=Color("78e8ab") if i!=hit_index or impact_left<=0 else Color("fff3a3")
		draw_circle(p,r+5.,Color("11242e"))
		draw_circle(p,r,glow)
		draw_circle(p,r*.72,Color("233845"))
		draw_circle(p,r*.34,glow)
		draw_string(font,p+Vector2(-6,5),str(i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("101e29"))
	draw_string(font,Vector2(30,46),"ARKÁDOVÝ TRÉNINK  /  NEON",HORIZONTAL_ALIGNMENT_LEFT,-1,28,Color("caffdb"))
	draw_string(font,Vector2(30,78),"Q/Esc město   •   1/2 výběr   •   F dobít   •   T 45 s výzva   •   R volně   •   klik impuls",HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("c3d6e0"))
	var challenge_label="VOLNÁ HRA • nejlepší výzva %d"%best
	if challenge:challenge_label=("HOTOVO • nejlepší %d • T znovu / R volně"%best) if round_done else ("NEON 45 • zbývá %d s • nejlepší %d"%[ceili(remaining),best])
	if not record_save_ok:challenge_label+=" • uložení se nezdařilo"
	draw_string(font,Vector2(30,112),challenge_label,HORIZONTAL_ALIGNMENT_LEFT,-1,22,Color("f8d78a"))
	if challenge:
		var width=v.x*.84
		draw_rect(Rect2(Vector2(v.x*.08,v.y*.17-5.),Vector2(width,4.)),Color("36505a"))
		draw_rect(Rect2(Vector2(v.x*.08,v.y*.17-5.),Vector2(width*remaining/ROUND_SECONDS,4.)),Color("78e8ab") if remaining>10. else Color("f8d78a"))
	var status=NAMES[selected]+"  •  "+str(charges[selected])+"/"+str(CAPACITY[selected])
	if recharging>=0:status+="   DOBÍJENÍ…"
	draw_string(font,Vector2(30,v.y-75),status,HORIZONTAL_ALIGNMENT_LEFT,-1,26,Color("caffdb"))
	draw_string(font,Vector2(30,v.y-37),"SKÓRE %d    ZÁSAHY %d/%d"%[score,hits,attempts],HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color("f8d78a"))
	# Stylized energy-device silhouette; deliberately not a real firearm.
	var base=Vector2(v.x*.72,v.y)
	var body=PackedVector2Array([base+Vector2(-98,0),base+Vector2(-82,-98),base+Vector2(-45,-162),base+Vector2(58,-156),base+Vector2(110,-83),base+Vector2(92,0)])
	draw_colored_polygon(body,Color("2d515c"))
	draw_rect(Rect2(base+Vector2(-30,-144),Vector2(70,49)),Color("a2f5b5"))
	draw_rect(Rect2(base+Vector2(-14,-134),Vector2(38,28)),Color("132d35"))
	draw_line(aim+Vector2(-9,0),aim+Vector2(9,0),Color("f1ffdd"),2)
	draw_line(aim+Vector2(0,-9),aim+Vector2(0,9),Color("f1ffdd"),2)
	if flash>0:
		var c=Color("d1ff9f")
		c.a=clampf(flash/.16,0.,1.)
		draw_line(base+Vector2(3,-150),aim,c,5,true)
	if impact_left>0 and hit_index>=0:
		draw_arc(target_position(hit_index,v),target_radius(v)*(1.4-impact_left*.8),0.,TAU,32,Color("fff3a3"),3,true)
	if round_done:
		var panel=Rect2(v*Vector2(.23,.27),v*Vector2(.54,.30))
		draw_rect(panel,Color("10232ff5"))
		draw_rect(panel,Color("78e8ab"),false,2.)
		var title="NOVÝ REKORD" if new_record else "VÝSLEDEK NEON 45"
		var x=panel.position.x+22.;var y=panel.position.y
		draw_string(font,Vector2(x,y+47.),title,HORIZONTAL_ALIGNMENT_LEFT,-1,30,Color("caffdb"))
		draw_string(font,Vector2(x,y+95.),"%d bodů   •   %d/%d kruhů"%[score,hits,attempts],HORIZONTAL_ALIGNMENT_LEFT,-1,28,Color("f8d78a"))
		draw_string(font,Vector2(x,y+141.),"T nová výzva   •   R volně   •   Q město",HORIZONTAL_ALIGNMENT_LEFT,-1,21,Color("c3d6e0"))
