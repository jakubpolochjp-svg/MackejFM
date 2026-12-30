extends Control
# A native Godot overlay; actual renderer on target Windows still needs QA.
var active=false
var game
var previous_mouse=Input.MOUSE_MODE_CAPTURED
var syncing=false
var volume_slider=HSlider.new()
var volume_label=Label.new()
var mute_box=CheckButton.new()
var economy_box=CheckButton.new()
var shadows_box=CheckButton.new()
var stats_box=CheckButton.new()
var tasks_box=CheckButton.new()
var traffic_box=CheckButton.new()
var sparse_box=CheckButton.new()
var status=Label.new()
var resume_button=Button.new()
var defaults_button=Button.new()
var panel=PanelContainer.new()
func initialize(owner_game):
	game=owner_game
	mouse_filter=Control.MOUSE_FILTER_STOP
	var backdrop=ColorRect.new();backdrop.color=Color("07141cbb")
	add_child(backdrop);backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);backdrop.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(panel);panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	panel.offset_left=-290;panel.offset_right=290;panel.offset_top=-307;panel.offset_bottom=307
	var style=StyleBoxFlat.new();style.bg_color=Color("14242e");style.border_color=Color("739b91");style.set_border_width_all(2);style.set_corner_radius_all(16)
	style.content_margin_left=26;style.content_margin_right=26;style.content_margin_top=20;style.content_margin_bottom=20
	panel.add_theme_stylebox_override("panel",style)
	var box=VBoxContainer.new();box.add_theme_constant_override("separation",10);panel.add_child(box)
	var title=Label.new();title.text="MAČKEJ F-M  |  PAUZA";title.add_theme_font_size_override("font_size",28);box.add_child(title)
	var sub=Label.new();sub.text="F10 / Esc pokračovat • nastavení se ukládá";box.add_child(sub)
	var sep=HSeparator.new();box.add_child(sep)
	var row=HBoxContainer.new();box.add_child(row)
	var cap=Label.new();cap.text="Hlasitost";row.add_child(cap)
	volume_slider.min_value=0.;volume_slider.max_value=100.;volume_slider.step=5.;volume_slider.size_flags_horizontal=Control.SIZE_EXPAND_FILL;volume_slider.custom_minimum_size.x=200
	row.add_child(volume_slider);volume_label.custom_minimum_size.x=48;row.add_child(volume_label)
	for entry in [[mute_box,"Ztlumit zvuk"],[economy_box,"Úsporná grafika"],[shadows_box,"Dynamické stíny"],[stats_box,"Technické údaje a FPS"],[tasks_box,"Panel místních úkolů"]]:
		entry[0].text=entry[1];box.add_child(entry[0])
	var traffic_row=HBoxContainer.new();box.add_child(traffic_row)
	traffic_box.text="Živý provoz";traffic_box.size_flags_horizontal=Control.SIZE_EXPAND_FILL;traffic_row.add_child(traffic_box)
	sparse_box.text="Méně aut a chodců";sparse_box.size_flags_horizontal=Control.SIZE_EXPAND_FILL;traffic_row.add_child(sparse_box)
	var help=Label.new();help.text="WASD pohyb  •  E nastoupit/vystoupit  •  M mapa\nMezerník skok/brzda  •  F2 stíny  •  F4 kvalita\nF5 úkoly  •  F6 ztlumit  •  F7/F8 hlasitost\nF9 30 s měření výkonu do CSV"
	help.add_theme_font_size_override("font_size",15)
	box.add_child(help);box.add_child(status)
	var foot=HBoxContainer.new();box.add_child(foot)
	defaults_button.text="Výchozí";defaults_button.size_flags_horizontal=Control.SIZE_EXPAND_FILL;foot.add_child(defaults_button)
	resume_button.text="Pokračovat";resume_button.size_flags_horizontal=Control.SIZE_EXPAND_FILL;foot.add_child(resume_button)
	volume_slider.value_changed.connect(_change_volume)
	mute_box.toggled.connect(func(v):if not syncing:game.city_sound.muted=v;game.city_sound.set_volume(game.city_sound.volume))
	economy_box.toggled.connect(func(v):if not syncing:game.quality(v))
	shadows_box.toggled.connect(func(v):if not syncing:game.sun.shadow_enabled=v)
	stats_box.toggled.connect(func(v):if not syncing:game.stats=v)
	tasks_box.toggled.connect(func(v):if not syncing:game.show_tasks=v)
	traffic_box.toggled.connect(func(v):
		if not syncing:game.life.set_population_enabled(v);sparse_box.disabled=not v)
	sparse_box.toggled.connect(func(v):if not syncing:game.life.set_sparse_traffic(v))
	defaults_button.pressed.connect(restore_defaults)
	resume_button.pressed.connect(close)
	hide()
func sync():
	syncing=true
	volume_slider.value=roundf(game.city_sound.volume*100.);volume_label.text="%d %%"%roundi(volume_slider.value)
	mute_box.button_pressed=game.city_sound.muted
	economy_box.button_pressed=game.economy
	shadows_box.button_pressed=game.sun.shadow_enabled
	stats_box.button_pressed=game.stats
	tasks_box.button_pressed=game.show_tasks
	traffic_box.button_pressed=game.life.population_enabled
	sparse_box.button_pressed=game.life.sparse_traffic
	sparse_box.disabled=not game.life.population_enabled
	syncing=false
func _change_volume(v):
	volume_label.text="%d %%"%roundi(v)
	if not syncing:game.city_sound.set_volume(v/100.)
func restore_defaults():
	game.preferences.values=game.preferences.DEFAULTS.duplicate()
	game.preferences.apply(game)
	game.task_hud.hide()
	sync()
	status.text="Výchozí hodnoty obnoveny"
func open():
	if active:return
	active=true
	previous_mouse=Input.mouse_mode
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	sync()
	status.text=game.preferences.notice
	game.task_hud.hide()
	game.city_sound.set_paused(true)
	show()
	resume_button.grab_focus()
func close():
	if not active:return
	if not game.save_preferences():
		game.rescue_note="Nastavení se nepodařilo uložit"
		game.note_left=4.
	active=false
	hide()
	Input.mouse_mode=previous_mouse
	game.task_hud.visible=game.show_tasks and not game.district.visible
	# Existing map remains paused if it is still visible.
	game.city_sound.set_paused(game.district.visible)

func _input(e):
	if active and e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_F10,KEY_ESCAPE]:
		get_viewport().set_input_as_handled()
		close()
