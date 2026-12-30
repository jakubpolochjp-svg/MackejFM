extends SceneTree
func _init():call_deferred("run")
func box(g,pos,size):
	var b=StaticBody3D.new();g.add_child(b);b.position=pos;var s=BoxShape3D.new();s.size=size;g.shape(b,s,Vector3.ZERO);return b
func run():
	var hz=60
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--physics-hz="):hz=int(arg.get_slice("=",1))
	Engine.physics_ticks_per_second=hz;var dt=1./hz
	var g=load("res://main.tscn").instantiate();root.add_child(g);await physics_frame;g.busy=true
	var base=Vector3(2.,40.,13.)
	var platform=box(g,base+Vector3(0,-.5,-4.),Vector3(8.,1.,18.))
	var curb=box(g,base+Vector3(0,.12,-3.),Vector3(4.,.24,2.))
	var ceiling=null
	for mode in 3:
		if mode==1:
			curb.queue_free();await physics_frame;curb=box(g,base+Vector3(0,.35,-3.),Vector3(4.,.70,2.))
		elif mode==2:
			curb.queue_free();await physics_frame;curb=box(g,base+Vector3(0,.12,-3.),Vector3(4.,.24,2.));ceiling=box(g,base+Vector3(0,2.00,-2.),Vector3(4.,.10,6.))
		g.driving=false;g.player.position=base+Vector3.UP*.15;g.player.velocity=Vector3.ZERO;g.heading=0.
		for i in 20:g.motion(dt,0.,0.,false,false);await physics_frame
		assert(g.player.is_on_floor())
		var maxrise=0.;var maxforward=0.
		for i in int(hz*2.):
			var old=g.player.position;g.motion(dt,1.,0.,false,false);await physics_frame
			maxrise=maxf(maxrise,g.player.position.y-base.y)
			maxforward=maxf(maxforward,Vector2(g.player.position.x-old.x,g.player.position.z-old.z).length())
			if g.player.position.z<base.z-2.7:break
		print("THRESHOLD ",mode," pos ",g.player.position," max rise ",maxrise," max movement ",maxforward)
		assert(maxforward<.31,"no excessive horizontal teleport")
		if mode==0:assert(g.player.position.z<base.z-2.65 and maxrise>.21 and maxrise<.33)
		else:assert(g.player.position.z>base.z-2.0 and maxrise<.09)
	print("PASS physical .24 m step, .70 m wall blocked, low headroom blocked at ",hz," Hz")
	g.queue_free();await process_frame;quit()
