extends SceneTree
# Send mouse events through the root viewport to map controls and verify
# each destination, pause state, keyboard handling and layout bounds.
var game
func _init():call_deferred("run")
func press(key):
	var e=InputEventKey.new();e.physical_keycode=key;e.pressed=true
	game._unhandled_input(e)
func click(point):
	var pos=game.district.get_global_transform_with_canvas()*point
	var e=InputEventMouseButton.new();e.pressed=true;e.button_index=MOUSE_BUTTON_LEFT;e.position=pos;e.global_position=pos
	root.push_input(e,true)
	var release=e.duplicate();release.pressed=false
	root.push_input(release,true)
func row_for(key):
	for row in game.district.action_rows():
		if row.key==key:return row
	return {}
func select(key):
	var row=row_for(key)
	assert(not row.is_empty(),str(key))
	click(row.rect.get_center())
func layout():
	var m=game.district
	var rows=m.action_rows()
	var panel=Rect2(Vector2.ZERO,m.PANEL_SIZE)
	var font=ThemeDB.fallback_font
	for i in rows.size():
		var row=rows[i]
		assert(panel.encloses(row.rect) and row.rect.position.y>=331)
		assert(m.selection_at(row.rect.get_center())==row.key)
		var text_width=font.get_string_size(row.label,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x
		assert(text_width<=row.rect.size.x-10.,row.label+" "+str(text_width))
		for j in range(i+1,rows.size()):assert(not row.rect.intersects(rows[j].rect))
	for rect in [m.BASE_RECT]+m.extensions.values().map(func(e):return e.rect):
		var projected=m.map_image_rect(rect)
		assert(projected.position.x>=15.99 and projected.position.y>=61.99 and projected.end.x<=464.01 and projected.end.y<=308.01)
	return rows.size()
func run():
	game=load("res://main.tscn").instantiate()
	root.add_child(game)
	await physics_frame
	var m=game.district
	assert(m.extension_actions().size()==12)
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	var initial_mouse=Input.mouse_mode
	press(KEY_M)
	assert(m.visible and Input.mouse_mode==Input.MOUSE_MODE_VISIBLE)
	var train=game.train.distance;var p=game.player.position
	for i in 12:await physics_frame
	assert(train==game.train.distance and p==game.player.position)
	assert(m.bus_extra_available and layout()==27)
	# No click action on empty section, tab correctly changes street labels.
	click(Vector2(5,5));assert(m.visible and m.page==0)
	select(KEY_TAB);assert(m.visible and m.page==1 and layout()==27)
	select(KEY_TAB);assert(m.page==0)
	select(KEY_M);assert(not m.visible and Input.mouse_mode==initial_mouse)
	var key_names=[KEY_P,KEY_Z,KEY_X,KEY_C,KEY_V,KEY_B,KEY_N,KEY_J,KEY_L,KEY_K,KEY_O,KEY_I]
	var points=[m.SOUTH_START,m.WEST_START,m.WESTNORTH_START,m.RIVIERA_START,m.REAST_START,m.SCENTRAL_START,m.SOUTHGAP_START,m.WUPPER_START,m.WHIGH_START,m.WTOP_START,m.DOBRAEAST_START,m.DOBRANORTH_START]
	var switches=0
	for i in key_names.size():
		press(KEY_M);assert(m.visible)
		select(key_names[i]);assert(not m.visible and game.driving)
		for step in 10:await physics_frame
		assert(Vector2(game.car.position.x,game.car.position.z).distance_to(Vector2(points[i].x,points[i].z))<2. and game.car.is_on_floor(),str(key_names[i]))
		switches+=1
	# A map marker uses the same destination handler as the text list.
	press(KEY_M)
	var marker={}
	for entry in m.extension_actions():
		if entry.key==KEY_I:marker=entry;break
	assert(m.selection_at(marker.point)==KEY_I)
	click(marker.point);assert(not m.visible and game.driving)
	assert(Vector2(game.car.position.x,game.car.position.z).distance_to(Vector2(m.DOBRANORTH_START.x,m.DOBRANORTH_START.z))<2.)
	for pg in 2:
		for i in 8:
			press(KEY_M);assert(m.visible and m.page==0)
			if pg==1:select(KEY_TAB)
			select(KEY_1+i);assert(not m.visible)
			var stop=m.STOPS[pg*8+i]
			for step in 10:await physics_frame
			var at=game.car.position if game.driving else game.player.position
			assert(Vector2(at.x,at.z).distance_to(Vector2(stop[1],stop[2]))<3.,str(stop))
			switches+=1
	press(KEY_M);select(KEY_U);assert(not m.visible and not game.driving)
	assert(Vector2(game.player.position.x,game.player.position.z).distance_to(Vector2(game.mistek_square.pedestrian_start.x,game.mistek_square.pedestrian_start.z))<.1)
	press(KEY_M);select(KEY_Y);assert(game.bus_pilot.riding and game.bus_pilot.current_line=="309" and not m.visible)
	var bus_body_id=game.bus_pilot.body.get_instance_id()
	game.reset();assert(not game.bus_pilot.active)
	if m.bus_return_available:
		press(KEY_M);select(KEY_TAB);assert(m.selected_bus_line()=="310");select(KEY_Y)
		assert(game.bus_pilot.riding and game.bus_pilot.current_line=="310" and game.bus_pilot.body.get_instance_id()==bus_body_id and game.bus_pilot.model_line=="310")
		game.reset()
	press(KEY_M);select(KEY_H);assert(game.bus_pilot.riding and game.bus_pilot.current_line=="310_anenska" and game.bus_pilot.line_number()=="310" and game.bus_pilot.body.get_instance_id()==bus_body_id and not m.visible)
	game.reset()
	press(KEY_M);select(KEY_9);assert(game.train.riding and not m.visible)
	game.reset()
	press(KEY_M);select(KEY_0);assert(game.drift.active and not m.visible)
	game.reset()
	press(KEY_M)
	m.dobraeast_available=false;assert(row_for(KEY_O).is_empty() and layout()==26)
	press(KEY_O);assert(m.visible and not game.driving)
	m.dobraeast_available=true
	press(KEY_M);assert(not m.visible)
	print("PASS map 27 rows per page including additional MHD pilot, 28 actual list destination clicks, marker, observed headless cursor state, train, drift, page, pause, closed/disabled targets and keyboard; ",switches)
	game.queue_free();await process_frame;quit()
