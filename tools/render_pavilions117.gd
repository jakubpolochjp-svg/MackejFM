extends SceneTree
# Fixed real game views of the complete row, roof silhouette and pedestrian gaps.
func _init():call_deferred("run")
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(14.5)
 g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
 var folder=OS.get_environment("FM_VISUAL_QA")
 assert(DisplayServer.get_name()!="headless" and DirAccess.dir_exists_absolute(folder))
 var rows=JSON.parse_string(FileAccess.get_file_as_string("res://tools/pavilions117-import-qa.json"))
 var ids=["OB.45392857","OB.45392856","OB.45392855"]
 var centre=Vector3(rows[1].pivot[0],0,rows[1].pivot[2]);var cams=[]
 var aa=Vector3(rows[1].wallProbeXZ[0][0],0,rows[1].wallProbeXZ[0][1])
 var bb=Vector3(rows[1].wallProbeXZ[1][0],0,rows[1].wallProbeXZ[1][1])
 var normal=(aa-bb).normalized()
 # High oblique view from above the adjacent 10m+ blocks, and near-side views
 # inside the actual 6m-wide pavilion frontage, not inside the adjacent houses.
 cams.append([centre+Vector3(0,0,.1),centre,44.,1.])
 cams.append([centre-normal*19.,centre,25.,2.])
 for row in rows:
  var a=Vector3(row.wallProbeXZ[0][0],0,row.wallProbeXZ[0][1])
  var b=Vector3(row.wallProbeXZ[1][0],0,row.wallProbeXZ[1][1])
  var dir=(a-b).normalized()
  var target=Vector3(row.pivot[0],0,row.pivot[2])
  cams.append([a-dir*1.5,target,3.8,2.1])
 for i in cams.size():
  var c=cams[i];var ey=c[0];g.prepare_still(ey)
  g.player.position=g.on_floor(ey)+Vector3.DOWN*20
  g.camera.position=g.on_floor(ey)+Vector3.UP*c[2]
  g.camera.look_at(g.on_floor(c[1])+Vector3.UP*c[3])
  await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
  var img=root.get_texture().get_image();assert(not img.is_empty() and img.save_jpg(folder+"/pavilion-"+str(i)+".jpg",.9)==OK)
  print("CAPTURE ",i)
 print("PASS five actual pavilions117 game views")
 g.queue_free();await process_frame;quit()
