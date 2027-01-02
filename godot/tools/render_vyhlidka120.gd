extends SceneTree
# Actual city renderer, fixed before/after camera points. Source panorama
# position is used only as a camera coordinate, not as an image or texture.
func _init():call_deferred("run")
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(14.5)
 g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
 var folder=OS.get_environment("FM_VISUAL_QA")
 assert(DisplayServer.get_name()!="headless" and DirAccess.dir_exists_absolute(folder))
 var rows=JSON.parse_string(FileAccess.get_file_as_string("res://tools/vyhlidka120-import-qa.json"))
 var a=Vector3(rows[0].pivot[0],0,rows[0].pivot[2]);var b=Vector3(rows[1].pivot[0],0,rows[1].pivot[2]);var third=Vector3(rows[2].pivot[0],0,rows[2].pivot[2]);var centre=(a+b+third)/3.
 var cam=Vector3(rows[0].streetCamera[0],0,rows[0].streetCamera[1])
 var normal=(cam-centre).normalized()
 var cams=[]
 cams.append([cam,centre,1.8,7.])
 for row in rows:
  var target=Vector3(row.pivot[0],0,row.pivot[2]);var dir=(cam-target).normalized()
  cams.append([target+dir*20.,target,3.0,7.2])
 cams.append([centre+normal*25.,centre,40.,6.])
 cams.append([centre+normal*110.,centre,18.,8.])
 cams.append([centre-normal*32.,centre,33.,7.])
 for i in cams.size():
  var c=cams[i];var ey=c[0]
  g.prepare_still(centre)
  g.player.position=g.on_floor(ey)+Vector3.DOWN*20
  g.camera.position=g.on_floor(ey)+Vector3.UP*c[2]
  g.camera.look_at(g.on_floor(c[1])+Vector3.UP*c[3])
  await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
  var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/vyhlidka120-"+str(i)+".jpg",.9)==OK)
  print("CAPTURE ",i)
 print("PASS seven actual Vyhlidka 120 game views")
 g.queue_free();await process_frame;quit()
