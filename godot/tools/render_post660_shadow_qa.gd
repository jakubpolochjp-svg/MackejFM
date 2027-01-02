extends SceneTree
# Diagnostic only: fixed camera and time, no serialized runtime settings changed.
func _init():call_deferred("run")
func shot(folder,name):
 await RenderingServer.frame_post_draw;await RenderingServer.frame_post_draw
 var img=root.get_texture().get_image()
 assert(not img.is_empty() and img.save_jpg(folder+"/"+name+".jpg",.9)==OK)
 print("CAPTURE ",name)
func run():
 var g=load("res://main.tscn").instantiate()
 root.add_child(g);await physics_frame
 g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(15.366)
 g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
 var folder=OS.get_environment("FM_VISUAL_QA")
 assert(DisplayServer.get_name()!="headless" and DirAccess.dir_exists_absolute(folder))
 var front=Vector3(-398.4442,0,1064.1726)
 var eye=front+Vector3(.4808,0,.8768)*12.0+Vector3(.8768,0,-.4808)*.5
 g.prepare_still(eye);g.player.position=g.on_floor(eye)+Vector3.DOWN*20
 g.camera.position=g.on_floor(eye)+Vector3.UP*2.35;g.camera.look_at(g.on_floor(front)+Vector3.UP*5.2)
 await shot(folder,"farni57-front")
 if not "--baseline" in OS.get_cmdline_user_args():
  var a=Vector3(-335.21743,0,1016.605138);var b=Vector3(-337.209523,0,1012.019120)
  var n=(a-b).normalized();front=a-n*3.
  eye=front+n*8.5+Vector3(n.z,0,-n.x)*4.
  g.prepare_still(eye);g.player.position=g.on_floor(eye)+Vector3.DOWN*20
  g.camera.position=g.on_floor(eye)+Vector3.UP*2.1;g.camera.look_at(g.on_floor(front)+Vector3.UP*5.2)
  var normal_bias=g.sun.shadow_normal_bias;var bias=g.sun.shadow_bias
  print("DEFAULT shadow ",g.sun.shadow_enabled," bias ",bias," normal ",normal_bias)
  await shot(folder,"shadow-default")
  g.sun.shadow_enabled=false
  await shot(folder,"shadow-disabled")
  g.sun.shadow_enabled=true
  g.sun.shadow_bias=12.;g.sun.shadow_normal_bias=.2
  await shot(folder,"shadow-bias12")
  g.sun.shadow_bias=18.;g.sun.shadow_normal_bias=.4
  await shot(folder,"shadow-bias18-normal04")
  g.sun.shadow_bias=bias;g.sun.shadow_normal_bias=normal_bias
  var node=g.resident["BU.29888463"].get_child(0)
  node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
  await shot(folder,"shadow-single-caster")
  node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  await shot(folder,"shadow-target-caster-off")
 print("PASS actual shadow diagnostic and Farní view")
 g.queue_free();await process_frame;quit()
