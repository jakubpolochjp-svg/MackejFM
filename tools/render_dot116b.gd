extends SceneTree
# Fixed actual scene comparison; no artificial graphics effects or edits to visual meshes.
func _init():call_deferred("run")
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(15.366)
 g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
 var folder=OS.get_environment("FM_VISUAL_QA")
 assert(DisplayServer.get_name()!="headless" and DirAccess.dir_exists_absolute(folder))
 var poses=[
  [-350.0,1035.0,-356.07,1022.99,2.4,5.2],
  [-334.0,1020.0,-336.41,1013.85,2.5,5.2],
  [-329.0,1019.0,-336.41,1013.85,2.1,5.2],
  [-411.548,1057.792,-408.854,1056.472,2.2,4.0],
  [-394.117,1072.064,-403.585,1053.593,25.0,5.0],
  [-320.0,994.0,-336.807,1006.345,25.0,5.0]
 ]
 # One fixed shot identical to the diagnostic stripe view.
 var a=Vector3(-335.21743,0,1016.605138);var b=Vector3(-337.209523,0,1012.019120)
 var n=(a-b).normalized();var front=a-n*3.
 var eye=front+n*8.5+Vector3(n.z,0,-n.x)*4.
 poses[2]=[eye.x,eye.z,front.x,front.z,2.1,5.2]
 for i in poses.size():
  var pose=poses[i];var ey=Vector3(pose[0],0,pose[1]);var to=Vector3(pose[2],0,pose[3])
  g.prepare_still(ey)
  g.player.position=g.on_floor(ey)+Vector3.DOWN*20
  g.camera.position=g.on_floor(ey)+Vector3.UP*pose[4]
  g.camera.look_at(g.on_floor(to)+Vector3.UP*pose[5])
  if i==3:g.camera.fov=95.
  else:g.camera.fov=70.
  await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
  var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/scene-"+str(i)+".jpg",.9)==OK)
  print("CAPTURE ",i)
 print("PASS actual 116b six fixed views")
 g.queue_free();await process_frame;quit()
