extends SceneTree
func _init():call_deferred("run")
func run():
	var m=preload("res://frame_monitor.gd").new();m.configure(false)
	var t=1000000;var r=Vector2i(1280,720)
	m.observe(t,true,"car",false,r,14,13)
	for i in 300:t+=40000;m.observe(t,true,"car",false,r,14,13)
	assert(m.advisory_seen.is_empty())
	m.configure(true);m.observe(t,true,"car",false,r,14,13)
	# One long spike should not trigger the hint.
	t+=600000;m.observe(t,true,"car",false,r,14,13)
	for i in 600:t+=16000;m.observe(t,true,"car",false,r,14,13)
	assert(m.advisory_seen.is_empty())
	# A paused map clears incomplete windows; no stale rush after resume.
	for i in 110:t+=40000;m.observe(t,true,"car",false,r,14,13)
	m.observe(t+10000000,false,"car",false,r,14,13);t+=11000000
	m.observe(t,true,"car",false,r,14,13)
	for i in 124:t+=40000;m.observe(t,true,"car",false,r,14,13)
	assert(m.advisory_seen.is_empty())
	for i in 130:t+=40000;m.observe(t,true,"car",false,r,14,13)
	assert(m.advisory_seen.has("normal") and "F4" in m.advisory_text and m.advisory_left>0.)
	for i in 500:t+=40000;m.observe(t,true,"car",false,r,14,13)
	assert(m.advisory_left==0.)
	# Separate constant mode/resolution/quality segment; no forced changes.
	for i in 260:t+=40000;m.observe(t,true,"walk",true,Vector2i(1920,1080),7,6)
	assert(m.advisory_seen.has("eco") and "F9" in m.advisory_text)
	print("PASS injected sustained low-frame advisory, pause/spike exclusion, once per quality mode, no automatic changes")
	quit()
