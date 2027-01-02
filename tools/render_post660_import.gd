extends SceneTree
# Real Godot scene at the same camera and light for baseline and candidate.
func _init():call_deferred("run")
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(15.366)
 g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
 var folder=OS.get_environment("FM_VISUAL_QA")
 assert(DisplayServer.get_name()!="headless" and DirAccess.dir_exists_absolute(folder))
 var poses=[
  [[-354.846091,1025.727123],[-356.892983,1021.165299]],
  [[-335.217430,1016.605138],[-337.209523,1012.019120]],
  [[-411.548013,1057.791732],[-407.058055,1055.591668]]
 ]
 for i in poses.size():
  var a=Vector3(poses[i][0][0],0,poses[i][0][1])
  var b=Vector3(poses[i][1][0],0,poses[i][1][1])
  var n=(a-b).normalized()
  var side=Vector3(n.z,0,-n.x)
  var front=a-n*3.
  for j in 2:
   var eye=front+n*(12.5 if j==0 else 8.5)+side*(0.0 if j==0 else 4.0)
   g.prepare_still(eye)
   g.player.position=g.on_floor(eye)+Vector3.DOWN*20
   g.camera.position=g.on_floor(eye)+Vector3.UP*(2.5 if j==0 else 2.1)
   g.camera.look_at(g.on_floor(front)+Vector3.UP*5.2)
   await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
   var img=root.get_texture().get_image()
   assert(not img.is_empty() and img.save_jpg(folder+"/model-"+str(i)+"-"+str(j)+".jpg",.86)==OK)
   print("CAPTURE ",i," ",j," renderer ",DisplayServer.get_name())
 print("PASS POST660 actual Godot six fixed camera views")
 g.queue_free();await process_frame;quit()
