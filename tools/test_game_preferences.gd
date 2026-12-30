extends SceneTree
const Preferences=preload("res://game_preferences.gd")
func _init():call_deferred("run")
func run():
	var temp="user://preferences_test_%d.cfg"%Time.get_ticks_usec()
	var p=Preferences.new();p.configure(temp);assert(p.values==p.DEFAULTS)
	p.values.volume=.35;p.values.economy=true;p.values.shadows=false;p.values.sparse_traffic=true
	assert(p.persist())
	var q=Preferences.new();q.configure(temp);assert(q.values==p.values)
	q.values.volume=.6;q.values.muted=true;assert(q.persist())
	var r=Preferences.new();r.configure(temp);assert(r.values==q.values)
	var bad=ConfigFile.new();bad.set_value("game","version",1);bad.set_value("game","volume",3.);bad.save(temp)
	r.configure(temp);assert(r.values==p.values and r.notice.contains("zálohy"))
	r.values.stats=true;assert(r.persist())
	var s=Preferences.new();s.configure(temp);assert(s.values.stats and s.values.volume==.35)
	for suffix in ["",".tmp",".bak"]:
		if FileAccess.file_exists(temp+suffix):DirAccess.remove_absolute(ProjectSettings.globalize_path(temp+suffix))
	print("PASS preferences defaults, save, reload, range validation and recovery")
	quit()
