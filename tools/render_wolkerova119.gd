extends SceneTree
# Fixed actual before/after city views, with the old fallback in the baseline.
func _init():call_deferred("run")
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(14.5)
 g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
 var folder=OS.get_environment("FM_VISUAL_QA")
 assert(DisplayServer.get_name()!="headless" and DirAccess.dir_exists_absolute(folder))
 var row=JSON.parse_string(FileAccess.get_file_as_string("res://tools/wolkerova119-import-qa.json"))[0]
 var centre=Vector3(row.pivot[0],0,row.pivot[2])
 var edge=Vector3(row.wallEdge[0],0,row.wallEdge[1]);var normal=Vector3(row.wallOut[0],0,row.wallOut[1]);var tangent=Vector3(-normal.z,0,normal.x)
 var cams=[]
 cams.append([edge+normal*19.-tangent*4.,centre,2.,7.])
 cams.append([edge+normal*23.+tangent*10.,centre,3.,8.])
 cams.append([edge+normal*11.,edge,7.,7.])
 cams.append([centre+normal*23.,centre,39.,6.])
 cams.append([centre-normal*17.,centre,27.,7.])
 for i in cams.size():
  var c=cams[i];var ey=c[0]
  g.prepare_still(centre)
  g.player.position=g.on_floor(ey)+Vector3.DOWN*20
  g.camera.position=g.on_floor(ey)+Vector3.UP*c[2]
  g.camera.look_at(g.on_floor(c[1])+Vector3.UP*c[3])
  await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
  var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/wolkerova-"+str(i)+".jpg",.9)==OK)
  print("CAPTURE ",i)
 print("PASS five actual Wolkerova 119 game views")
 g.queue_free();await process_frame;quit()
