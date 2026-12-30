extends SceneTree
const Monitor=preload("res://frame_monitor.gd")
func _init():call_deferred("run")
func run():
	var m=Monitor.new();m.configure(false)
	assert(not m.begin_benchmark("user://never.csv"))
	m.observe(1000,true,"walk",false,Vector2i(1280,720),0,0)
	assert(m.history.is_empty())
	m.configure(true)
	var a=m.summarize([10.,10.,20.,40.])
	assert(is_equal_approx(a.avg,50.) and is_equal_approx(a.min,25.) and a.below==1 and a.p95==40. and a.low1==25.)
	var path="user://frame_test_%d.csv"%Time.get_ticks_usec()
	assert(m.begin_benchmark(path,1.))
	var tick=1000000
	m.observe(tick,true,"walk",false,Vector2i(1280,720),5,4)
	for i in 45:
		tick+=20000;m.observe(tick,true,"car",false,Vector2i(1280,720),10,6)
	assert(m.recording and absf(m.elapsed-.9)<.001)
	m.observe(tick+10000000,false,"car",false,Vector2i(1280,720),10,6)
	tick+=11000000;m.observe(tick,true,"train",true,Vector2i(1280,720),10,6)
	assert(absf(m.elapsed-.9)<.001)
	for i in 8:
		tick+=20000;m.observe(tick,true,"train",true,Vector2i(1280,720),10,6)
	assert(not m.recording and FileAccess.file_exists(path))
	var data=FileAccess.get_file_as_string(path).split("\n",false)
	assert(data[0].contains("frame_ms") and data[1].contains("car") and data[-1].contains("train"))
	assert(data.size()>=51 and data.size()<=53)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	# Keep true stalls and cap the rolling window by history time.
	m.clear_window();m.observe(1,true,"walk",false,Vector2i.ZERO,0,0)
	m.observe(1000001,true,"walk",false,Vector2i.ZERO,0,0)
	assert(m.reading.min==1. and m.reading.below==1)
	print("PASS frame metrics, 1% low, true stall, pause exclusion, disabled headless and CSV")
	quit()
