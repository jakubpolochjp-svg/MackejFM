extends SceneTree
# Original city and verified reconstruction use the same fixed cameras, source
# panorama coordinates only; no external source photographs are displayed.
func _init():call_deferred("run")
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(14.5)
 g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
 var folder=OS.get_environment("FM_VISUAL_QA")
 assert(DisplayServer.get_name()!="headless" and DirAccess.dir_exists_absolute(folder))
 var rows=JSON.parse_string(FileAccess.get_file_as_string("res://tools/janasvermy122-import-qa.json"))
 var i=0
 for row in rows:
  var target=Vector3(row.pivot[0],0,row.pivot[2])
  var street=Vector3(row.streetCamera[0],0,row.streetCamera[1])
  var dir=(street-target).normalized()
  var height=0.
  for q in row.roofProbes:height=maxf(height,float(q.y)-float(row.pivot[1]))
  var edge=Vector3(row.wallEdge[0],0,row.wallEdge[1]);var wallout=Vector3(row.wallOut[0],0,row.wallOut[1])
  var cams=[[street,target,2.,height*.42],[target+dir*maxf(15.,height*1.1),target,maxf(4.,height*.33),height*.52]]
  for c in cams:
   var ey=c[0]
   g.prepare_still(target)
   g.player.position=g.on_floor(ey)+Vector3.DOWN*20
   g.camera.position=g.on_floor(ey)+Vector3.UP*c[2]
   g.camera.look_at(g.on_floor(c[1])+Vector3.UP*c[3])
   await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
   var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/janasvermy122-"+str(i)+".jpg",.9)==OK)
   print("CAPTURE ",i)
   i+=1
 var target=Vector3(580.,0,115.)
 for ey in [Vector3(620.,0,145.),Vector3(540.,0,91.)]:
  g.prepare_still(target)
  g.player.position=g.on_floor(ey)+Vector3.DOWN*20
  g.camera.position=g.on_floor(ey)+Vector3.UP*58.
  g.camera.look_at(g.on_floor(target)+Vector3.UP*6.)
  await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
  var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/janasvermy122-"+str(i)+".jpg",.9)==OK)
  print("CAPTURE ",i);i+=1
 print("PASS fourteen actual Jana Svermy 122 game views")
 g.queue_free();await process_frame;quit()
